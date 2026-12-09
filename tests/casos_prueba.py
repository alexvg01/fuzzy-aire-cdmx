"""
casos_prueba.py — Casos de prueba del sistema difuso (requisito: >= 5 casos).

Cubre las cinco categorías de calidad del aire, la personalización por grupo
sensible y la propiedad de monotonía (el riesgo del grupo sensible nunca es
menor que el de la población general).

Ejecutar:
    python tests/casos_prueba.py
    # o con pytest:
    python -m pytest tests/ -q
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from sistema_aire import evaluar

# (nombre, O3, PM2.5, sensibilidad, riesgo esperado, categoría esperada)
CASOS = [
    ("Buena calidad del aire",            12.0, 10.0, 2.0,  9.3, "Buena"),
    ("Calidad aceptable",                 30.0, 20.0, 2.0, 24.4, "Aceptable"),
    ("Mala (ambos contaminantes)",        45.0, 42.0, 2.0, 58.9, "Mala"),
    ("Pico de ozono (2022-05-21)",        67.4, 39.0, 2.0, 75.3, "Muy mala"),
    ("Contingencia PM2.5 (2019-05-13)",   55.1, 78.9, 2.0, 92.9, "Extremadamente mala"),
    ("Mismo aire que caso 2, sensible",   30.0, 20.0, 9.0, 45.4, "Mala"),
]


def test_casos():
    """Cada caso produce la categoría y el riesgo esperados (tolerancia 0.5)."""
    for nombre, o3, pm, s, r_esp, cat_esp in CASOS:
        res = evaluar(o3, pm, s)
        assert res["categoria"] == cat_esp, f"{nombre}: {res['categoria']} != {cat_esp}"
        assert abs(res["riesgo"] - r_esp) < 0.5, f"{nombre}: {res['riesgo']:.1f} != {r_esp}"


def test_monotonia_sensibilidad():
    """El grupo sensible nunca tiene menor riesgo que la población general."""
    for o3 in range(0, 90, 10):
        for pm in range(0, 120, 15):
            rg = evaluar(o3, pm, 2.0)["riesgo"]
            rs = evaluar(o3, pm, 9.0)["riesgo"]
            assert rs >= rg - 1e-6, f"O3={o3} PM={pm}: sensible {rs:.1f} < general {rg:.1f}"


def test_cobertura_categorias():
    """Los casos de prueba abarcan las cinco categorías."""
    cats = {evaluar(o3, pm, s)["categoria"] for _, o3, pm, s, _, _ in CASOS}
    for c in ["Buena", "Aceptable", "Mala", "Muy mala", "Extremadamente mala"]:
        assert c in cats, f"Falta cubrir la categoría {c}"


if __name__ == "__main__":
    print(f"{'Caso':<34}{'O3':>6}{'PM25':>7}{'Sens':>6}{'Riesgo':>8}  Categoría")
    print("-" * 80)
    for nombre, o3, pm, s, _, _ in CASOS:
        r = evaluar(o3, pm, s)
        print(f"{nombre:<34}{o3:>6.1f}{pm:>7.1f}{s:>6.1f}{r['riesgo']:>8.1f}  {r['categoria']}")
    test_casos(); test_monotonia_sensibilidad(); test_cobertura_categorias()
    print("\n✓ Todos los casos de prueba pasaron.")
