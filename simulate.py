# =============================================================================
# simulate.py — Orquestador principal del sweep de simulaciones HSPICE
# =============================================================================
#
# Uso:
#   python simulate.py
#
# Genera:
#   results/<nodo>_vdd<V>_temp<T>/pass1.sp   deck Pass 1 (path_delay)
#   results/<nodo>_vdd<V>_temp<T>/pass1.mt0  medición del path_delay
#   results/<nodo>_vdd<V>_temp<T>/pass2.sp   deck Pass 2 (potencia)
#   results/<nodo>_vdd<V>_temp<T>/pass2.mt0  medición de potencia
#   output.csv                               tabla resumen final
# =============================================================================

import csv
import logging
import sys
from itertools import product
from pathlib import Path

from config import (
    VDD_VALUES, TEMP_VALUES, TECHNOLOGIES,
    TEMPLATE_PATH, RESULTS_DIR, OUTPUT_CSV,
)
from deck_renderer import render_deck
from runner import run_hspice, HspiceError
from parser import extract_measure, ParseError

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%H:%M:%S",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("simulate.log", mode="w"),
    ],
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def run_dir(tech: dict, vdd: float, temp: int) -> Path:
    """Devuelve (y crea) el directorio de trabajo para un punto del sweep."""
    name = f"{tech['nodo']}_vdd{vdd:.1f}_temp{temp}"
    d = Path(RESULTS_DIR) / name
    d.mkdir(parents=True, exist_ok=True)
    return d


def simulate_point(tech: dict, vdd: float, temp: int) -> dict:
    """
    Ejecuta las dos pasadas de HSPICE para un punto (tech, VDD, Temp).

    Returns:
        dict con claves: nodo, familia, vdd, temp, path_delay_ns,
                         dynamic_power_W, static_power_W
        o None si la simulación falló (el error ya fue logueado).
    """
    label = f"{tech['nodo']} | VDD={vdd:.1f}V | Temp={temp}°C"
    logger.info(f"{'='*60}")
    logger.info(f"Iniciando: {label}")

    work = run_dir(tech, vdd, temp)

    # ------------------------------------------------------------------
    # PASS 1 — Detectar path_delay
    # ------------------------------------------------------------------
    pass1_sp  = str(work / "pass1.sp")
    pass1_mt0 = str(work / "pass1.mt0")

    render_deck(
        template_path=TEMPLATE_PATH,
        output_path=pass1_sp,
        tech=tech,
        vdd=vdd,
        temp=temp,
        pass_number=1,
    )

    try:
        run_hspice(pass1_sp)
    except HspiceError as e:
        logger.error(f"[Pass1 HSPICE ERROR] {label}\n{e}")
        return None

    try:
        path_delay_s  = extract_measure(pass1_mt0, "path_delay")
        path_delay_ns = path_delay_s * 1e9   # convertir s → ns
        logger.info(f"  path_delay = {path_delay_ns:.4f} ns")
    except ParseError as e:
        logger.error(f"[Pass1 PARSE ERROR] {label}\n{e}")
        return None

    # ------------------------------------------------------------------
    # PASS 2 — Medir potencia con ventanas calculadas
    # ------------------------------------------------------------------
    pass2_sp  = str(work / "pass2.sp")
    pass2_mt0 = str(work / "pass2.mt0")

    render_deck(
        template_path=TEMPLATE_PATH,
        output_path=pass2_sp,
        tech=tech,
        vdd=vdd,
        temp=temp,
        pass_number=2,
        path_delay_ns=path_delay_ns,
    )

    try:
        run_hspice(pass2_sp)
    except HspiceError as e:
        logger.error(f"[Pass2 HSPICE ERROR] {label}\n{e}")
        return None

    try:
        dynamic_power = extract_measure(pass2_mt0, "dynamic_power")
        static_power  = extract_measure(pass2_mt0, "static_power")
        logger.info(f"  dynamic_power = {dynamic_power:.6e} W")
        logger.info(f"  static_power  = {static_power:.6e} W")
    except ParseError as e:
        logger.error(f"[Pass2 PARSE ERROR] {label}\n{e}")
        return None

    return {
        "nodo":           tech["nodo"],
        "familia":        tech["familia"],
        "vdd_V":          vdd,
        "temp_C":         temp,
        "path_delay_ns":  round(path_delay_ns, 6),
        "dynamic_power_W": dynamic_power,
        "static_power_W":  static_power,
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    logger.info("Iniciando sweep de simulaciones HSPICE")
    logger.info(f"Tecnologías : {[t['nodo'] for t in TECHNOLOGIES]}")
    logger.info(f"VDD values  : {VDD_VALUES} V")
    logger.info(f"Temperaturas: {TEMP_VALUES} °C")

    total = len(TECHNOLOGIES) * len(VDD_VALUES) * len(TEMP_VALUES)
    logger.info(f"Total de puntos: {total} ({total * 2} runs HSPICE)")

    results = []
    failed  = []
    count   = 0

    for tech, vdd, temp in product(TECHNOLOGIES, VDD_VALUES, TEMP_VALUES):
        count += 1
        logger.info(f"\n[{count}/{total}]")
        row = simulate_point(tech, vdd, temp)
        if row:
            results.append(row)
        else:
            failed.append((tech["nodo"], vdd, temp))

    # ------------------------------------------------------------------
    # Escribir CSV final
    # ------------------------------------------------------------------
    if results:
        fieldnames = [
            "nodo", "familia", "vdd_V", "temp_C",
            "path_delay_ns", "dynamic_power_W", "static_power_W",
        ]
        with open(OUTPUT_CSV, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)
        logger.info(f"\nCSV guardado en: {OUTPUT_CSV}  ({len(results)} filas)")
    else:
        logger.warning("No se obtuvieron resultados. El CSV no fue generado.")

    # ------------------------------------------------------------------
    # Reporte de fallas
    # ------------------------------------------------------------------
    if failed:
        logger.warning(f"\n{'='*60}")
        logger.warning(f"Puntos FALLIDOS ({len(failed)}/{total}):")
        for nodo, vdd, temp in failed:
            logger.warning(f"  {nodo} | VDD={vdd:.1f}V | Temp={temp}°C")
        logger.warning("Revisa simulate.log para detalles de cada falla.")

    logger.info("\nSweep completado.")


if __name__ == "__main__":
    main()
