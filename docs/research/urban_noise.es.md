# Monitoreo del ruido urbano

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 2 publications (1 with abstract). Edit freely; running summarize again replaces this text. -->

El ruido es una de las formas más visibles de contaminación urbana, y el tráfico y las aglomeraciones son sus principales fuentes en los centros densos de las ciudades. Las estaciones fijas de monitoreo son costosas y describen solo unos pocos puntos de una ciudad, por lo que a menudo el ruido no se mide donde las personas realmente caminan, trabajan y compran. Esta brecha es importante para las ciudades de los países en desarrollo, incluida San Salvador, donde los presupuestos son limitados y las autoridades necesitan evidencia asequible para gestionar el ruido. Por ello nos preguntamos cómo un sistema portátil de bajo costo puede mostrar el sonido a nivel de calle y su variación en el espacio y el tiempo.

Abordamos el problema con un diseño móvil de Internet de las Cosas. Un nodo portátil lleva un sensor de nivel sonoro que reporta en dB SPL, junto con posicionamiento, de modo que cada lectura queda georreferenciada. El nodo envía sus datos por GSM a una plataforma en línea que los almacena y procesa, y nosotros convertimos los registros en mapas de calor basados en GIS. Los datos se recopilan recorriendo a pie rutas peatonales planificadas. En un trabajo posterior añadimos la medición de la calidad del aire, con dióxido de carbono y compuestos orgánicos volátiles totales, y empleamos la interpolación por ponderación de distancia inversa (IDW) para construir perfiles espaciales continuos.

Construimos un nodo M-IoT portátil que mide el ruido y envía registros georreferenciados en tiempo real a una plataforma en la nube, donde aparecen en mapas en vivo. Lo probamos en el casco histórico del centro de San Salvador, la capital de El Salvador, durante cinco días de recopilación de datos a pie. Una versión posterior del sistema combina el ruido con mediciones de contaminación del aire, entre ellas dióxido de carbono, compuestos orgánicos volátiles totales y un índice de calidad del aire. Nuevamente utilizamos San Salvador como caso de estudio para esta versión ampliada.

La campaña en el centro mostró patrones claros en el ruido. Los niveles se mantuvieron dentro de los límites aceptables, por debajo de 60 dB, durante una parte del día. Sin embargo, por la tarde alcanzaron entre 70 y 90 dB en la mayor parte del área estudiada, con picos de hasta 110 dB en el parque Libertad y en las intersecciones principales. El ruido elevado coincidió con un intenso tráfico vehicular y con la actividad peatonal. El sistema es rentable y escalable, y ofrece a las autoridades locales evidencia en vivo, basada en mapas, para la gestión del ruido. También se extiende de manera natural a la elaboración de perfiles combinados de ruido y calidad del aire.
<!-- END generated:summary -->

![Tráfico intenso en una carretera](../images_index/noise.jpg){ loading=lazy }
Foto: aled7 / Pixabay

## Publicaciones

<!-- BEGIN generated:publications -->
**O.O. Flores-Cortez**, **C. Pocasangre**, and **F. Arévalo** (2026). [A Low-Cost Portable MIoT System for Noise and Air Pollution Spatial Profiling: A Case Study in San Salvador](https://www.researchgate.net/publication/405253454_A_Low-Cost_Portable_MIoT_System_for_Noise_and_Air_Pollution_Spatial_Profiling_A_Case_Study_in_San_Salvador). In: Huang, G., Huang, G., Li, Y., Zeng, Y. (eds) Environmental Science and Technology: Sustainable Development IV. ICEST 2025. Environmental Science and Engineering. Springer, Cham. [doi: 10.1007/978-3-032-19811-2_20](https://doi.org/10.1007/978-3-032-19811-2_20)

**O. O. Flores-Cortez**, **F. Arévalo**, and **C. P. Jimenez** (2025). [Portable IoT-Based System for GIS Mapping of Urban Noise: a Case Study in Downtown San Salvador](https://www.researchgate.net/publication/392634811_Portable_IoT-Based_System_for_GIS_Mapping_of_Urban_Noise_a_Case_Study_in_Downtown_San_Salvador). 2025 IEEE Conference on Technologies for Sustainability (SusTech), Los Angeles, CA, USA, 2025, pp. 1-7. [doi: 10.1109/SusTech63138.2025.11025801](https://doi.org/10.1109/SusTech63138.2025.11025801)
<!-- END generated:publications -->

<!-- Translated by `main.py translate` from research/urban_noise.md (source 22b63a14) on 2026-12-16 with anthropic/claude-sonnet-5.5. Corrections can be made here; translate rewrites this page only when the English page changes. -->
