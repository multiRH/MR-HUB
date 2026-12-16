# Monitoring of volcanic emissions

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 4 publications (4 with abstract). Edit freely; running summarize again replaces this text. -->

El Salvador has 23 volcanoes with significant past activity, and the gases they release through craters and slopes, mainly CO2, are an important signal for assessing eruption risk. The Ministry of Environment and Natural Resources (MARN) is responsible for this monitoring, but its LI-830 sensors are more than 15 years old. They lack wireless links, data storage and mobile functions. Volcanologists working on exposed slopes therefore need to see measurements as they are taken, and they need affordable tools that keep these instruments useful.

We upgrade the existing sensors rather than replace them. Following an IoT reference architecture, we pair the LI-830 with low-cost microcontrollers and wireless transceivers: first an ATmega328 with Bluetooth, then an ESP32 with a SIM800L module for GPRS. We store, process and visualize the data on a web platform built with Python and Google Cloud tools. We also developed an Android application and an online dashboard. Later we added a georeferenced multisensor design that measures CO2, SO2 and H2S.

We built a portable IoT node that connects the LI-830 to a phone through Bluetooth, and a mobile station that sends readings over GPRS to an online database and dashboard. The mobile station is based on the LI-830 available at the Physics School of the University of El Salvador. We tested the systems in the field at the Santa Ana volcano, where we surveyed the crater rim, and at Cerro Pacho in a pilot test. We also tested a multisensor system at Los Infiernillos, a thermal area on the San Vicente volcano.

Our field tests showed that decades-old sensors can deliver real-time, wireless CO2 data without new commercial instruments. In the multisensor tests at Santa Ana and San Vicente, comparison with MARN's commercial equipment showed only minor deviations. The system also captured rapid fluctuations and peak concentrations. Researchers now get immediate data transfer, centralized storage and clear graphics, which simplifies analysis. Together, these results give volcanologists a low-cost tool to profile and map gas emissions and to support volcanic risk management and environmental monitoring.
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
