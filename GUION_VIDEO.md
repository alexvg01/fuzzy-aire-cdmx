# Guion del video (< 5 min)

**Proyecto:** Sistema de inferencia difusa para la calidad del aire en la CDMX
**Formato sugerido:** grabación de pantalla de la aplicación (`docs/index.html` /
`alexvg01.github.io/fuzzy-aire-cdmx`) + voz en off. Tiempo objetivo: 4:30.

---

### 0:00 – 0:30 · Introducción y problema
**Mostrar:** portada o la infografía.
**Decir:** «El índice oficial de calidad del aire reporta solo el contaminante más
desfavorable, con cortes rígidos y la misma recomendación para todos. Nosotros aplicamos
**lógica difusa** para combinar dos contaminantes —ozono y PM₂.₅— y personalizar el riesgo
según el grupo expuesto, usando datos abiertos reales de la CDMX.»

### 0:30 – 1:10 · El modelo
**Mostrar:** figura de funciones de membresía y la tabla de reglas (o la sección "¿Por qué?"
de la aplicación).
**Decir:** «Cada contaminante se describe con términos difusos —Baja, Media, Alta— mediante
funciones de membresía. El conocimiento está en una tabla de **18 reglas**; por ejemplo:
*si O₃ es Alta y PM₂.₅ es Media, el riesgo es Muy alto*. El motor es un sistema **Mamdani
implementado desde cero**, sin ChatGPT ni APIs.»

### 1:10 – 3:00 · La aplicación en vivo (lo central)
**Mostrar:** la aplicación; ir moviendo los sliders y usando los presets.
1. **Día limpio** (preset): O₃ 12, PM₂.₅ 10 → «Buena». Señalar el medidor en verde.
2. **Pico de ozono** (preset, 2022-05-21): O₃ 67.4 → sube a «Muy mala». Señalar cómo se
   activa la regla de O₃ Alta en el panel "¿Por qué?".
3. **Contingencia** (preset, 2019-05-13): O₃ 55, PM₂.₅ 79 → «Extremadamente mala» (92.9).
   **Mostrar la traza**: fuzzificación (O₃ Alta 80 %, PM₂.₅ Alta 97 %), regla activa y el
   **centroide** en la gráfica.
4. **Grupo sensible**: con el mismo aire, mover el slider a "Sensible" —personas con asma, niñez
   o personas mayores— y mostrar cómo el riesgo **sube de categoría** (p. ej. de Aceptable a
   Mala). Señalar que la app explica a qué población corresponde cada grupo. Este es el valor
   agregado frente al índice oficial.
**Decir (mientras):** «El sistema combina ambos contaminantes de forma continua y explica su
decisión paso a paso: fuzzifica las entradas, dispara las reglas, agrega y defuzzifica con el
centroide.»

### 3:00 – 4:00 · Validación con datos reales
**Mostrar:** figura de distribución de 3,073 días / el notebook de Colab.
**Decir:** «Aplicamos el sistema a 3,073 días reales de 2015 a 2023. Lo más importante: los
días que clasifica como *Extremadamente mala* coinciden con **contingencias ambientales
reales** —mayo de 2019, por humo de incendios, y mayo de 2016—, detectadas sin que el sistema
supiera de esos eventos. Es una validación externa de su comportamiento.»

### 4:00 – 4:30 · Implementación, limitaciones y cierre
**Mostrar:** el repositorio de GitHub (estructura) y el Colab.
**Decir:** «Todo está en Python con NumPy, más una aplicación web en JavaScript; el código, los
datos y el cuaderno de Colab están en el repositorio. Como limitación, trabajamos con
promedios diarios, que suavizan los picos horarios del ozono. En conclusión, demostramos que
una técnica de IA —la lógica difusa— puede aplicarse a información real para comunicar el
riesgo a la salud de forma combinada y personalizada.»

---

**Tips de grabación:** usa los botones de preset para que las transiciones sean limpias; graba
a pantalla completa; si narras en vivo, ensaya una vez con el cronómetro para no pasar de 5 min.
