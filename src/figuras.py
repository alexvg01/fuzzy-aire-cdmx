"""
figuras.py — Valida el sistema difuso sobre los datos reales y genera las
figuras del documento: funciones de membresía, superficie de control, traza de
inferencia y distribución de categorías.
"""
import os, sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

sys.path.insert(0, os.path.dirname(__file__))
import sistema_aire as S

FIGS = os.path.join(os.path.dirname(__file__), "..", "figs")
DATA = os.path.join(os.path.dirname(__file__), "..", "data",
                    "calidad_aire_cdmx_diario_2015_2023.csv")
os.makedirs(FIGS, exist_ok=True)

# Colores Índice AIRE Y SALUD (SEDEMA)
COL_CAT = {"Buena": "#00a651", "Aceptable": "#ffd500", "Mala": "#f7941d",
           "Muy mala": "#ed1c24", "Extremadamente mala": "#7d287d"}
COL_TERM = {"Baja": "#2b8cbe", "Media": "#fdae61", "Alta": "#d7191c",
            "General": "#2b8cbe", "Sensible": "#d7191c",
            "Bueno": "#00a651", "Moderado": "#ffd500", "Alto": "#f7941d",
            "MuyAlto": "#ed1c24", "Extremo": "#7d287d"}
plt.rcParams.update({"font.size": 11, "axes.grid": True, "grid.alpha": 0.25,
                     "axes.spines.top": False, "axes.spines.right": False})


def fig_membresias():
    fig, axes = plt.subplots(2, 2, figsize=(11, 7))
    for ax, var in zip(axes.ravel(), [S.O3, S.PM25, S.SENS, S.RIESGO]):
        for t in var.terminos:
            ax.plot(var.universo, var.curva(t), lw=2.2,
                    color=COL_TERM.get(t, None), label=t)
            ax.fill_between(var.universo, var.curva(t), alpha=0.08,
                            color=COL_TERM.get(t, None))
        ax.set_title(var.nombre, fontweight="bold")
        ax.set_ylim(-0.03, 1.05)
        ax.set_ylabel("grado de pertenencia")
        ax.legend(fontsize=9, loc="upper right", ncol=1, framealpha=0.9)
    axes[0, 0].set_xlabel("O$_3$ [ppb]")
    axes[0, 1].set_xlabel("PM$_{2.5}$ [µg/m³]")
    axes[1, 0].set_xlabel("Sensibilidad [0–10]")
    axes[1, 1].set_xlabel("Riesgo [0–100]")
    fig.suptitle("Funciones de membresía del sistema difuso", fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "membresias.png"), dpi=140)
    plt.close(fig)
    print("  -> membresias.png")


def fig_superficie():
    o3 = np.linspace(0, 80, 60)
    pm = np.linspace(0, 110, 60)
    Z = np.zeros((len(pm), len(o3)))
    for i, p in enumerate(pm):
        for j, o in enumerate(o3):
            Z[i, j] = S.evaluar(o, p, 2.0)["riesgo"]
    fig, ax = plt.subplots(figsize=(7.4, 5.8))
    cmap = LinearSegmentedColormap.from_list(
        "ias", ["#00a651", "#ffd500", "#f7941d", "#ed1c24", "#7d287d"])
    im = ax.pcolormesh(o3, pm, Z, cmap=cmap, vmin=0, vmax=100, shading="auto")
    cs = ax.contour(o3, pm, Z, levels=[20, 40, 63, 83], colors="k",
                    linewidths=0.8, alpha=0.6)
    ax.clabel(cs, fmt="%d", fontsize=8)
    ax.set_xlabel("O$_3$ [ppb]"); ax.set_ylabel("PM$_{2.5}$ [µg/m³]")
    ax.set_title("Superficie de control del riesgo (población general)",
                 fontweight="bold")
    cb = fig.colorbar(im, ax=ax); cb.set_label("Riesgo [0–100]")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "superficie_control.png"), dpi=140)
    plt.close(fig)
    print("  -> superficie_control.png")


def fig_traza(o3=67.4, pm=39.0, sens=2.0, etiqueta="2022-05-21 (O₃ alto)"):
    r = S.evaluar(o3, pm, sens)
    u = r["universo_salida"]; agg = r["agregado"]
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for t in S.RIESGO.terminos:
        ax.plot(u, S.RIESGO.curva(t), "--", lw=1, color=COL_TERM[t], alpha=0.55)
    ax.fill_between(u, agg, color="#555", alpha=0.35, label="conjunto agregado")
    ax.axvline(r["riesgo"], color="k", lw=2)
    ax.text(r["riesgo"] + 1, 0.9, f"centroide = {r['riesgo']:.1f}\n{r['categoria']}",
            fontweight="bold")
    ax.set_xlabel("Riesgo [0–100]"); ax.set_ylabel("pertenencia")
    ax.set_ylim(-0.03, 1.05)
    ax.set_title(f"Traza de inferencia — {etiqueta}\n"
                 f"O₃={o3} ppb, PM₂.₅={pm} µg/m³, sens={sens}", fontweight="bold")
    ax.legend(loc="upper left", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "traza_inferencia.png"), dpi=140)
    plt.close(fig)
    print("  -> traza_inferencia.png")


def validar_dataset():
    df = pd.read_csv(DATA)
    out = df.apply(lambda row: S.evaluar(row["O3"], row["PM25"], 2.0), axis=1)
    df["riesgo"] = [o["riesgo"] for o in out]
    df["categoria"] = [o["categoria"] for o in out]
    orden = ["Buena", "Aceptable", "Mala", "Muy mala", "Extremadamente mala"]
    conteo = df["categoria"].value_counts().reindex(orden).fillna(0).astype(int)
    print("\nDistribución de categorías (población general, 3073 días):")
    for k in orden:
        print(f"  {k:<22}{conteo[k]:>5}  ({100*conteo[k]/len(df):4.1f}%)")

    # barras
    fig, ax = plt.subplots(figsize=(7.5, 4.3))
    ax.bar(orden, conteo.values, color=[COL_CAT[k] for k in orden],
           edgecolor="k", linewidth=0.5)
    for i, v in enumerate(conteo.values):
        ax.text(i, v + 15, str(v), ha="center", fontsize=9)
    ax.set_ylabel("días"); ax.set_title(
        "Clasificación del sistema difuso — CDMX 2015–2023 (población general)",
        fontweight="bold")
    ax.tick_params(axis="x", rotation=15)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGS, "distribucion_categorias.png"), dpi=140)
    plt.close(fig)
    print("  -> distribucion_categorias.png")
    return df


if __name__ == "__main__":
    print("Generando figuras...")
    fig_membresias()
    fig_superficie()
    fig_traza()
    df = validar_dataset()
    df.to_csv(os.path.join(os.path.dirname(__file__), "..", "data",
              "resultados_fuzzy.csv"), index=False)
    print("\nListo. Ejemplos con riesgo más alto:")
    print(df.nlargest(5, "riesgo")[["fecha", "O3", "PM25", "riesgo", "categoria"]]
          .to_string(index=False))
