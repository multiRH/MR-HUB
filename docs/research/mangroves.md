# Monitoring of Mangroves

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 2 publications (2 with abstract). Edit freely; running summarize again replaces this text. -->

Mangroves protect shorelines, support biodiversity and provide essential resources for coastal communities, yet they are exposed to human activities and climate variability. In El Salvador, several mangrove areas are protected as Ramsar sites, but long-term data on how their cover changes is limited. Without that evidence, it is hard to tell whether protection is working, to judge which pressures matter most, or to plan sustainable land management. We therefore set out to build a reliable and affordable way to follow mangrove cover over time.

We rely on open-access satellite imagery, in particular Sentinel-2 Level-2A surface reflectance, because it costs nothing and can be repeated year after year. From these images we compute NDVI, the vegetation index that reflects vegetation health and density. We then apply NDVI thresholds taken from the literature to separate mangrove-dominated vegetation from other land cover. We process the data with GIS tools, namely QGIS and Python, and compare the resulting cover maps across years to describe changes in spatial distribution.

We applied this workflow to protected coastal wetlands in El Salvador. In the Jiquilisco Bay Ramsar site we analyzed mangrove dynamics between 2017 and 2024. In western El Salvador we assessed the Barra de Santiago Ramsar site and the nearby protected areas of Metalio and Garita Palmera between 2015 and 2023. For each area we produced a time series of mangrove cover maps, which can be compared from one year to the next.

In Jiquilisco Bay we observed fluctuations in mangrove cover that point to the combined influence of climate variability and human activities. In the western sites we found a persistent decline in mangrove extent in all three areas, with Garita Palmera losing approximately 75% of its cover relative to 2015. These results show that freely available Sentinel-2 data can serve as a baseline for long-term monitoring where field data are scarce. They also give conservation and land-management decisions an evidence base that can be updated continuously.
<!-- END generated:summary -->

![Mangrove roots in coastal water](../images_index/mangrove.jpg){ loading=lazy }
Photo: organizatuempresa / Pixabay

## Publications

<!-- BEGIN generated:publications -->
**O.O. Flores-Cortez**, **C. Pocasangre**, **F. Arévalo**, R. G. Galán, S. Hernández, and M. Z. Landaverde (2026). [Temporal Analysis of Mangrove Cover Dynamics Using Remote Sensing and GIS in the Ramsar Site of Jiquilisco Bay, El Salvador](https://www.researchgate.net/publication/405253467_Temporal_Analysis_of_Mangrove_Cover_Dynamics_Using_Remote_Sensing_and_GIS_in_the_Ramsar_Site_of_Jiquilisco_Bay_El_Salvador). In: Huang, G., Huang, G., Li, Y., Zeng, Y. (eds) Environmental Science and Technology: Sustainable Development IV. ICEST 2025. Environmental Science and Engineering. Springer, Cham. [doi: 10.1007/978-3-032-19811-2_10](https://doi.org/10.1007/978-3-032-19811-2_10)

**O. O. Flores-Cortez**, **C. O. Pocasangre**, **F. Arévalo**, R. Bonilla, R. Salgado, and J. Zuñiga (2026). [Remote Sensing Temporal Study of Mangrove Cover Changes in the Barra de Santiago Reserve, El Salvador](https://doi.org/10.1109/igarss60577.2026.11730368). IEEE International Geoscience and Remote Sensing Symposium (IGARSS), pp. 3866–3870. [doi: 10.1109/igarss60577.2026.11730368](https://doi.org/10.1109/igarss60577.2026.11730368)
<!-- END generated:publications -->
