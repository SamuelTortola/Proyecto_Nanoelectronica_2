# =============================================================================
# deck_renderer.py — Genera archivos .sp desde el template
# =============================================================================

from pathlib import Path
from config import DYN_WINDOW_NS, CLK_PERIOD_NS, STA_WINDOW_NS


def _measure_block_pass1(vdd: float) -> str:
    """
    Pass 1: solo mide el path_delay (trig CLK rise=3, targ Q0 fall=1).
    Las ventanas de potencia se calculan en Pass 2.
    """
    return (
        f".measure tran path_delay "
        f"trig V(CLK) val='{0.5}*{vdd}' rise=3 "
        f"targ V(Q0)  val='{0.5}*{vdd}' fall=1"
    )


def _measure_block_pass2(path_delay_ns: float) -> str:
    """
    Pass 2: ventanas calculadas a partir del path_delay medido en Pass 1.
      - Dinámica : centrada en path_delay  ± DYN_WINDOW_NS/2
      - Estática : path_delay + periodo/4, duración STA_WINDOW_NS
    """
    half = DYN_WINDOW_NS / 2.0
    dyn_from = path_delay_ns - half
    dyn_to   = path_delay_ns + half

    sta_from = path_delay_ns + CLK_PERIOD_NS / 4.0
    sta_to   = sta_from + STA_WINDOW_NS

    # Convertir a segundos para HSPICE
    def ns(v):
        return f"{v:.6f}ns"

    lines = [
        f".measure tran dynamic_power AVG P(X1) FROM={ns(dyn_from)} TO={ns(dyn_to)}",
        f".measure tran static_power  AVG P(X1) FROM={ns(sta_from)} TO={ns(sta_to)}",
    ]
    return "\n".join(lines)


def render_deck(
    template_path: str,
    output_path: str,
    tech: dict,
    vdd: float,
    temp: int,
    pass_number: int,        # 1 o 2
    path_delay_ns: float = None,  # requerido si pass_number == 2
) -> None:
    """
    Lee el template, sustituye todos los placeholders y escribe el .sp final.

    Placeholders en el template:
        {{INCLUDE_MODELS}}  → líneas .include de modelos según tecnología
        {{TEMP}}            → temperatura en °C
        {{VDD}}             → voltaje VDD
        {{MEASURE_BLOCK}}   → bloque .measure según la pasada
    """
    if pass_number == 2 and path_delay_ns is None:
        raise ValueError("path_delay_ns es requerido para Pass 2")

    template = Path(template_path).read_text()

    # 1. Modelos de tecnología
    include_lines = "\n".join(tech["includes"])

    # 2. Bloque de medición según pasada
    if pass_number == 1:
        measure_block = _measure_block_pass1(vdd)
    else:
        measure_block = _measure_block_pass2(path_delay_ns)

    # 3. Sustitución de placeholders
    deck = (
        template
        .replace("{{INCLUDE_MODELS}}", include_lines)
        .replace("{{TEMP}}",           str(temp))
        .replace("{{VDD}}",            str(vdd))
        .replace("{{MEASURE_BLOCK}}", measure_block)
    )

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    Path(output_path).write_text(deck)
