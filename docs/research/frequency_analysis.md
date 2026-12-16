# Frequency Analysis on the Electrical Grid

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 4 publications (4 with abstract). Edit freely; running summarize again replaces this text. -->

A power grid is stable only when its frequency stays close to its nominal value, and El Salvador's grid operates at 60 Hz. It is part of a regional electric system interconnected with Mexico, so a loss of generation or load elsewhere can disturb frequency here. Despite this, systematic monitoring and analysis of frequency and disturbance events has been limited in the country. We argue that such a program is needed so that problems can be anticipated rather than only corrected, and so that the quality and reliability of the regional electricity supply can improve.

We combine descriptive statistics, event analysis and machine learning. We compare frequency data from the SCADA system of the Unidad de Transacciones, the Salvadoran market operator, with measurements from a Frequency Disturbance Recorder that the University of El Salvador contributes to the international FNET/GridEye project. We study the distribution of deviations and when disturbances occur, and we use public reports of generation and load losses from the Regional Operator to trace their origin. We also correlate disturbance counts with temperature. Finally, we train a Long Short-Term Memory network to forecast frequency, using resampling and normalization.

We installed a Frequency Disturbance Recorder in El Salvador as part of FNET/GridEye and validated it against the operator's SCADA measurements. Our analysis covers high-resolution frequency records from September 2022 to June 2023, extended to the period 2022 to 2023 for the event analysis. We examined disturbances alongside regional generation and load losses, including those linked to the interconnection with Mexico. For the temperature study, we compared February, March and April of 2022, 2023 and 2024 against weather data from Tapachula, Mexico. We implemented the LSTM forecasting model on the recorder data.

The recorder agreed with SCADA, so it is a reliable monitoring tool. Frequency averages nearly 60 Hz, typically between 59.93 and 60.07 Hz, with a standard deviation of about 0.025 Hz. Disturbances cluster on Sundays and in the early afternoon. The temperature link was weak: only one of nine cases showed a correlation, and it was moderate to strong. The LSTM reached an MSE of 0.01 and an R2 of 0.8375 at 6-second resolution, but it struggled with hourly data. These findings support continuous monitoring and short-term frequency forecasting.
<!-- END generated:summary -->

![High-voltage power lines](../images_index/FREQ.jpg){ loading=lazy }
Photo: Vladimir Fill / Pixabay

## Publications

<!-- BEGIN generated:publications -->
**C. O. P. Jiménez**, **O. O. Flores-Cortez**, **F. Arévalo**, J. Lúe, C. Arce, M. Arrieta, J. Ramos, W. Meléndez, and J. Ramos (2025). [Application of Long Short-Term Memory Networks to Predict Electrical Frequency in El Salvador](https://www.researchgate.net/publication/401005529_Application_of_Long_Short-Term_Memory_Networks_to_Predict_Electrical_Frequency_in_El_Salvador). 2025 IEEE International Conference on Machine Learning and Applied Network Technologies (ICMLANT), San Salvador, El Salvador, 2025, pp. 1-6. [doi: 10.1109/ICMLANT68509.2025.11394737](https://doi.org/10.1109/ICMLANT68509.2025.11394737)

M. d. J. P. Hernández, B. Larin, **C. O. P. Jiménez**, **O. O. Flores-Cortez**, **F. Arévalo**, M. Arrieta, M. Ramos, W. Meléndez, and J. Ramos (2025). [Correlation analysis of temperature and frequency disturbance events focusing on peak hours and weather season between El Salvador and Mexico: A case study from 2022 to 2024](https://www.researchgate.net/publication/397634124_Correlation_analysis_of_temperature_and_frequency_disturbance_events_focusing_on_peak_hours_and_weather_season_between_El_Salvador_and_Mexico_A_case_study_from_2022_to_2024). 2025 IEEE Central America and Panama Student Conference (CONESCAPAN), Tegucigalpa, Honduras, 2025, pp. 1-6. [doi: 10.1109/CONESCAPAN67936.2025.11229582](https://doi.org/10.1109/CONESCAPAN67936.2025.11229582)

J. G. Lúe González, C. A. Arce Aráuz, **C. O. Pocasangre**, **O. O. Flores-Cortez**, **F. Arévalo**, M. R. Arrieta Paternina, J. M. Ramos Guerrero, W. D. Meléndez Valle, and J. R. Ramos López (2024). [Analysis of Frequency in El Salvador’s Power Grid: Understanding the period of 2022 to 2023](https://www.researchgate.net/publication/390221656_Analysis_of_Frequency_in_El_Salvador's_Power_Grid_Understanding_the_period_of_2022_to_2023). 2024 IEEE 42nd Central America and Panama Convention (CONCAPAN XLII), San Jose, Costa Rica, 2024, pp. 1-6. [doi: 10.1109/CONCAPAN63470.2024.10933888](https://doi.org/10.1109/CONCAPAN63470.2024.10933888)

J. G. González, C. A. Arauz, **C. Pocasangre**, **O. O. Flores-Cortez**, **F. Arévalo**, M. R. Paternina, J. M. Guerrero, W. D. Valle, and J. R. Ramos (2024). [Descriptive Analysis of Frequency on the Electrical Grid in El Salvador. A Preliminary Approach from September 2022 to June 2023](https://doi.org/10.1109/CONESCAPAN62181.2024.10891093). 2024 IEEE Central America and Panama Student Conference (CONESCAPAN), Panama, Panama, 2024, pp. 1-6. [doi: 10.1109/CONESCAPAN62181.2024.10891093](https://doi.org/10.1109/CONESCAPAN62181.2024.10891093)
<!-- END generated:publications -->
