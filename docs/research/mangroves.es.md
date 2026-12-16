# Monitoreo de manglares

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 2 publications (2 with abstract). Edit freely; running summarize again replaces this text. -->

Los manglares protegen las costas, sustentan la biodiversidad y proporcionan recursos esenciales para las comunidades costeras, aunque están expuestos a las actividades humanas y a la variabilidad climática. En El Salvador, varias áreas de manglar están protegidas como sitios Ramsar, pero los datos de largo plazo sobre cómo cambia su cobertura son limitados. Sin esa evidencia, es difícil saber si la protección está funcionando, juzgar qué presiones son las más importantes o planificar un manejo sostenible del territorio. Por ello nos propusimos construir una forma confiable y asequible de dar seguimiento a la cobertura de manglar a lo largo del tiempo.

Utilizamos imágenes satelitales de acceso abierto, en particular la reflectancia de superficie Sentinel-2 Nivel-2A, porque no tiene costo y puede repetirse año tras año. A partir de estas imágenes calculamos el NDVI, el índice de vegetación que refleja la salud y la densidad de la vegetación. Luego aplicamos umbrales de NDVI tomados de la literatura para separar la vegetación dominada por manglar de otras coberturas del suelo. Procesamos los datos con herramientas GIS, a saber, QGIS y Python, y comparamos los mapas de cobertura resultantes entre años para describir los cambios en la distribución espacial.

Aplicamos este flujo de trabajo a humedales costeros protegidos de El Salvador. En el sitio Ramsar Bahía de Jiquilisco analizamos la dinámica del manglar entre 2017 y 2024. En el occidente de El Salvador evaluamos el sitio Ramsar Barra de Santiago y las áreas protegidas cercanas de Metalio y Garita Palmera entre 2015 y 2023. Para cada área produjimos una serie temporal de mapas de cobertura de manglar, que pueden compararse de un año a otro.

En la Bahía de Jiquilisco observamos fluctuaciones en la cobertura de manglar que apuntan a la influencia combinada de la variabilidad climática y las actividades humanas. En los sitios del occidente encontramos una disminución persistente de la extensión del manglar en las tres áreas, y Garita Palmera perdió aproximadamente el 75 % de su cobertura en relación con 2015. Estos resultados muestran que los datos de Sentinel-2, disponibles libremente, pueden servir como línea base para el monitoreo de largo plazo donde los datos de campo son escasos. Además, ofrecen a las decisiones de conservación y manejo del territorio una base de evidencia que puede actualizarse de forma continua.
<!-- END generated:summary -->

![Raíces de mangle en aguas costeras](../images_index/mangrove.jpg){ loading=lazy }
Foto: organizatuempresa / Pixabay

## Publicaciones

<!-- BEGIN generated:publications -->
**O.O. Flores-Cortez**, **C. Pocasangre**, **F. Arévalo**, R. G. Galán, S. Hernández, and M. Z. Landaverde (2026). [Temporal Analysis of Mangrove Cover Dynamics Using Remote Sensing and GIS in the Ramsar Site of Jiquilisco Bay, El Salvador](https://www.researchgate.net/publication/405253467_Temporal_Analysis_of_Mangrove_Cover_Dynamics_Using_Remote_Sensing_and_GIS_in_the_Ramsar_Site_of_Jiquilisco_Bay_El_Salvador). In: Huang, G., Huang, G., Li, Y., Zeng, Y. (eds) Environmental Science and Technology: Sustainable Development IV. ICEST 2025. Environmental Science and Engineering. Springer, Cham. [doi: 10.1007/978-3-032-19811-2_10](https://doi.org/10.1007/978-3-032-19811-2_10)

**O. O. Flores-Cortez**, **C. O. Pocasangre**, **F. Arévalo**, R. Bonilla, R. Salgado, and J. Zuñiga (2026). [Remote Sensing Temporal Study of Mangrove Cover Changes in the Barra de Santiago Reserve, El Salvador](https://doi.org/10.1109/igarss60577.2026.11730368). IEEE International Geoscience and Remote Sensing Symposium (IGARSS), pp. 3866–3870. [doi: 10.1109/igarss60577.2026.11730368](https://doi.org/10.1109/igarss60577.2026.11730368)
<!-- END generated:publications -->

<!-- Translated by `main.py translate` from research/mangroves.md (source fae5df8b) on 2026-12-16 with anthropic/claude-sonnet-5.5. Corrections can be made here; translate rewrites this page only when the English page changes. -->
