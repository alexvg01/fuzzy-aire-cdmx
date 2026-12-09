"""
sistema_aire.py — Definición del sistema difuso para evaluar el riesgo a la
salud por calidad del aire en la CDMX a partir de O3 y PM2.5, personalizado por
el nivel de sensibilidad de la población.

Entradas:
  - O3           ozono            [ppb]        -> {Baja, Media, Alta}
  - PM25         partículas finas [ug/m3]      -> {Baja, Media, Alta}
  - Sensibilidad grupo expuesto   [0-10]       -> {General, Sensible}
Salida:
  - Riesgo       índice 0-100  -> categoría {Buena, Aceptable, Mala, Muy mala,
                                             Extremadamente mala} + recomendación

Calibración de las funciones de membresía:
  - PM2.5: alineada a las bandas de 24 h del Índice AIRE Y SALUD
           (Buena <=25, Aceptable <=45, Mala <=79 ug/m3).
  - O3:    calibrada a la DISTRIBUCIÓN OBSERVADA de los promedios diarios de la
           CDMX (p50~30, p90~43, p99~53 ppb), porque trabajamos con promedios
           diarios y no con máximos horarios. Ver sección de limitaciones.
"""
from __future__ import annotations
from fuzzy import VariableDifusa, Regla, SistemaMamdani


# --------------------------------------------------------------------------- #
# Variables de entrada
# --------------------------------------------------------------------------- #
O3 = VariableDifusa("O3", 0, 90)
O3.agregar("Baja",  "trap", (0, 0, 20, 33))
O3.agregar("Media", "tri",  (25, 38, 51))
O3.agregar("Alta",  "trap", (43, 58, 90, 90))

PM25 = VariableDifusa("PM25", 0, 120)
PM25.agregar("Baja",  "trap", (0, 0, 18, 30))     # ~ Buena
PM25.agregar("Media", "tri",  (22, 40, 58))       # ~ Aceptable -> Mala
PM25.agregar("Alta",  "trap", (48, 80, 120, 120)) # ~ Mala y peor

SENS = VariableDifusa("Sensibilidad", 0, 10)
SENS.agregar("General",  "trap", (0, 0, 3, 6))
SENS.agregar("Sensible", "trap", (4, 7, 10, 10))

# --------------------------------------------------------------------------- #
# Variable de salida
# --------------------------------------------------------------------------- #
RIESGO = VariableDifusa("Riesgo", 0, 100)
RIESGO.agregar("Bueno",   "trap", (0, 0, 12, 24))
RIESGO.agregar("Moderado","tri",  (18, 32, 46))
RIESGO.agregar("Alto",    "tri",  (40, 54, 68))
RIESGO.agregar("MuyAlto", "tri",  (62, 76, 88))
RIESGO.agregar("Extremo", "trap", (82, 92, 100, 100))

# --------------------------------------------------------------------------- #
# Base de reglas (representación del conocimiento)
#
# Se construye como una tabla COMPLETA sobre O3 x PM2.5 x Sensibilidad (18 reglas).
# Para la población general el riesgo base combina ambos contaminantes tomando
# el "peor caso difuso"; para el grupo sensible se escala UNA categoría hacia
# arriba. Así el riesgo del grupo sensible siempre es >= al de la población
# general (monotonía), sin que el centroide pueda bajar por reglas-modificador.
# --------------------------------------------------------------------------- #
# Riesgo base (población general): filas = O3, columnas = PM2.5
_BASE = {
    ("Baja",  "Baja"):  "Bueno",    ("Baja",  "Media"): "Moderado", ("Baja",  "Alta"): "Alto",
    ("Media", "Baja"):  "Moderado", ("Media", "Media"): "Alto",     ("Media", "Alta"): "MuyAlto",
    ("Alta",  "Baja"):  "Alto",     ("Alta",  "Media"): "MuyAlto",  ("Alta",  "Alta"): "Extremo",
}
# Escalamiento para grupo sensible (una categoría arriba, tope en Extremo)
_SUBE = {"Bueno": "Moderado", "Moderado": "Alto", "Alto": "MuyAlto",
         "MuyAlto": "Extremo", "Extremo": "Extremo"}

REGLAS = []
for (o3t, pmt), base in _BASE.items():
    REGLAS.append(Regla([("O3", o3t), ("PM25", pmt), ("Sensibilidad", "General")],
                        ("Riesgo", base)))
    REGLAS.append(Regla([("O3", o3t), ("PM25", pmt), ("Sensibilidad", "Sensible")],
                        ("Riesgo", _SUBE[base])))

SISTEMA = SistemaMamdani(entradas={"O3": O3, "PM25": PM25, "Sensibilidad": SENS},
                         salida=RIESGO, reglas=REGLAS)


# --------------------------------------------------------------------------- #
# Mapeo del riesgo crudo a categoría + recomendación (Índice AIRE Y SALUD)
# --------------------------------------------------------------------------- #
_CATEGORIAS = [
    (0,  20, "Buena",
     "Calidad del aire buena. Disfruta las actividades al aire libre."),
    (20, 40, "Aceptable",
     "Calidad aceptable. Las personas sensibles pueden hacer actividades al aire "
     "libre, considerando descansos."),
    (40, 63, "Mala",
     "Mala calidad del aire. Reduce las actividades físicas intensas al aire "
     "libre; los grupos sensibles deben limitar la exposición."),
    (63, 83, "Muy mala",
     "Muy mala. Evita las actividades al aire libre; los grupos sensibles deben "
     "permanecer en interiores."),
    (83, 101, "Extremadamente mala",
     "Extremadamente mala. Evita toda actividad al aire libre y mantén cerradas "
     "puertas y ventanas."),
]


def categoria(riesgo: float):
    """Convierte el riesgo crudo (0-100) en (categoría, recomendación)."""
    for lo, hi, nombre, reco in _CATEGORIAS:
        if lo <= riesgo < hi:
            return nombre, reco
    return _CATEGORIAS[-1][2], _CATEGORIAS[-1][3]


def evaluar(o3: float, pm25: float, sensibilidad: float = 2.0) -> dict:
    """
    Evalúa el sistema difuso para un día/hora.
      o3, pm25     : concentraciones crudas.
      sensibilidad : 0-10 (0 = población general, 10 = grupo muy sensible).
    Devuelve un dict con el riesgo, la categoría, la recomendación y la traza.
    """
    res = SISTEMA.inferir({"O3": o3, "PM25": pm25, "Sensibilidad": sensibilidad})
    cat, reco = categoria(res["riesgo"])
    res["categoria"] = cat
    res["recomendacion"] = reco
    return res


# --------------------------------------------------------------------------- #
# Prueba rápida al ejecutar el módulo directamente
# --------------------------------------------------------------------------- #
if __name__ == "__main__":
    casos = [
        ("Día limpio",            12.0, 10.0, 2.0),
        ("Invierno PM2.5 alto",   33.0, 86.9, 2.0),   # 2016-01-01 real
        ("Primavera O3 alto",     67.4, 39.0, 2.0),   # 2022-05-21 real
        ("PM2.5 alto + sensible", 33.0, 86.9, 9.0),
        ("Mixto moderado",        40.0, 42.0, 2.0),
    ]
    print(f"{'Caso':<24}{'O3':>6}{'PM25':>7}{'Sens':>6}{'Riesgo':>8}  Categoría")
    print("-" * 78)
    for nombre, o3, pm, s in casos:
        r = evaluar(o3, pm, s)
        print(f"{nombre:<24}{o3:>6.1f}{pm:>7.1f}{s:>6.1f}{r['riesgo']:>8.1f}  {r['categoria']}")
