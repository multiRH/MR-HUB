# Monitoring of water quality

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 1 publications (1 with abstract). Edit freely; running summarize again replaces this text. -->

Water quality is a critical environmental and human health issue, and detecting unusual changes in water parameters requires continuous monitoring. In many countries, including El Salvador, monitoring capabilities are limited or non-existent, so verification is difficult. This matters for fish farming and aquaculture, where pH, dissolved oxygen and temperature shape the conditions in which fish live. Without timely measurements, producers have little chance to notice a problem before it grows. We therefore focus on monitoring that is affordable, continuous and usable in settings with few resources.

We rely on Internet of Things technologies to build a low-cost, real-time telemetry system for water parameters. Our approach combines inexpensive sensing hardware with wireless communication and a web application. Sensors measure pH, dissolved oxygen and temperature, and a microcontroller reads and sends the data. Wi-Fi carries the readings to the web application, so users can follow the water conditions remotely over the Internet. We designed the architecture to stay cost-effective while still providing continuous, real-time measurements.

We implemented the system around an ATmega328 microcontroller connected to pH, dissolved oxygen and temperature sensors. A Wi-Fi network transceiver sends the measurements to a web application that supports remote monitoring over the Internet. To evaluate the design under real conditions, we deployed it as an early use case in a fish farm in El Salvador. This deployment gave us a practical setting in which to test the full chain, from sensing in the water to viewing data on the web.

Our preliminary field tests in the fish farm gave promising results. They showed that the proposed approach can work as an efficient and cost-effective tool for monitoring water parameters in real time. These results are early, and we present them as a first validation rather than a final one. They suggest that producers and researchers in El Salvador could gain continuous visibility of water conditions without costly equipment. This also gives us a base for extending monitoring to other water bodies and uses.
<!-- END generated:summary -->

![Lake shore with reeds](../images_index/water.jpg){ loading=lazy }
Photo: Jan-Mallander / Pixabay

## Publications

<!-- BEGIN generated:publications -->
**O. O. Flores-Cortez**, J. M. Castro Elizondo, A. C. Flores Portillo, **F. Arévalo** and **C. O. Pocasangre** (2024). [An IoT-Based System for Water Parameters Monitoring. Case Study: Fish Farming in El Salvador](https://www.researchgate.net/publication/382128143_An_IoT-Based_System_for_Water_Parameters_Monitoring_Case_Study_Fish_Farming_in_El_Salvador). 2024 IEEE International Workshop on Metrology for Industry 4.0 & IoT (MetroInd4.0 & IoT), Firenze, Italy, 2024, pp. 123-128. [doi: 10.1109/MetroInd4.0IoT61288.2024.10584126](https://doi.org/10.1109/MetroInd4.0IoT61288.2024.10584126)
<!-- END generated:publications -->
