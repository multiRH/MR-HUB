# Monitoreo de la calidad del agua

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 1 publications (1 with abstract). Edit freely; running summarize again replaces this text. -->

La calidad del agua es un asunto crítico para el medio ambiente y la salud humana, y detectar cambios inusuales en los parámetros del agua requiere un monitoreo continuo. En muchos países, incluido El Salvador, las capacidades de monitoreo son limitadas o inexistentes, por lo que la verificación resulta difícil. Esto es importante para la piscicultura y la acuicultura, donde el pH, el oxígeno disuelto y la temperatura determinan las condiciones en que viven los peces. Sin mediciones oportunas, los productores tienen pocas posibilidades de notar un problema antes de que se agrave. Por ello, nos centramos en un monitoreo que sea asequible, continuo y utilizable en entornos con pocos recursos.

Nos apoyamos en tecnologías de Internet de las Cosas para construir un sistema de telemetría en tiempo real y de bajo costo para los parámetros del agua. Nuestro enfoque combina hardware de sensado económico con comunicación inalámbrica y una aplicación web. Los sensores miden el pH, el oxígeno disuelto y la temperatura, y un microcontrolador lee y envía los datos. El Wi-Fi transporta las lecturas hasta la aplicación web, de modo que los usuarios pueden seguir las condiciones del agua de forma remota a través de Internet. Diseñamos la arquitectura para que siga siendo rentable y, al mismo tiempo, ofrezca mediciones continuas y en tiempo real.

Implementamos el sistema en torno a un microcontrolador ATmega328 conectado a sensores de pH, oxígeno disuelto y temperatura. Un transceptor de red Wi-Fi envía las mediciones a una aplicación web que permite el monitoreo remoto a través de Internet. Para evaluar el diseño en condiciones reales, lo desplegamos como un caso de uso temprano en una granja piscícola de El Salvador. Este despliegue nos brindó un entorno práctico para probar toda la cadena, desde el sensado en el agua hasta la visualización de los datos en la web.

Nuestras pruebas preliminares de campo en la granja piscícola dieron resultados prometedores. Mostraron que el enfoque propuesto puede funcionar como una herramienta eficiente y rentable para monitorear en tiempo real los parámetros del agua. Estos resultados son iniciales, y los presentamos como una primera validación y no como una validación final. Sugieren que los productores e investigadores de El Salvador podrían obtener visibilidad continua de las condiciones del agua sin equipos costosos. Esto también nos da una base para extender el monitoreo a otros cuerpos de agua y usos.
<!-- END generated:summary -->

![Orilla de un lago con juncos](../images_index/water.jpg){ loading=lazy }
Foto: Jan-Mallander / Pixabay

## Publicaciones

<!-- BEGIN generated:publications -->
**O. O. Flores-Cortez**, J. M. Castro Elizondo, A. C. Flores Portillo, **F. Arévalo** and **C. O. Pocasangre** (2024). [An IoT-Based System for Water Parameters Monitoring. Case Study: Fish Farming in El Salvador](https://www.researchgate.net/publication/382128143_An_IoT-Based_System_for_Water_Parameters_Monitoring_Case_Study_Fish_Farming_in_El_Salvador). 2024 IEEE International Workshop on Metrology for Industry 4.0 & IoT (MetroInd4.0 & IoT), Firenze, Italy, 2024, pp. 123-128. [doi: 10.1109/MetroInd4.0IoT61288.2024.10584126](https://doi.org/10.1109/MetroInd4.0IoT61288.2024.10584126)
<!-- END generated:publications -->

<!-- Translated by `main.py translate` from research/water_quality.md (source b859d15d) on 2026-12-16 with anthropic/claude-sonnet-5.5. Corrections can be made here; translate rewrites this page only when the English page changes. -->
