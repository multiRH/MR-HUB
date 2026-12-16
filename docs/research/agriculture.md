# IoT for Agriculture

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 5 publications (5 with abstract). Edit freely; running summarize again replaces this text. -->

Farms and agro-industrial operations in El Salvador often have to manage soil, animals, water and processing without continuous data. Soil nutrient testing is usually slow and centralized. Fermentation, poultry houses and fish ponds are mostly judged by experience, even though small changes in conditions can affect quality, animal welfare and yield. Commercial monitoring equipment is costly and often assumes reliable power and connectivity, which many rural producers do not have. We therefore ask how affordable, robust sensing can give small and medium-scale producers measurements they can act on.

We follow a common approach across agricultural settings. We build sensor nodes around low-cost microcontrollers, mainly the ESP32 and in earlier work the ATmega328, and pair them with digital or factory-calibrated sensors. We choose the communication link to suit each site: Wi-Fi, LoRa, or cellular GSM with GPS. Data are sent through MQTT in JSON format to cloud platforms such as ThingsBoard for storage, visualization and alerts. We use open-source tools and a layered design method suited to low-resource settings, and we check our measurements against reference data.

We deployed these systems in real production settings in El Salvador. A portable station with an NPK sensor and GSM/GPS module was tested in a lemon plantation. A LoRa node monitored a seven-day fermentation of Forastero cocoa, recording temperature, humidity and pH every five minutes. A solar-powered LoRa weather station ran for seven days at a rural tilapia research site. A Wi-Fi gas and climate monitor ran for five weeks in a broiler farm. An earlier telemetry system tracked pH, dissolved oxygen and temperature in a fish farm.

The systems operated reliably in the field. Packet delivery exceeded 98% for the LoRa weather station and reached 99.5% in the poultry houses. The weather data correlated strongly with NASA POWER and WeatherAPI references. The cocoa fermentation reached about 43 °C, and its pH fell from 5.3 to below 4.0, as expected. In the poultry houses, ammonia often exceeded recommended thresholds and correlated strongly with bird mortality. The soil station produced geotagged nutrient heat maps, with 30–45 s per measurement. Together, these results show that low-cost IoT can support process control, traceability and decision-making on small farms. Laboratory-grade calibration of the soil station is still ongoing.
<!-- END generated:summary -->

![Cocoa pods on a tree](../images_index/cacao.jpg){ loading=lazy }
Photo: Maliflac / Pixabay

## Publications

<!-- BEGIN generated:publications -->
**O. O. Flores-Cortez**, B. Cordero, **F. Arévalo**, **C. Pocasangre**, and W. Melendez (2026). [A Portable IoT-Enabled System for Georeferenced Soil Nutrient Screening in Agricultural Fields](https://www.researchgate.net/publication/413693054_A_Portable_IoT-Enabled_System_for_Georeferenced_Soil_Nutrient_Screening_in_Agricultural_Fields). Engineering Proceedings, 150(1), 117. [doi: 10.3390/engproc2026150117](https://doi.org/10.3390/engproc2026150117)

**O. O. Flores-Cortez**, **C. O. P. Jiménez**, **F. Arévalo**, W. M. Valle and J. A. Díaz (2026). [An IoT Architecture for Monitoring Cocoa Fermentation Parameters: A Small-Scale Case Study](https://www.researchgate.net/publication/412206851_An_IoT_Architecture_for_Monitoring_Cocoa_Fermentation_Parameters_A_Small-Scale_Case_Study). 2026 6th International Conference on Electrical, Computer and Energy Technologies (ICECET), Rome, Italy, 2026, pp. 1-6. [doi: 10.1109/ICECET65726.2026.11633054](https://doi.org/10.1109/ICECET65726.2026.11633054)

W. D. M. Valle, **C. O. P. Jiménez**, **O. O. Flores-Cortez**, **F. Arévalo**, J. Angulo, G. Barahona, O. Flores, and C. Silva (2025). [A Low-Cost LoRa-Enabled IoT Weather Station: A Case Study in an Aquaculture Field in El Salvador](https://www.researchgate.net/publication/404894597_A_Low-Cost_LoRa-Enabled_IoT_Weather_Station_A_Case_Study_in_an_Aquaculture_Field_in_El_Salvador). 2025 IEEE 43rd Central America and Panama Convention (CONCAPAN XLIII), San Salvador, El Salvador, 2025, pp. 1-6. [doi: 10.1109/CONCAPAN66820.2025.11512349](https://doi.org/10.1109/CONCAPAN66820.2025.11512349)

**O. O. Flores-Cortez**, A. Oviedo-Argueta, J. M. C. Rodríguez, M. R. Alvarado-Palacios, **C. O. P. Jiménez**, and **F. Arévalo** (2025). [A Low-Cost IoT-Cloud-Based System for Environmental Monitoring in Poultry Farms: A Case Study in Rural El Salvador](https://www.researchgate.net/publication/404014774_A_Low-Cost_IoT-Cloud-Based_System_for_Environmental_Monitoring_in_Poultry_Farms_A_Case_Study_in_Rural_El_Salvador). 2025 IEEE CHILEAN Conference on Electrical, Electronics Engineering, Information and Communication Technologies (CHILECON), Valparaíso, Chile, 2025, pp. 1-6. [doi: 10.1109/CHILECON66915.2025.11476124](https://doi.org/10.1109/CHILECON66915.2025.11476124)

**O. O. Flores-Cortez**, J. M. Castro Elizondo, A. C. Flores Portillo, **F. Arévalo** and **C. O. Pocasangre** (2024). [An IoT-Based System for Water Parameters Monitoring. Case Study: Fish Farming in El Salvador](https://www.researchgate.net/publication/382128143_An_IoT-Based_System_for_Water_Parameters_Monitoring_Case_Study_Fish_Farming_in_El_Salvador). 2024 IEEE International Workshop on Metrology for Industry 4.0 & IoT (MetroInd4.0 & IoT), Firenze, Italy, 2024, pp. 123-128. [doi: 10.1109/MetroInd4.0IoT61288.2024.10584126](https://doi.org/10.1109/MetroInd4.0IoT61288.2024.10584126)
<!-- END generated:publications -->
