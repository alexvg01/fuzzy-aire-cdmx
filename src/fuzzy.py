"""
fuzzy.py — Motor de inferencia difusa tipo Mamdani implementado desde cero.

Dependencias: solo NumPy (no se usa ninguna librería de lógica difusa ni API de IA).

El motor soporta:
  - Funciones de membresía triangular y trapezoidal.
  - Variables lingüísticas con varios términos (conjuntos difusos).
  - Reglas con antecedentes combinados por AND (min) u OR (max).
  - Implicación de Mamdani (recorte / clipping con min).
  - Agregación por máximo de los consecuentes recortados.
  - Defuzzificación por centroide (centro de gravedad).

Cada inferencia devuelve además una "traza" completa (grados de pertenencia,
activación de cada regla y curva agregada) que sirve para EXPLICAR la decisión
del sistema y para generar las figuras del documento.
"""
from __future__ import annotations
import numpy as np


# --------------------------------------------------------------------------- #
# 1. Funciones de membresía
# --------------------------------------------------------------------------- #
def trimf(x, a, b, c):
    """Membresía triangular con vértices (a, b, c). a <= b <= c."""
    x = np.asarray(x, dtype=float)
    y = np.zeros_like(x)
    # rama ascendente a..b
    if b > a:
        idx = (x > a) & (x <= b)
        y[idx] = (x[idx] - a) / (b - a)
    # rama descendente b..c
    if c > b:
        idx = (x > b) & (x < c)
        y[idx] = (c - x[idx]) / (c - b)
    # pico
    y[x == b] = 1.0
    return y


def trapmf(x, a, b, c, d):
    """Membresía trapezoidal con vértices (a, b, c, d). a <= b <= c <= d."""
    x = np.asarray(x, dtype=float)
    y = np.zeros_like(x)
    if b > a:
        idx = (x > a) & (x < b)
        y[idx] = (x[idx] - a) / (b - a)
    # meseta
    y[(x >= b) & (x <= c)] = 1.0
    if d > c:
        idx = (x > c) & (x < d)
        y[idx] = (d - x[idx]) / (d - c)
    return y


# --------------------------------------------------------------------------- #
# 2. Conjuntos y variables difusas
# --------------------------------------------------------------------------- #
class ConjuntoDifuso:
    """Un término lingüístico (p. ej. 'Alta') con su función de membresía."""

    def __init__(self, nombre: str, tipo: str, params: tuple):
        self.nombre = nombre
        self.tipo = tipo          # 'tri' | 'trap'
        self.params = params

    def grado(self, x):
        if self.tipo == "tri":
            return trimf(x, *self.params)
        elif self.tipo == "trap":
            return trapmf(x, *self.params)
        raise ValueError(f"Tipo de MF desconocido: {self.tipo}")


class VariableDifusa:
    """Variable lingüística: un universo de discurso + varios términos."""

    def __init__(self, nombre: str, umin: float, umax: float, resolucion: int = 501):
        self.nombre = nombre
        self.universo = np.linspace(umin, umax, resolucion)
        self.terminos: dict[str, ConjuntoDifuso] = {}

    def agregar(self, nombre: str, tipo: str, params: tuple) -> "VariableDifusa":
        self.terminos[nombre] = ConjuntoDifuso(nombre, tipo, params)
        return self

    def fuzzificar(self, valor: float) -> dict:
        """Grado de pertenencia de un valor crudo a cada término."""
        return {t: float(c.grado(valor)) for t, c in self.terminos.items()}

    def curva(self, termino: str) -> np.ndarray:
        """Curva de membresía de un término sobre todo el universo (para graficar)."""
        return self.terminos[termino].grado(self.universo)


# --------------------------------------------------------------------------- #
# 3. Reglas
# --------------------------------------------------------------------------- #
class Regla:
    """
    Regla difusa:  SI <antecedentes> ENTONCES <consecuente>.
    antecedentes: lista de (variable, termino)
    consecuente : (variable_salida, termino)
    operador    : 'min' (AND) u 'max' (OR) para combinar antecedentes.
    """

    def __init__(self, antecedentes, consecuente, operador="min", nombre=""):
        self.antecedentes = antecedentes
        self.consecuente = consecuente
        self.operador = operador
        self.nombre = nombre

    def activacion(self, grados: dict) -> float:
        vals = [grados[v][t] for (v, t) in self.antecedentes]
        return min(vals) if self.operador == "min" else max(vals)

    def __str__(self):
        ant = " Y ".join(f"{v}={t}" for v, t in self.antecedentes)
        return f"SI {ant} ENTONCES Riesgo={self.consecuente[1]}"


# --------------------------------------------------------------------------- #
# 4. Sistema de inferencia Mamdani
# --------------------------------------------------------------------------- #
class SistemaMamdani:
    def __init__(self, entradas: dict, salida: VariableDifusa, reglas: list):
        self.entradas = entradas      # nombre -> VariableDifusa
        self.salida = salida
        self.reglas = reglas

    def inferir(self, valores: dict) -> dict:
        """
        valores: {nombre_variable: valor_crudo}
        Devuelve un diccionario con el valor crudo de salida (centroide) y la traza.
        """
        # --- (a) Fuzzificación de las entradas ---
        grados = {nombre: var.fuzzificar(valores[nombre])
                  for nombre, var in self.entradas.items()}

        # --- (b) Evaluación de reglas + implicación (recorte) ---
        u = self.salida.universo
        agregado = np.zeros_like(u)
        traza_reglas = []
        for r in self.reglas:
            w = r.activacion(grados)                       # fuerza de disparo
            mf_cons = self.salida.terminos[r.consecuente[1]].grado(u)
            recortado = np.minimum(w, mf_cons)             # implicación de Mamdani
            agregado = np.maximum(agregado, recortado)     # agregación por máximo
            traza_reglas.append({"regla": str(r), "consecuente": r.consecuente[1],
                                 "activacion": round(w, 4)})

        # --- (c) Defuzzificación por centroide ---
        if agregado.sum() == 0:
            crisp = float(np.mean(u))                      # sin reglas activas
        else:
            crisp = float(np.sum(u * agregado) / np.sum(agregado))

        return {
            "entradas": valores,
            "grados": grados,
            "reglas": traza_reglas,
            "universo_salida": u,
            "agregado": agregado,
            "riesgo": crisp,
        }
