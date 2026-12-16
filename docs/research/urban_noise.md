# Monitoring of urban noise

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 2 publications (1 with abstract). Edit freely; running summarize again replaces this text. -->

Noise is one of the most visible forms of urban pollution, and traffic and crowds are its main sources in dense city centers. Fixed monitoring stations are costly, and they describe only a few points in a city, so noise often goes unmeasured where people actually walk, work and shop. This gap matters for cities in developing countries, including San Salvador, where budgets are limited and authorities need affordable evidence to manage noise. We therefore ask how a low-cost, portable system can show street-level sound as it varies across space and time.

We approach the problem with a mobile Internet of Things design. A portable node carries a sound level sensor that reports in dB SPL, together with positioning, so every reading is georeferenced. The node sends its data over GSM to an online platform that stores and processes them, and we turn the records into GIS-based heat maps. Data are collected by walking planned pedestrian routes. In later work we added air quality sensing for carbon dioxide and total volatile organic compounds, and we use inverse distance weighting (IDW) interpolation to build continuous spatial profiles.

We built a portable M-IoT node that measures noise and sends georeferenced records in real time to a cloud platform, where they appear on live maps. We tested it in the old downtown of San Salvador, the capital of El Salvador, over five days of pedestrian data collection. A later version of the system combines noise with air pollution measurements, including carbon dioxide, total volatile organic compounds and an air quality index. We again used San Salvador as the case study for this extended version.

The downtown campaign showed clear patterns in the noise. Levels stayed within acceptable limits, below 60 dB, for part of the day. In the afternoon, however, they reached 70 to 90 dB across most of the studied area, with peaks of up to 110 dB at Libertad park and at the main intersections. High noise matched heavy vehicular traffic and pedestrian activity. The system is cost-effective and scalable, and it gives local authorities live, map-based evidence for noise management. It also extends naturally to combined noise and air quality profiling.
<!-- END generated:summary -->

![Busy road traffic](../images_index/noise.jpg){ loading=lazy }
Photo: aled7 / Pixabay

## Publications

<!-- BEGIN generated:publications -->
**O.O. Flores-Cortez**, **C. Pocasangre**, and **F. Arévalo** (2026). [A Low-Cost Portable MIoT System for Noise and Air Pollution Spatial Profiling: A Case Study in San Salvador](https://www.researchgate.net/publication/405253454_A_Low-Cost_Portable_MIoT_System_for_Noise_and_Air_Pollution_Spatial_Profiling_A_Case_Study_in_San_Salvador). In: Huang, G., Huang, G., Li, Y., Zeng, Y. (eds) Environmental Science and Technology: Sustainable Development IV. ICEST 2025. Environmental Science and Engineering. Springer, Cham. [doi: 10.1007/978-3-032-19811-2_20](https://doi.org/10.1007/978-3-032-19811-2_20)

**O. O. Flores-Cortez**, **F. Arévalo**, and **C. P. Jimenez** (2025). [Portable IoT-Based System for GIS Mapping of Urban Noise: a Case Study in Downtown San Salvador](https://www.researchgate.net/publication/392634811_Portable_IoT-Based_System_for_GIS_Mapping_of_Urban_Noise_a_Case_Study_in_Downtown_San_Salvador). 2025 IEEE Conference on Technologies for Sustainability (SusTech), Los Angeles, CA, USA, 2025, pp. 1-7. [doi: 10.1109/SusTech63138.2025.11025801](https://doi.org/10.1109/SusTech63138.2025.11025801)
<!-- END generated:publications -->
