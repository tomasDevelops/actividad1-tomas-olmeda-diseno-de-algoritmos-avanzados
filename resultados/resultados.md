# Resultados

Entorno: Python 3.14.0, Windows AMD64, mediana de 3 repeticiones; las llamadas cortas se repiten en bloques de al menos 200 ms y se divide entre el número de llamadas.

| n = m | LCS | CPU A | CPU B | CPU C | Memoria A | Memoria B | Memoria C |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 5 | 427.2 µs | 40.1 µs | 14.3 µs | 0.7 KiB | 1.3 KiB | 1.7 KiB |
| 12 | 7 | 4.39 ms | 57.2 µs | 18.1 µs | 0.7 KiB | 1.3 KiB | 2.0 KiB |
| 14 | 7 | 46.88 ms | 68.7 µs | 23.8 µs | 0.9 KiB | 1.4 KiB | 2.4 KiB |
| 16 | 10 | 101.56 ms | 87.7 µs | 28.6 µs | 0.9 KiB | 1.4 KiB | 2.9 KiB |
| 250 | 159 | no viable | 11.23 ms | 5.62 ms | — | 3.9 KiB | 270.6 KiB |
| 500 | 319 | no viable | 42.97 ms | 22.46 ms | — | 7.2 KiB | 1.0 MiB |
| 1000 | 649 | no viable | 179.69 ms | 93.75 ms | — | 13.8 KiB | 3.9 MiB |
| 2000 | 1301 | no viable | 781.25 ms | 421.88 ms | — | 27.0 KiB | 15.5 MiB |

## Peor caso de la versión A

| n = m | Llamadas 2·C(2n, n) − 1 | CPU | ns por llamada |
|---:|---:|---:|---:|
| 8 | 25 739 | 2.08 ms | 81 |
| 9 | 97 239 | 7.32 ms | 75 |
| 10 | 369 511 | 27.34 ms | 74 |
| 11 | 1 410 863 | 101.56 ms | 72 |
| 12 | 5 408 311 | 406.25 ms | 75 |
| 13 | 20 801 199 | 1.56 s | 75 |
