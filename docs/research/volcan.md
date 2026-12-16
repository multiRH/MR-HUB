# Monitoring of volcanic emissions

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 4 publications (3 with abstract). Edit freely; running summarize again replaces this text. -->

El Salvador has 23 volcanoes with significant past activity, and these volcanoes release gases, mainly CO2, through their craters and slopes. Measuring the presence and intensity of these gases is essential for assessing eruption risk. The Ministry of Environment and Natural Resources (MARN) is responsible for this monitoring, but its LI-830 sensors are more than 15 years old. They have no wireless, storage or mobile functions. Replacing them is costly, so we asked how the instruments already in the field could be made to work as modern, connected monitoring tools.

We upgraded the existing LI-830 sensor with low-cost IoT technology instead of replacing it. We followed the IoT architecture reference model and built the node around inexpensive microcontrollers and wireless transceivers. We first used Bluetooth for short-range links to a phone, then moved to GPRS cellular transmission so data can leave the field immediately. On the software side, we wrote an Android app in Java, and we built a cloud platform with Python and Google Cloud tools for storage, processing and visualization. We also worked on georeferenced multi-sensor designs for volcanic gases.

Our first system paired an ATmega328 microcontroller with an HC06 Bluetooth transceiver and an Android app that shows and stores CO2 measurements as volcanologists walk. We tested it in a field survey on the Santa Ana volcano. We then built a second node around an ESP32 microcontroller and a SIM800L transceiver. It sends data to an online platform with a web dashboard for real-time viewing. We piloted this node at Cerro Pacho, and it now forms a mobile station at the Physics School of the University of El Salvador.

The work shows that a sensor more than 15 years old can become a wireless, real-time instrument with inexpensive components. Data now reach an online database as they are measured, so researchers no longer handle them by hand and can analyze them more quickly. The dashboard makes the results easier to read and interpret. The field tests on Santa Ana and Cerro Pacho show that the approach works on volcanic slopes. It gives volcanologists a practical way to profile and map CO2 emissions, and it points toward georeferenced multi-sensor monitoring of volcanic gases.
<!-- END generated:summary -->

![Lava rocks below a cloud-covered volcano](../images_index/volcano.jpg){ loading=lazy }
Photo: Pixaline / Pixabay

## Publications

<!-- BEGIN generated:publications -->
D. A. Solis Marroquín, J. O. Comayagua Martínez, **O.O. Flores-Cortez**, **C. Pocasangre**, **F. Arévalo**, and B. H. Miranda (2025). [Estación móvil para la detección de dióxido de carbono en suelo volcánico](https://www.researchgate.net/publication/395209121_Estacion_movil_para_la_deteccion_de_dioxido_de_carbono_en_suelo_volcanico). Entorno, 1(79), 44–59. [doi: 10.5377/entorno.v1i78.19715](https://doi.org/10.5377/entorno.v1i78.19715)

**O. O. Flores-Cortez**, **F. Arévalo**, **C. P. Jimenez**, and B. Rivera (2025). [Design and Implementation of a Georeferenced Multi-Sensor System for Monitoring Volcanic Gases](https://laccei.org/LACCEI2025-Mexico/meta/FP657.html). 23rd LACCEI International Multi-Conference for Engineering, Education, and Technology, México City, México, 2025, ISBN: 978-628-96613-1-6. [doi: 10.18687/LACCEI2025.1.1.657](https://doi.org/10.18687/LACCEI2025.1.1.657)

**O. O. Flores-Cortez**, **C. O. Pocasangre**, **F. Arévalo**, D. A. Solis, J. O. Comayagua, and B. H. Miranda (2024). [IoT for CO2 Surveillance in Volcanic Soil Using a Web-Based Monitoring and the LI-830 sensor. Study case in Cerro Pacho, El Salvador](https://www.researchgate.net/publication/386168467_IoT_for_CO_2_Surveillance_in_Volcanic_Soil_Using_a_Web-Based_Monitoring_and_the_LI-830_sensor_Study_case_in_Cerro_Pacho_El_Salvador). 2024 International Symposium on Networks, Computers and Communications (ISNCC), Washington DC, DC, USA, 2024, pp. 1-5. [doi: 10.1109/ISNCC62547.2024.10759000](https://doi.org/10.1109/ISNCC62547.2024.10759000)

**C. O. Pocasangre**, **O. O. Flores-Cortez**, **F. Arévalo**, C. Arriaza, O. Aguilar and B. H. Miranda (2023). [An IoT Mobile System for CO2 Monitoring in Volcanic Soil using the LI-830 Sensor and an Android App](https://www.researchgate.net/publication/375787786_An_IoT_Mobile_System_for_CO_2_Monitoring_in_Volcanic_Soil_using_the_LI-830_Sensor_and_an_Android_App). 2023 International Conference on Networking, Sensing and Control (ICNSC), Marseille, France, 2023, pp. 1-6. [doi: 10.1109/ICNSC58704.2023.10318977](https://doi.org/10.1109/ICNSC58704.2023.10318977)
<!-- END generated:publications -->
