# Verificación sintética de la primera iteración

Estos resultados verifican la implementación; no estiman rendimiento en personas reales.

Semilla 20260927; 300 relaciones; 400 identidades; 100 componentes; 5 folds disjuntos.

| Variante | Modelo | MAE | RMSE | R² | Pearson | Spearman |
|---|---|---:|---:|---:|---:|---:|
| raw | dummy | 12.254 | 15.219 | -0.014 | -0.157 | -0.130 |
| raw | gradient_boosting | 9.171 | 11.600 | 0.411 | 0.648 | 0.654 |
| raw | random_forest | 9.658 | 11.944 | 0.375 | 0.613 | 0.614 |
| raw | ridge | 12.064 | 15.404 | -0.039 | 0.444 | 0.445 |
| raw_pair | dummy | 12.254 | 15.219 | -0.014 | -0.157 | -0.130 |
| raw_pair | gradient_boosting | 9.090 | 11.430 | 0.428 | 0.671 | 0.675 |
| raw_pair | random_forest | 9.394 | 11.708 | 0.400 | 0.633 | 0.639 |
| raw_pair | ridge | 13.112 | 16.780 | -0.233 | 0.411 | 0.410 |
| without_apego | dummy | 12.254 | 15.219 | -0.014 | -0.157 | -0.130 |
| without_apego | gradient_boosting | 9.071 | 11.394 | 0.432 | 0.673 | 0.677 |
| without_apego | random_forest | 9.401 | 11.720 | 0.399 | 0.632 | 0.636 |
| without_apego | ridge | 13.083 | 16.720 | -0.224 | 0.415 | 0.406 |
| without_estilo_de_vida | dummy | 12.254 | 15.219 | -0.014 | -0.157 | -0.130 |
| without_estilo_de_vida | gradient_boosting | 9.178 | 11.485 | 0.423 | 0.663 | 0.668 |
| without_estilo_de_vida | random_forest | 9.431 | 11.735 | 0.397 | 0.631 | 0.637 |
| without_estilo_de_vida | ridge | 12.847 | 16.112 | -0.136 | 0.444 | 0.453 |
| without_expectativas | dummy | 12.254 | 15.219 | -0.014 | -0.157 | -0.130 |
| without_expectativas | gradient_boosting | 9.041 | 11.408 | 0.430 | 0.673 | 0.677 |
| without_expectativas | random_forest | 9.378 | 11.702 | 0.401 | 0.633 | 0.640 |
| without_expectativas | ridge | 13.026 | 16.509 | -0.193 | 0.428 | 0.423 |
| without_personalidad | dummy | 12.254 | 15.219 | -0.014 | -0.157 | -0.130 |
| without_personalidad | gradient_boosting | 12.152 | 15.347 | -0.031 | 0.038 | 0.073 |
| without_personalidad | random_forest | 12.296 | 15.439 | -0.043 | -0.017 | 0.014 |
| without_personalidad | ridge | 19.438 | 23.731 | -1.465 | -0.015 | -0.026 |
| without_preferencias | dummy | 12.254 | 15.219 | -0.014 | -0.157 | -0.130 |
| without_preferencias | gradient_boosting | 9.054 | 11.394 | 0.432 | 0.674 | 0.677 |
| without_preferencias | random_forest | 9.395 | 11.682 | 0.403 | 0.635 | 0.642 |
| without_preferencias | ridge | 12.169 | 15.122 | -0.001 | 0.498 | 0.495 |
| without_proyecto_vital | dummy | 12.254 | 15.219 | -0.014 | -0.157 | -0.130 |
| without_proyecto_vital | gradient_boosting | 9.090 | 11.431 | 0.428 | 0.670 | 0.675 |
| without_proyecto_vital | random_forest | 9.387 | 11.704 | 0.400 | 0.633 | 0.640 |
| without_proyecto_vital | ridge | 13.020 | 16.823 | -0.239 | 0.423 | 0.419 |
| without_valores | dummy | 12.254 | 15.219 | -0.014 | -0.157 | -0.130 |
| without_valores | gradient_boosting | 9.343 | 11.933 | 0.377 | 0.622 | 0.637 |
| without_valores | random_forest | 9.670 | 11.996 | 0.370 | 0.609 | 0.609 |
| without_valores | ridge | 12.981 | 16.642 | -0.212 | 0.385 | 0.393 |

Métricas agrupadas sobre predicciones out-of-fold; no son métricas de un test final reservado. Correlaciones de predicción constante por fold: N/D. La media del Dummy cambia entre folds: su correlación OOF puede no ser nula.

No se ha seleccionado un modelo ni ajustado hiperparámetros usando estos resultados. Artefactos locales en experiments/synthetic_baseline; no versionar predicciones reales.
