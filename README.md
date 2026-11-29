# Actividad 1 · Subsecuencia común más larga (LCS)

Tres algoritmos para la LCS de dos cadenas y su comparación de tiempo de CPU y memoria.

| Versión | Algoritmo | Función en `lcs.py` | Tiempo | Espacio |
|---|---|---|---|---|
| A | Recursiva directa (sin memorización) | `lcs_recursiva` | O(2^(n+m)) | O(n + m) |
| B | Divide y conquista de Hirschberg | `lcs_hirschberg` | Θ(n·m) | lineal |
| C | Programación dinámica tabular | `lcs_tabular` | Θ(n·m) | Θ(n·m) |

## Requisitos

Python 3.8 o superior. Los algoritmos y las medidas solo usan la biblioteca estándar.
`matplotlib` es opcional y solo sirve para dibujar las gráficas (`pip install matplotlib`).

## Ejecución (un único comando)

```bash
make
```

Ejecuta los experimentos y genera las tablas y gráficas (menos de un minuto). Sin `make`, por
ejemplo en Windows:

```bash
python experimentos.py
```

## Ficheros

| Fichero | Contenido |
|---|---|
| `lcs.py` | Las tres versiones |
| `experimentos.py` | Genera las parejas de cadenas, mide tiempo de CPU (`time.process_time`) y memoria máxima (`tracemalloc`) |
| `resultados/resultados.md` | Tablas de resultados (se generan al ejecutar) |
| `resultados/figura1_tiempo.png` | Figura 1 de la memoria: tiempo de CPU |
| `resultados/figura2_memoria.png` | Figura 2 de la memoria: memoria máxima |

## Experimentos

1. **Parejas de longitud creciente**: 8 parejas de cadenas aleatorias de ADN (A, C, G, T) con
   n = m = 10, 12, 14, 16, 250, 500, 1 000 y 2 000. La versión A solo se ejecuta hasta 16
   símbolos porque con más tarda demasiado. Tiempo: mediana de 3 repeticiones. Las llamadas
   cortas se repiten en bloques de al menos 200 ms y se divide el tiempo entre el número de llamadas,
   porque el reloj de CPU de Windows solo avanza a saltos de 15,6 ms.
2. **Peor caso de la versión A**: cadenas sin ningún símbolo común (n = 8 a 13), donde el
   número de llamadas es exactamente 2·C(2n, n) − 1.

Las cadenas usan una semilla fija, así que cada ejecución genera las mismas parejas.
