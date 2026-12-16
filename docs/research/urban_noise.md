# Monitoring of urban noise

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 2 publications (1 with abstract). Edit freely; running summarize again replaces this text. -->

Noise is one of the least measured forms of urban pollution, yet it shapes how people live, walk and work in a city. Fixed monitoring stations are costly, and they describe only the few places where they stand. That leaves most streets unmeasured, a particular problem for cities in developing countries. In San Salvador, the capital of El Salvador, dense vehicular traffic and pedestrian activity meet in the old downtown. Local authorities need street-level evidence to manage noise, and they need it at a cost a city can afford.

We treat noise as a spatial problem and measure it by moving through the city instead of fixing sensors in place. Our approach combines a Mobile Internet of Things (M-IoT) design with sound level sensors that report in dB SPL. Each reading carries a location, and the data travel over GSM to an online platform that stores and processes them. We then use GIS techniques to turn the georeferenced measurements into heat maps. More recently, we have extended the same portable approach to profile air pollution alongside noise.

We built a portable M-IoT node that collects georeferenced noise levels in real time and sends them to our online platform. The platform stores the data and generates heat maps for viewing. We tested the system in the old downtown of San Salvador over five days. Operators carried the node along pedestrian routes, which let us cover streets, plazas and intersections that fixed instruments would miss. Our later work applies the same low-cost portable platform to noise and air pollution together, again with a case study in San Salvador.

The maps showed clear patterns across the day. In the morning, noise stayed within acceptable limits, below 60 dB. In the afternoon, levels rose sharply to 70 to 90 dB across most of the study area, with peaks of up to 110 dB at specific places such as Libertad park and the main intersections. High noise coincided with heavy vehicular traffic and pedestrian activity. The system is cost-effective and scalable, and it gives local authorities live, map-based evidence for noise management decisions.
<!-- END generated:summary -->

![Busy road traffic](../images_index/noise.jpg){ loading=lazy }
Photo: aled7 / Pixabay

## Publications

<!-- BEGIN generated:publications -->
**O.O. Flores-Cortez**, **C. Pocasangre**, and **F. Arévalo** (2026). [A Low-Cost Portable MIoT System for Noise and Air Pollution Spatial Profiling: A Case Study in San Salvador](https://www.researchgate.net/publication/405253454_A_Low-Cost_Portable_MIoT_System_for_Noise_and_Air_Pollution_Spatial_Profiling_A_Case_Study_in_San_Salvador). In: Huang, G., Huang, G., Li, Y., Zeng, Y. (eds) Environmental Science and Technology: Sustainable Development IV. ICEST 2025. Environmental Science and Engineering. Springer, Cham. [doi: 10.1007/978-3-032-19811-2_20](https://doi.org/10.1007/978-3-032-19811-2_20)

**O. O. Flores-Cortez**, **F. Arévalo**, and **C. P. Jimenez** (2025). [Portable IoT-Based System for GIS Mapping of Urban Noise: a Case Study in Downtown San Salvador](https://www.researchgate.net/publication/392634811_Portable_IoT-Based_System_for_GIS_Mapping_of_Urban_Noise_a_Case_Study_in_Downtown_San_Salvador). 2025 IEEE Conference on Technologies for Sustainability (SusTech), Los Angeles, CA, USA, 2025, pp. 1-7. [doi: 10.1109/SusTech63138.2025.11025801](https://doi.org/10.1109/SusTech63138.2025.11025801)
<!-- END generated:publications -->
