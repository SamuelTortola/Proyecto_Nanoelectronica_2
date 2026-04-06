# HSPICE Automation — Multiplicador FinFET/MOSFET

Automatiza el sweep de simulaciones HSPICE para medir **potencia dinámica y estática**
del multiplicador a través de múltiples tecnologías, valores de VDD y temperaturas.

---

## Estructura del proyecto

```
hspice_automation/
├── base_deck.sp.template   # Deck SPICE con placeholders
├── config.py               # Todos los parámetros del sweep (editar aquí)
├── simulate.py             # Orquestador principal  ← PUNTO DE ENTRADA
├── deck_renderer.py        # Genera .sp desde el template
├── runner.py               # Ejecuta HSPICE via subprocess
├── parser.py               # Lee .mt0 y extrae valores .measure
├── results/                # Carpetas por punto del sweep (auto-generado)
│   └── 7nm_vdd1.0_temp27/
│       ├── pass1.sp / pass1.mt0   # Pass 1: path_delay
│       └── pass2.sp / pass2.mt0   # Pass 2: potencia
├── output.csv              # Tabla resumen final (auto-generado)
└── simulate.log            # Log completo de la corrida (auto-generado)
```

---

## Requisitos

- Python 3.8+
- `hspice` disponible en el PATH del cluster
- Los modelos `.pm` y `starrc_results.spf` accesibles desde el directorio de trabajo

---

## Uso

```bash
# Desde el directorio hspice_automation/
python simulate.py
```

La corrida genera automáticamente:
- Una carpeta por punto `results/<nodo>_vdd<V>_temp<T>/`
- `output.csv` con los resultados consolidados
- `simulate.log` con el log completo

---

## Estrategia de simulación: Two-Pass

Cada punto `(tecnología, VDD, temperatura)` se simula en **dos pasadas**:

```
Pass 1  →  Detecta path_delay
              .measure tran path_delay trig V(CLK) val='0.5*VDD' rise=3
                                       targ V(Q0)  val='0.5*VDD' fall=1

Pass 2  →  Mide potencia con ventanas calculadas
              Ventana dinámica : [path_delay - 0.05ns,  path_delay + 0.05ns]
              Ventana estática : [path_delay + periodo/4, ... + 10ns]
              .measure tran dynamic_power AVG P(X1) FROM=... TO=...
              .measure tran static_power  AVG P(X1) FROM=... TO=...
```

---

## Parámetros configurables (config.py)

| Parámetro | Default | Descripción |
|---|---|---|
| `VDD_VALUES` | [0.9..1.3] V | Voltajes del sweep |
| `TEMP_VALUES` | [0, 27, 85] °C | Temperaturas |
| `CLK_PERIOD_NS` | 200 ns | Período del CLK |
| `DYN_WINDOW_NS` | 0.1 ns | Ancho ventana dinámica (±0.05ns) |
| `STA_WINDOW_NS` | 10 ns | Duración ventana estática |
| `HSPICE_CMD` | `"hspice"` | Comando o ruta completa a HSPICE |

---

## Salida CSV

```
nodo, familia, vdd_V, temp_C, path_delay_ns, dynamic_power_W, static_power_W
7nm,  finfet,  1.0,   27,     412.345,       1.23e-04,        8.90e-06
...
```

---

## Troubleshooting

- **HSPICE no encontrado:** ajusta `HSPICE_CMD` en `config.py` con la ruta completa, ej. `/tools/synopsys/hspice/bin/hspice`
- **Medición FAILED:** revisa `results/<punto>/pass1.lis` — suele ser un problema de nodo no encontrado o modelo incorrecto
- **path_delay no encontrado en .mt0:** verifica que `V(CLK)` y `V(Q0)` son nodos accesibles en el netlist (no aplanados por StarRC)
