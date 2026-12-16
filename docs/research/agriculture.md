# IoT for Agriculture

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 5 publications (5 with abstract). Edit freely; running summarize again replaces this text. -->

Farmers and producers in El Salvador often manage soil, animals, water and post-harvest processes without continuous, objective data. Commercial monitoring equipment is costly, and many rural sites have limited connectivity and infrastructure. Yet conditions such as soil nutrient levels, gas concentrations in poultry houses, water quality in fish farms and temperature during cocoa fermentation directly affect animal welfare, product quality and productivity. Without local baseline data, small and medium-scale operations struggle to make timely, informed decisions. We therefore set out to make reliable environmental monitoring affordable and practical for them.

We design low-cost sensing nodes around ESP32 and Atmega328 microcontrollers, combined with digital and analog sensors for soil NPK, pH, dissolved oxygen, gases, temperature, humidity, light, solar radiation and wind. We choose the communication link to fit each site: Wi-Fi, LoRa, or GSM with GPS. Data travel through MQTT and JSON to cloud platforms such as ThingsBoard for storage, visualization and alerts. We follow a layered IoT design methodology built on open-source tools and affordable components. We validate readings against reference data and observed process behavior.

We built and tested systems in real production settings in El Salvador. These include a water-parameter monitor at a fish farm, a solar-powered LoRa weather station at a rural tilapia research site, and a gas and climate monitor in a broiler farm. We also built a sensor node for a seven-day cocoa fermentation in a small drum, with readings every five minutes, and a portable GSM/GPS soil nutrient station tested in a lemon plantation. Each deployment ran in the field under limited infrastructure.

The systems ran stably in the field. The weather station delivered more than 98% of packets and correlated strongly with NASA POWER and WeatherAPI data. The poultry system reached 99.5% transmission reliability over five weeks, produced the first local baseline of gas concentrations, and showed ammonia often above recommended thresholds and strongly correlated with bird mortality. The cocoa node captured a temperature peak near 43 °C and a pH drop from 5.3 to below 4.0. The soil station completed each measurement-and-transmission cycle in 30–45 s and produced indicative nutrient heat maps. Together, these results show that affordable, replicable monitoring can support process control, traceability and decision-making on small farms.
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
