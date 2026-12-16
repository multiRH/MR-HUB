# Monitoreo de emisiones volcánicas

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 4 publications (4 with abstract). Edit freely; running summarize again replaces this text. -->

El Salvador cuenta con 23 volcanes con actividad pasada significativa, y los gases que liberan por cráteres y laderas, principalmente CO2, son una señal importante para evaluar el riesgo de erupción. El Ministerio de Medio Ambiente y Recursos Naturales (MARN) es responsable de este monitoreo, pero sus sensores LI-830 tienen más de 15 años de antigüedad. Carecen de enlaces inalámbricos, almacenamiento de datos y funciones móviles. Por ello, los vulcanólogos que trabajan en laderas expuestas necesitan ver las mediciones a medida que se toman, y requieren herramientas asequibles que mantengan la utilidad de estos instrumentos.

Actualizamos los sensores existentes en lugar de reemplazarlos. Siguiendo una arquitectura de referencia de IoT, combinamos el LI-830 con microcontroladores y transceptores inalámbricos de bajo costo: primero un ATmega328 con Bluetooth, y luego un ESP32 con un módulo SIM800L para GPRS. Almacenamos, procesamos y visualizamos los datos en una plataforma web construida con Python y herramientas de Google Cloud. También desarrollamos una aplicación para Android y un panel de control en línea. Posteriormente añadimos un diseño multisensor georreferenciado que mide CO2, SO2 y H2S.

Construimos un nodo IoT portátil que conecta el LI-830 a un teléfono mediante Bluetooth, y una estación móvil que envía las lecturas por GPRS a una base de datos y un panel de control en línea. La estación móvil se basa en el LI-830 disponible en la Escuela de Física de la Universidad de El Salvador. Probamos los sistemas en campo en el volcán de Santa Ana, donde realizamos un levantamiento del borde del cráter, y en el Cerro Pacho en una prueba piloto. También probamos un sistema multisensor en Los Infiernillos, una zona termal del volcán de San Vicente.

Nuestras pruebas de campo mostraron que sensores con décadas de antigüedad pueden entregar datos de CO2 inalámbricos y en tiempo real sin necesidad de nuevos instrumentos comerciales. En las pruebas del sistema multisensor en Santa Ana y San Vicente, la comparación con el equipo comercial del MARN mostró solo desviaciones menores. El sistema también registró fluctuaciones rápidas y concentraciones máximas. Ahora los investigadores obtienen transferencia inmediata de datos, almacenamiento centralizado y gráficos claros, lo que simplifica el análisis. En conjunto, estos resultados ofrecen a los vulcanólogos una herramienta de bajo costo para perfilar y mapear las emisiones de gases y para apoyar la gestión del riesgo volcánico y el monitoreo ambiental.
<!-- END generated:summary -->

![Rocas de lava debajo de un volcán cubierto de nubes](../images_index/volcano.jpg){ loading=lazy }
Foto: Pixaline / Pixabay

## Publicaciones

<!-- BEGIN generated:publications -->
D. A. Solis Marroquín, J. O. Comayagua Martínez, **O.O. Flores-Cortez**, **C. Pocasangre**, **F. Arévalo**, and B. H. Miranda (2025). [Estación móvil para la detección de dióxido de carbono en suelo volcánico](https://www.researchgate.net/publication/395209121_Estacion_movil_para_la_deteccion_de_dioxido_de_carbono_en_suelo_volcanico). Entorno, 1(79), 44–59. [doi: 10.5377/entorno.v1i78.19715](https://doi.org/10.5377/entorno.v1i78.19715)

**O. O. Flores-Cortez**, **F. Arévalo**, **C. P. Jimenez**, and B. Rivera (2025). [Design and Implementation of a Georeferenced Multi-Sensor System for Monitoring Volcanic Gases](https://laccei.org/LACCEI2025-Mexico/meta/FP657.html). 23rd LACCEI International Multi-Conference for Engineering, Education, and Technology, México City, México, 2025, ISBN: 978-628-96613-1-6. [doi: 10.18687/LACCEI2025.1.1.657](https://doi.org/10.18687/LACCEI2025.1.1.657)

**O. O. Flores-Cortez**, **C. O. Pocasangre**, **F. Arévalo**, D. A. Solis, J. O. Comayagua, and B. H. Miranda (2024). [IoT for CO2 Surveillance in Volcanic Soil Using a Web-Based Monitoring and the LI-830 sensor. Study case in Cerro Pacho, El Salvador](https://www.researchgate.net/publication/386168467_IoT_for_CO_2_Surveillance_in_Volcanic_Soil_Using_a_Web-Based_Monitoring_and_the_LI-830_sensor_Study_case_in_Cerro_Pacho_El_Salvador). 2024 International Symposium on Networks, Computers and Communications (ISNCC), Washington DC, DC, USA, 2024, pp. 1-5. [doi: 10.1109/ISNCC62547.2024.10759000](https://doi.org/10.1109/ISNCC62547.2024.10759000)

**C. O. Pocasangre**, **O. O. Flores-Cortez**, **F. Arévalo**, C. Arriaza, O. Aguilar and B. H. Miranda (2023). [An IoT Mobile System for CO2 Monitoring in Volcanic Soil using the LI-830 Sensor and an Android App](https://www.researchgate.net/publication/375787786_An_IoT_Mobile_System_for_CO_2_Monitoring_in_Volcanic_Soil_using_the_LI-830_Sensor_and_an_Android_App). 2023 International Conference on Networking, Sensing and Control (ICNSC), Marseille, France, 2023, pp. 1-6. [doi: 10.1109/ICNSC58704.2023.10318977](https://doi.org/10.1109/ICNSC58704.2023.10318977)
<!-- END generated:publications -->

<!-- Translated by `main.py translate` from research/volcan.md (source 384701d2) on 2026-12-16 with anthropic/claude-sonnet-5.5. Corrections can be made here; translate rewrites this page only when the English page changes. -->
