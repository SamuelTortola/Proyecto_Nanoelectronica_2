# =============================================================================
# parser.py — Lee el archivo .mt0 de HSPICE y extrae valores .measure
# =============================================================================
#
# El .mt0 es un archivo de texto con el formato:
#
#   .TITLE ...
#   $&%# ...encabezados...
#   altername    path_delay
#   0            3.45e-07
#
# O en formato de bloque:
#   path_delay=  3.450000e-07
#
# HSPICE puede variar el formato según versión; este parser soporta ambos.
# =============================================================================

import re
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


class ParseError(ValueError):
    """Se lanza cuando no se puede extraer un valor del .mt0."""
    pass


def _parse_mt0_column_format(text: str, measure_name: str) -> float:
    """
    Formato columnar: el nombre de la medición aparece como cabecera
    y el valor en la fila siguiente.

        altername    path_delay    dynamic_power
        0            3.45e-07      1.23e-04
    """
    lines = [l for l in text.splitlines() if l.strip()]
    for i, line in enumerate(lines):
        headers = line.lower().split()
        if measure_name.lower() in headers:
            col_idx = headers.index(measure_name.lower())
            # El valor está en la siguiente línea de datos
            for data_line in lines[i + 1:]:
                parts = data_line.split()
                if len(parts) > col_idx:
                    try:
                        return float(parts[col_idx])
                    except ValueError:
                        continue
    return None


def _parse_mt0_inline_format(text: str, measure_name: str) -> float:
    """
    Formato inline: nombre=valor en la misma línea.

        path_delay=  3.450000e-07
    """
    pattern = re.compile(
        rf"^\s*{re.escape(measure_name)}\s*=\s*([+-]?\d+\.?\d*[eE][+-]?\d+|\d+\.?\d*)",
        re.IGNORECASE | re.MULTILINE,
    )
    match = pattern.search(text)
    if match:
        return float(match.group(1))
    return None


def extract_measure(mt0_path: str, measure_name: str) -> float:
    """
    Extrae el valor numérico de una medición `.measure` del archivo .mt0.

    Intenta primero el formato inline, luego el formato columnar.

    Args:
        mt0_path    : ruta al archivo .mt0
        measure_name: nombre exacto de la medición (ej. 'path_delay')

    Returns:
        Valor float de la medición (en unidades de HSPICE, generalmente SI).

    Raises:
        ParseError: si no se encuentra la medición o el valor es 'FAILED'.
    """
    text = Path(mt0_path).read_text(errors="replace")

    # Verificar si HSPICE reportó FAILED para esta medición
    failed_pattern = re.compile(
        rf"{re.escape(measure_name)}\s*=?\s*FAILED",
        re.IGNORECASE,
    )
    if failed_pattern.search(text):
        raise ParseError(
            f"La medición '{measure_name}' falló en HSPICE. "
            f"Revisa el deck y el .lis correspondiente."
        )

    # Intentar ambos formatos
    value = _parse_mt0_inline_format(text, measure_name)
    if value is None:
        value = _parse_mt0_column_format(text, measure_name)

    if value is None:
        raise ParseError(
            f"No se encontró '{measure_name}' en {mt0_path}.\n"
            f"Verifica que el .measure está correctamente escrito en el deck."
        )

    logger.debug(f"  {measure_name} = {value:.6e}")
    return value
