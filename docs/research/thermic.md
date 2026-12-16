# Monitoring of thermic heat

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 2 publications (1 with abstract). Edit freely; running summarize again replaces this text. -->

Temperature at the land surface controls energy and water exchange between ground and atmosphere, and so it shapes evaporation, crop production and local climate. In El Salvador, climate monitoring is limited: only 27 weather stations cover the whole country. Rural towns and farming areas therefore have little temperature data, and heatwaves and water scarcity can go unnoticed. The same gap affects geothermal resources. Hot springs and thermal areas are rarely mapped, because ground-based measurements are scarce and costly to collect.

We rely on open, low-cost satellite data and free software. We use thermal infrared imagery from Landsat 8 (8-14 μm) to estimate land surface temperature, and we process it in QGIS, so that other groups with few resources can repeat the workflow. For geothermal work, we combine the thermal bands of Landsat 8 TIRS with a vegetation index (NDVI) to separate the effect of plant cover. From these inputs we estimate radiant heat flux and geothermal heat flux. We also take temperature measurements in the field to compare with the satellite estimates.

We first applied the land surface temperature method in the rural towns of Berlin, Alegría and Santiago de María, areas without ground-based monitoring. We then extended the approach to geothermal heat flux mapping at four hot spring sites in El Salvador: San Vicente, Ahuachapán, San Miguel and La Unión. At these sites, we paired Landsat 8 TIRS imagery with field temperature measurements. Both studies use the same open tools, so the whole process can be reproduced without specialized equipment.

The land surface temperature maps showed that the method can identify potential agricultural stressors, such as heatwaves and water scarcity, in towns with no weather stations. This gives a scalable way to monitor climate where resources are limited. The heat flux work applies the same satellite approach to thermal areas across four hot spring regions of the country. Together, these results show that open imagery and free software can supply thermal information for land-use decisions, agricultural planning and early geothermal exploration.
<!-- END generated:summary -->

![Steam rising from geothermal ground](../images_index/thermal.jpg){ loading=lazy }
Photo: GPoulsen / Pixabay

## Publications

<!-- BEGIN generated:publications -->
**O.O. Flores-Cortez**, **F. Arévalo**, **C. Pocasangre**, J. Mejia, and M. Mármol (2025). [Geothermal Heat Flux Mapping Using Satellite Remote Sensing, Case Studies in the Hot Springs of El Salvador: San Vicente, Ahuachapán, San Miguel and La Union](https://link.springer.com/chapter/10.1007/978-3-031-85324-1_2). In: Nesmachnow, S., Hernández Callejo, L. (eds) Smart Cities. ICSC-CITIES 2024. Communications in Computer and Information Science, vol 2394. Springer, Cham. [doi: 10.1007/978-3-031-85324-1_2](https://doi.org/10.1007/978-3-031-85324-1_2)

**O.O. Flores-Cortez**, **C. Pocasangre**, **F. Arévalo**, and S. Hernández (2024). [Estimation of Land Surface Temperature Using Satellite Remote Sensing, a Case Study in the Cities from El Salvador: Berlin, Alegría, and Santiago de María](https://www.researchgate.net/publication/385633564_Estimation_of_Land_Surface_Temperature_Using_Satellite_Remote_Sensing_a_Case_Study_in_the_Cities_from_El_Salvador_Berlin_Alegria_and_Santiago_de_Maria). In: Carlos-Martinez, H., Tapia-McClung, R., Moctezuma-Ochoa, D.A., Alegre-Mondragón, A.J. (eds) Recent Developments in Geospatial Information Sciences. iGISc 2023. Lecture Notes in Geoinformation and Cartography. Springer, Cham. [doi: 10.1007/978-3-031-61440-8_6](https://doi.org/10.1007/978-3-031-61440-8_6)
<!-- END generated:publications -->
