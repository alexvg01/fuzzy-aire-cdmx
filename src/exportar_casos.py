import json, sistema_aire as S
casos = [
    ("Buena calidad del aire",          "—",          12.0, 10.0, 2.0),
    ("Calidad aceptable",               "—",          30.0, 20.0, 2.0),
    ("Mala (ambos contaminantes)",      "—",          45.0, 42.0, 2.0),
    ("Pico de ozono primaveral",        "2022-05-21", 67.4, 39.0, 2.0),
    ("Contingencia por PM2.5 (general)","2019-05-13", 55.1, 78.9, 2.0),
    ("Mismo aire que el caso 2, grupo sensible", "—", 30.0, 20.0, 9.0),
]
out = []
for nombre, fecha, o3, pm, s in casos:
    r = S.evaluar(o3, pm, s)
    # regla dominante
    dom = max(r["reglas"], key=lambda x: x["activacion"])
    grp = "Sensible" if s >= 5 else "General"
    out.append(dict(nombre=nombre, fecha=fecha, o3=o3, pm=pm, grupo=grp,
                    riesgo=round(r["riesgo"],1), categoria=r["categoria"],
                    reco=r["recomendacion"], dom=dom["regla"], act=dom["activacion"]))
    print(f"{nombre:<34} O3={o3:<5} PM={pm:<5} {grp:<9} -> {r['riesgo']:>5.1f} {r['categoria']}")

# tabla de reglas
reglas = []
for (o3t,pmt),base in S._BASE.items():
    reglas.append([o3t,pmt,"General",base])
    reglas.append([o3t,pmt,"Sensible",S._SUBE[base]])

json.dump({"casos":out,"reglas":reglas}, open("../docs/casos.json","w"), ensure_ascii=False, indent=1)
print("\nJSON -> docs/casos.json  | reglas:",len(reglas))
