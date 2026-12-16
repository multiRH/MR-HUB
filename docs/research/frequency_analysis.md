# Frequency Analysis on the Electrical Grid

<!-- BEGIN generated:summary -->
<!-- Written by `main.py summarize` on 2026-12-16 with anthropic/claude-sonnet-5.5 from 4 publications (4 with abstract). Edit freely; running summarize again replaces this text. -->

Grid frequency is one of the most direct indicators of whether an electrical system is stable. In El Salvador, which is interconnected with the Regional Electric System and, through it, with Mexico, disturbances such as losses of generation or load can spread across borders and affect the quality of the power supply. Yet the country has had little systematic monitoring or analysis of its frequency behavior. Without that evidence, operators and researchers cannot see when and why disturbances occur, or anticipate them. This gap motivates our work on frequency analysis.

We combine descriptive statistics, event analysis and machine learning. We compare measurements from a Frequency Disturbance Recorder (FDR) with SCADA records from the Unidad de Transacciones (UT) to check that the FDR is reliable. We then study the distribution of frequency and the days and hours at which disturbances cluster. We also use correlation analysis to relate disturbance counts to temperature in Mexico, and public reports of generation and load losses from the Regional Operator to trace the origin of specific events. Finally, we train a Long Short-Term Memory (LSTM) network on resampled, normalized time series to predict frequency.

The University of El Salvador contributes to the international FNET/GridEye project by operating an FDR in the country, and its data complement the SCADA data from the UT. Our main dataset covers September 2022 to June 2023. For the temperature study we examined the hottest months, February to April, of 2022 to 2024, giving nine cases, using temperature data available for the Tapachula region of Mexico. We built the LSTM predictor on the high-resolution FDR time series and tested it at several resampling intervals, from 6 seconds to one hour.

The FDR data agreed with SCADA-UT, confirming that it is suitable for monitoring. Frequency averaged nearly 60 Hz, typically between 59.93 and 60.07 Hz, with a standard deviation of about 0.025 Hz. Disturbances were more frequent on Sundays and in the afternoon. Temperature correlated with event counts in one of the nine cases, with moderate to strong correlations. The LSTM reached an MSE of 0.01 and an R2 of 0.8375 at 6-second resolution, but performed worse on hourly data. These results support continuous monitoring and short-term frequency forecasting for the Salvadoran grid.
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
