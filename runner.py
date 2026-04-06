# =============================================================================
# runner.py — Ejecuta HSPICE y verifica que terminó correctamente
# =============================================================================

import subprocess
import logging
from pathlib import Path
from config import HSPICE_CMD

logger = logging.getLogger(__name__)


class HspiceError(RuntimeError):
    """Se lanza cuando HSPICE termina con error o no genera el .mt0."""
    pass


def run_hspice(deck_path: str) -> None:
    """
    Invoca HSPICE sobre `deck_path` y verifica que la simulación fue exitosa.

    HSPICE escribe los resultados en el mismo directorio del deck con el
    mismo nombre base. Por ejemplo:
        deck_path = results/7nm_vdd1.0_temp27/pass1.sp
        output    = results/7nm_vdd1.0_temp27/pass1.mt0  (measure output)
                    results/7nm_vdd1.0_temp27/pass1.lis  (log)

    Raises:
        HspiceError: si HSPICE retorna código de error o el .mt0 no existe.
    """
    deck = Path(deck_path).resolve()
    work_dir = deck.parent

    cmd = [HSPICE_CMD, str(deck)]
    logger.info(f"Ejecutando: {' '.join(cmd)}")

    result = subprocess.run(
        cmd,
        cwd=str(work_dir),
        capture_output=True,
        text=True,
    )

    # Log de la salida de HSPICE (útil para diagnóstico)
    if result.stdout:
        logger.debug(f"[HSPICE stdout]\n{result.stdout}")
    if result.stderr:
        logger.debug(f"[HSPICE stderr]\n{result.stderr}")

    if result.returncode != 0:
        raise HspiceError(
            f"HSPICE terminó con código {result.returncode} "
            f"para deck: {deck}\n"
            f"Stderr: {result.stderr[:500]}"
        )

    # Verificar que el archivo de mediciones fue generado
    mt0_path = deck.with_suffix(".mt0")
    if not mt0_path.exists():
        raise HspiceError(
            f"HSPICE no generó el archivo .mt0 esperado: {mt0_path}\n"
            f"Revisa el .lis en: {deck.with_suffix('.lis')}"
        )

    logger.info(f"Simulación exitosa → {mt0_path.name}")
