# Monitoring of water quality

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 1 publications (1 with abstract). Edit freely; running summarize again replaces this text. -->

Water quality is a critical environmental and human health issue, and detecting unusual changes in water parameters requires continuous monitoring. In many countries, including El Salvador, monitoring capabilities are limited or non-existent, so verification of water quality is difficult. This gap matters for fish farming, where pH, dissolved oxygen and temperature shape the conditions in which fish live. Without frequent measurements, producers have little warning of harmful changes. This motivates us to look for monitoring tools that are affordable and available in real time.

We approach this problem with low-cost telemetry based on Internet of Things technologies. Our design combines sensing, wireless communication and web-based access into a single architecture. It measures pH, dissolved oxygen and temperature, the parameters most relevant to aquaculture, and sends the readings over a Wi-Fi network to the Internet. We chose components that keep the cost low, because the aim is a system that farms and institutions with limited budgets can adopt.

We built a real-time telemetry system around an Atmega328 microcontroller connected to pH, dissolved oxygen and temperature sensors. A Wi-Fi transceiver sends the measurements to a web application, where users can follow the water parameters remotely through the Internet. To evaluate the system under real conditions, we deployed it as an early use case in a fish farm in El Salvador. This deployment let us test the complete chain, from the sensors in the water to the remote display of the data.

Preliminary field tests at the fish farm gave promising results. They indicate that our approach can be an efficient and cost-effective tool for monitoring water parameters in aquaculture. These tests were an early stage of evaluation, and we describe them as such. The system gives farmers and researchers remote, continuous access to water conditions, which supports the detection of unusual changes. It also offers a practical basis for water quality monitoring in settings where such capabilities have been lacking.
<!-- END generated:summary -->

![Lake shore with reeds](../images_index/water.jpg){ loading=lazy }
Photo: Jan-Mallander / Pixabay

## Publications

<!-- BEGIN generated:publications -->
**O. O. Flores-Cortez**, J. M. Castro Elizondo, A. C. Flores Portillo, **F. Arévalo** and **C. O. Pocasangre** (2024). [An IoT-Based System for Water Parameters Monitoring. Case Study: Fish Farming in El Salvador](https://www.researchgate.net/publication/382128143_An_IoT-Based_System_for_Water_Parameters_Monitoring_Case_Study_Fish_Farming_in_El_Salvador). 2024 IEEE International Workshop on Metrology for Industry 4.0 & IoT (MetroInd4.0 & IoT), Firenze, Italy, 2024, pp. 123-128. [doi: 10.1109/MetroInd4.0IoT61288.2024.10584126](https://doi.org/10.1109/MetroInd4.0IoT61288.2024.10584126)
<!-- END generated:publications -->
