# =============================================================================
# config.py — Parámetros globales del sweep de simulación
# =============================================================================

# --- Sweep de parámetros --------------------------------------------------
VDD_VALUES   = [0.9, 1.0, 1.1, 1.2, 1.3]   # Voltios
TEMP_VALUES  = [0, 27, 85]                   # Grados Celsius

# --- Período de la señal CLK (de PULSE en el deck: 200n) ------------------
CLK_PERIOD_NS = 200.0   # ns

# --- Ventana de potencia dinámica (centrada en path_delay) ----------------
DYN_WINDOW_NS = 0.1     # ns — ±0.05ns alrededor del path_delay

# --- Ventana de potencia estática -----------------------------------------
STA_WINDOW_NS = 10.0    # ns — duración de la ventana estática
# FROM = path_delay + CLK_PERIOD_NS/4
# TO   = FROM + STA_WINDOW_NS

# --- Tecnologías a simular ------------------------------------------------
# Cada entrada: (familia, nodo_nm, include_lines)
#   familia   : 'finfet' | 'mosfet'
#   nodo_nm   : etiqueta de texto para nombrar carpetas y CSV
#   includes  : lista de líneas .include listas para insertar en el deck

TECHNOLOGIES = [
    # FinFET — dos archivos por nodo (nfet + pfet)
    {
        "familia": "finfet",
        "nodo":    "7nm",
        "includes": [
            r".include 'SPICE_FINFET_MODELS\7nm\7nfet.pm'",
            r".include 'SPICE_FINFET_MODELS\7nm\7pfet.pm'",
        ],
    },
    {
        "familia": "finfet",
        "nodo":    "10nm",
        "includes": [
            r".include 'SPICE_FINFET_MODELS\10nm\10nfet.pm'",
            r".include 'SPICE_FINFET_MODELS\10nm\10pfet.pm'",
        ],
    },
    {
        "familia": "finfet",
        "nodo":    "14nm",
        "includes": [
            r".include 'SPICE_FINFET_MODELS\14nm\14nfet.pm'",
            r".include 'SPICE_FINFET_MODELS\14nm\14pfet.pm'",
        ],
    },
    {
        "familia": "finfet",
        "nodo":    "16nm",
        "includes": [
            r".include 'SPICE_FINFET_MODELS\16nm\16nfet.pm'",
            r".include 'SPICE_FINFET_MODELS\16nm\16pfet.pm'",
        ],
    },
    {
        "familia": "finfet",
        "nodo":    "20nm",
        "includes": [
            r".include 'SPICE_FINFET_MODELS\20nm\20nfet.pm'",
            r".include 'SPICE_FINFET_MODELS\20nm\20pfet.pm'",
        ],
    },
    # MOSFET bulk — un solo archivo por nodo
    {
        "familia": "mosfet",
        "nodo":    "22nm_bulk",
        "includes": [
            r".include 'SPICE_MOSFET_MODELS\22nm\22nm_bulk.pm'",
        ],
    },
    {
        "familia": "mosfet",
        "nodo":    "45nm_bulk",
        "includes": [
            r".include 'SPICE_MOSFET_MODELS\45nm\45nm_bulk.pm'",
        ],
    },
    {
        "familia": "mosfet",
        "nodo":    "65nm_bulk",
        "includes": [
            r".include 'SPICE_MOSFET_MODELS\65nm\65nm_bulk.pm'",
        ],
    },
    {
        "familia": "mosfet",
        "nodo":    "90nm_bulk",
        "includes": [
            r".include 'SPICE_MOSFET_MODELS\90nm\90nm_bulk.pm'",
        ],
    },
    {
        "familia": "mosfet",
        "nodo":    "130nm_bulk",
        "includes": [
            r".include 'SPICE_MOSFET_MODELS\130nm\130nm_bulk.pm'",
        ],
    },
]

# --- Rutas del proyecto ---------------------------------------------------
TEMPLATE_PATH  = "base_deck.sp.template"
RESULTS_DIR    = "results"
OUTPUT_CSV     = "output.csv"

# --- Comando HSPICE -------------------------------------------------------
# Ajusta si hspice no está en el PATH o tiene flags adicionales
HSPICE_CMD     = "hspice"
