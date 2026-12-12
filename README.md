# Sistema de inferencia difusa para la calidad del aire en la CDMX

Evaluación del **riesgo a la salud** por calidad del aire en la Ciudad de México mediante un
**sistema de inferencia difusa tipo Mamdani**, implementado **desde cero** (solo NumPy, sin
ChatGPT, LLMs ni APIs de IA), sobre **datos abiertos reales** de la red RAMA de la SEDEMA.

> **Proyecto Final — Sistemas Inteligentes · Grupo 1754 · FES Acatlán, UNAM**

🔗 **Aplicación interactiva:** https://alexvg01.github.io/fuzzy-aire-cdmx/

📓 **Cuaderno ejecutable (Google Colab):** [![Abrir en Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/alexvg01/fuzzy-aire-cdmx/blob/main/notebooks/Aire_Difuso_CDMX.ipynb) — ábrelo y pulsa *Entorno de ejecución → Ejecutar todo*; descarga los datos solo.

🎬 **Video de presentación (5 min):** en la [aplicación](https://alexvg01.github.io/fuzzy-aire-cdmx/#video) o en `docs/video-proyecto.mp4`

---

## El problema

El índice oficial (*Índice AIRE y SALUD*, NOM-172-SEMARNAT-2019) reporta únicamente el
**peor contaminante** (un máximo de subíndices), con umbrales rígidos y la **misma
recomendación para todos**, sin distinguir a los grupos sensibles.

## La solución

Un sistema difuso que **combina O₃ y PM₂.₅** de forma continua y **personaliza** el riesgo
según la sensibilidad del grupo expuesto, entregando un riesgo 0–100, una categoría y una
recomendación de salud.

> Da continuidad al trabajo del equipo sobre lógica difusa en la exposición del **tema e)** del
> curso, «Lógica difusa, razonamiento con sentido común y creatividad» (Revista IA).

| Entrada | Universo | Términos |
|---|---|---|
| O₃ (ozono) | 0–90 ppb | Baja, Media, Alta |
| PM₂.₅ | 0–120 µg/m³ | Baja, Media, Alta |
| Sensibilidad | 0–10 | General, Sensible |
| **Riesgo** (salida) | 0–100 | Bueno, Moderado, Alto, Muy alto, Extremo |

El motor ejecuta: **fuzzificación → evaluación de 18 reglas (AND = mín) → implicación
(recorte) → agregación (máx) → defuzzificación (centroide)**.

---

## Cómo correr

**Lo más rápido — Google Colab:** pulsa el botón _Abrir en Colab_ de arriba y luego *Entorno de ejecución → Ejecutar todo*. No instala nada en tu equipo; el cuaderno descarga los datos del repo automáticamente.

O localmente:

```bash
git clone https://github.com/alexvg01/fuzzy-aire-cdmx.git
cd fuzzy-aire-cdmx
pip install -r requirements.txt

python src/sistema_aire.py     # prueba rápida del motor en consola
python src/figuras.py          # valida sobre 3,073 días y genera las figuras en figs/
python -m pytest tests/ -q     # (o) python tests/casos_prueba.py  -> casos de prueba
```

La aplicación web (`docs/index.html`) es estática: ábrela en el navegador o publícala con GitHub
Pages (*Settings → Pages → Branch main → /docs*).

---

## Estructura

```
fuzzy-aire-cdmx/
├── src/
│   ├── fuzzy.py            # motor Mamdani genérico (membresías, inferencia, defuzzificación)
│   ├── sistema_aire.py     # variables, 18 reglas y función evaluar()
│   ├── figuras.py          # validación sobre los datos + figuras del documento
│   └── exportar_casos.py   # exporta casos y reglas a docs/casos.json
├── tests/
│   └── casos_prueba.py     # 6 casos de prueba + monotonía (sensible ≥ general)
├── notebooks/
│   └── Aire_Difuso_CDMX.ipynb   # cuaderno de Colab ejecutable
├── data/
│   ├── calidad_aire_cdmx_diario_2015_2023.csv   # datos RAMA (SEDEMA, CC-BY-4.0)
│   └── resultados_fuzzy.csv                      # salida del sistema por día
├── figs/                   # figuras generadas
└── docs/
    └── index.html          # aplicación interactiva (GitHub Pages)
```

---

## Datos

Red Automática de Monitoreo Atmosférico (**RAMA**), subsistema del SIMAT de la **SEDEMA-CDMX**,
publicada como datos abiertos en `datos.cdmx.gob.mx` bajo licencia **CC-BY-4.0**. Se usan los
promedios diarios 2015–2023 de **O₃** y **PM₂.₅**.

## Resultado destacado

Los días que el sistema clasifica como **«Extremadamente mala»** coinciden con **contingencias
ambientales reales** —11 al 14 de mayo de 2019 (humo de incendios + ozono) y mayo de 2016—,
detectadas sin que el sistema tuviera conocimiento de esos eventos.

## Equipo

- Martínez Hernández Ricardo Ramón
- Toledo Hernández Misael
- Villalobos Gonzalez Alejandro

Prof. Javier Rosas Hernández — Grupo 1754, Sistemas Inteligentes, FES Acatlán (UNAM).

## Licencia

Código bajo licencia MIT (ver `LICENSE`). Los datos pertenecen a la SEDEMA-CDMX (CC-BY-4.0).
