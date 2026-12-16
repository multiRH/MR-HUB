# Monitoring of Mangroves

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 2 publications (2 with abstract). Edit freely; running summarize again replaces this text. -->

Mangroves are vital coastal ecosystems. They support biodiversity, protect shorelines and provide essential resources for local communities. In El Salvador, several mangrove areas are protected as Ramsar sites, including Jiquilisco Bay and Barra de Santiago, yet they face growing pressure from human activities and climate variability. Coastal regions like ours often lack the long-term data needed to see how cover is changing. Without that evidence, conservation, sustainable land management and informed decision-making are difficult.

We use open-access satellite imagery to follow mangrove cover over time, and we rely on freely available data so the approach can be repeated where resources are limited. We work with Sentinel-2 Level-2A surface reflectance imagery and compute the Normalized Difference Vegetation Index (NDVI). We apply literature-based NDVI thresholds to separate mangrove-dominated vegetation from other land cover. QGIS and Python handle the mapping and analysis. Together they let us build multi-temporal series of cover maps and track changes in vegetation health and spatial distribution.

We applied this workflow to protected coastal wetlands in El Salvador. In the west, we mapped the Barra de Santiago Ramsar site and the nearby protected areas of Metalio and Garita Palmera, covering 2015 to 2023. In the east, we analyzed the Jiquilisco Bay Ramsar site between 2017 and 2024. For each area and period we produced a time series of cover maps from the satellite data, using the same combination of NDVI, GIS and scripting.

In western El Salvador, the maps showed a persistent decline in mangrove extent across all three areas between 2015 and 2023. Garita Palmera lost the most, with a reduction of about 75% compared to 2015. In Jiquilisco Bay, we observed fluctuations in cover between 2017 and 2024 that point to the combined influence of climate variability and human activity. These results show that free Sentinel-2 data can provide a baseline for long-term mangrove monitoring, and they support the case for continuous observation to guide conservation.
<!-- END generated:summary -->

![Mangrove roots in coastal water](../images_index/mangrove.jpg){ loading=lazy }
Photo: organizatuempresa / Pixabay

## Publications

<!-- BEGIN generated:publications -->
**O.O. Flores-Cortez**, **C. Pocasangre**, **F. Arévalo**, R. G. Galán, S. Hernández, and M. Z. Landaverde (2026). [Temporal Analysis of Mangrove Cover Dynamics Using Remote Sensing and GIS in the Ramsar Site of Jiquilisco Bay, El Salvador](https://www.researchgate.net/publication/405253467_Temporal_Analysis_of_Mangrove_Cover_Dynamics_Using_Remote_Sensing_and_GIS_in_the_Ramsar_Site_of_Jiquilisco_Bay_El_Salvador). In: Huang, G., Huang, G., Li, Y., Zeng, Y. (eds) Environmental Science and Technology: Sustainable Development IV. ICEST 2025. Environmental Science and Engineering. Springer, Cham. [doi: 10.1007/978-3-032-19811-2_10](https://doi.org/10.1007/978-3-032-19811-2_10)

**O. O. Flores-Cortez**, **C. O. Pocasangre**, **F. Arévalo**, R. Bonilla, R. Salgado, and J. Zuñiga (2026). [Remote Sensing Temporal Study of Mangrove Cover Changes in the Barra de Santiago Reserve, El Salvador](https://doi.org/10.1109/igarss60577.2026.11730368). IEEE International Geoscience and Remote Sensing Symposium (IGARSS), pp. 3866–3870. [doi: 10.1109/igarss60577.2026.11730368](https://doi.org/10.1109/igarss60577.2026.11730368)
<!-- END generated:publications -->
