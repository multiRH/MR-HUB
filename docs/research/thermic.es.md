# Monitoreo del calor térmico

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 2 publications (1 with abstract). Edit freely; running summarize again replaces this text. -->

La temperatura en la superficie terrestre controla el intercambio de energía y agua entre el suelo y la atmósfera, por lo que influye en la evaporación, la producción de cultivos y el clima local. En El Salvador, el monitoreo del clima es limitado: solo 27 estaciones meteorológicas cubren todo el país. Por ello, los pueblos rurales y las zonas agrícolas cuentan con pocos datos de temperatura, y las olas de calor y la escasez de agua pueden pasar inadvertidas. La misma brecha afecta a los recursos geotérmicos. Las fuentes termales y las zonas térmicas rara vez están cartografiadas, porque las mediciones en tierra son escasas y costosas de obtener.

Nos apoyamos en datos satelitales abiertos y de bajo costo, y en software libre. Utilizamos imágenes de infrarrojo térmico de Landsat 8 (8-14 μm) para estimar la temperatura de la superficie terrestre, y las procesamos en QGIS, de modo que otros grupos con pocos recursos puedan repetir el flujo de trabajo. Para el trabajo geotérmico, combinamos las bandas térmicas de Landsat 8 TIRS con un índice de vegetación (NDVI) para separar el efecto de la cobertura vegetal. A partir de estos insumos estimamos el flujo de calor radiante y el flujo de calor geotérmico. También tomamos mediciones de temperatura en campo para compararlas con las estimaciones satelitales.

Aplicamos por primera vez el método de temperatura de la superficie terrestre en los pueblos rurales de Berlín, Alegría y Santiago de María, zonas sin monitoreo en tierra. Luego extendimos el enfoque al mapeo del flujo de calor geotérmico en cuatro sitios de fuentes termales de El Salvador: San Vicente, Ahuachapán, San Miguel y La Unión. En estos sitios, combinamos imágenes de Landsat 8 TIRS con mediciones de temperatura en campo. Ambos estudios usan las mismas herramientas abiertas, por lo que todo el proceso puede reproducirse sin equipo especializado.

Los mapas de temperatura de la superficie terrestre mostraron que el método puede identificar posibles factores de estrés agrícola, como las olas de calor y la escasez de agua, en pueblos sin estaciones meteorológicas. Esto ofrece una forma escalable de monitorear el clima donde los recursos son limitados. El trabajo sobre el flujo de calor aplica el mismo enfoque satelital a zonas térmicas de cuatro regiones del país con fuentes termales. En conjunto, estos resultados muestran que las imágenes abiertas y el software libre pueden proporcionar información térmica para las decisiones sobre uso del suelo, la planificación agrícola y la exploración geotérmica temprana.
<!-- END generated:summary -->

![Vapor que se eleva del suelo geotérmico](../images_index/thermal.jpg){ loading=lazy }
Foto: GPoulsen / Pixabay

## Publicaciones

<!-- BEGIN generated:publications -->
**O.O. Flores-Cortez**, **F. Arévalo**, **C. Pocasangre**, J. Mejia, and M. Mármol (2025). [Geothermal Heat Flux Mapping Using Satellite Remote Sensing, Case Studies in the Hot Springs of El Salvador: San Vicente, Ahuachapán, San Miguel and La Union](https://link.springer.com/chapter/10.1007/978-3-031-85324-1_2). In: Nesmachnow, S., Hernández Callejo, L. (eds) Smart Cities. ICSC-CITIES 2024. Communications in Computer and Information Science, vol 2394. Springer, Cham. [doi: 10.1007/978-3-031-85324-1_2](https://doi.org/10.1007/978-3-031-85324-1_2)

**O.O. Flores-Cortez**, **C. Pocasangre**, **F. Arévalo**, and S. Hernández (2024). [Estimation of Land Surface Temperature Using Satellite Remote Sensing, a Case Study in the Cities from El Salvador: Berlin, Alegría, and Santiago de María](https://www.researchgate.net/publication/385633564_Estimation_of_Land_Surface_Temperature_Using_Satellite_Remote_Sensing_a_Case_Study_in_the_Cities_from_El_Salvador_Berlin_Alegria_and_Santiago_de_Maria). In: Carlos-Martinez, H., Tapia-McClung, R., Moctezuma-Ochoa, D.A., Alegre-Mondragón, A.J. (eds) Recent Developments in Geospatial Information Sciences. iGISc 2023. Lecture Notes in Geoinformation and Cartography. Springer, Cham. [doi: 10.1007/978-3-031-61440-8_6](https://doi.org/10.1007/978-3-031-61440-8_6)
<!-- END generated:publications -->

<!-- Translated by `main.py translate` from research/thermic.md (source e0e24816) on 2026-12-16 with anthropic/claude-sonnet-5.5. Corrections can be made here; translate rewrites this page only when the English page changes. -->
