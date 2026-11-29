"""Mide tiempo de CPU y memoria máxima de las tres versiones y genera tablas y gráficas.

Uso:  python experimentos.py      (o simplemente: make)
Resultados en la carpeta resultados/.
"""

import math
import platform
import random
import statistics
import time
import tracemalloc
from pathlib import Path

from lcs import lcs_hirschberg, lcs_recursiva, lcs_tabular

VERSIONES = {"A": lcs_recursiva, "B": lcs_hirschberg, "C": lcs_tabular}
LONGITUDES = [10, 12, 14, 16, 250, 500, 1000, 2000]   # ocho parejas, la mayor de 2 000 símbolos
LONGITUD_MAXIMA_A = 16                           # con más símbolos la versión A tarda demasiado
LONGITUDES_PEOR_CASO_A = [8, 9, 10, 11, 12, 13]  # cadenas sin símbolos comunes
REPETICIONES = 3
SEGUNDOS_MINIMOS_POR_BLOQUE = 0.2                # el reloj de CPU de Windows avanza a saltos de 15,6 ms
CARPETA_RESULTADOS = Path("resultados")


def cadena_aleatoria(longitud, semilla):
    """Cadena aleatoria de ADN (A, C, G, T); la misma semilla da siempre la misma cadena."""
    return "".join(random.Random(semilla).choices("ACGT", k=longitud))


def es_subsecuencia(subsecuencia, cadena):
    """True si los símbolos de 'subsecuencia' aparecen en 'cadena' en el mismo orden."""
    simbolos_restantes = iter(cadena)
    return all(simbolo in simbolos_restantes for simbolo in subsecuencia)


def cpu_por_llamada(funcion, x, y, num_llamadas):
    """Tiempo de CPU medio por llamada al ejecutar funcion(x, y) num_llamadas veces seguidas."""
    inicio = time.process_time()
    for _ in range(num_llamadas):
        funcion(x, y)
    return (time.process_time() - inicio) / num_llamadas


def llamadas_por_bloque(funcion, x, y):
    """Llamadas seguidas necesarias para que un bloque dure al menos SEGUNDOS_MINIMOS_POR_BLOQUE.

    El reloj de CPU puede ser poco preciso (en Windows avanza a saltos de 15,6 ms), así que
    las llamadas cortas se repiten en bloque y se divide el tiempo entre el número de llamadas.
    """
    num_llamadas = 1
    while cpu_por_llamada(funcion, x, y, num_llamadas) * num_llamadas < SEGUNDOS_MINIMOS_POR_BLOQUE:
        num_llamadas *= 2
    return num_llamadas


def medir(funcion, x, y):
    """Devuelve (LCS obtenida, tiempo de CPU en s, memoria máxima en bytes)."""
    lcs = funcion(x, y)
    num_llamadas = llamadas_por_bloque(funcion, x, y)
    tiempos = [cpu_por_llamada(funcion, x, y, num_llamadas) for _ in range(REPETICIONES)]
    tracemalloc.start()                           # la memoria se mide en otra ejecución
    funcion(x, y)
    memoria_maxima = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return lcs, statistics.median(tiempos), memoria_maxima


def experimento_principal():
    mediciones = []
    for n in LONGITUDES:
        x, y = cadena_aleatoria(n, 2026 + n), cadena_aleatoria(n, 4052 + n)
        longitudes_lcs = set()                    # deben coincidir en las tres versiones
        for version, funcion in VERSIONES.items():
            if version == "A" and n > LONGITUD_MAXIMA_A:
                mediciones.append({"n": n, "version": version, "longitud_lcs": "",
                                   "cpu_s": "", "memoria_bytes": ""})
                continue
            lcs, segundos_cpu, memoria_maxima = medir(funcion, x, y)
            assert es_subsecuencia(lcs, x) and es_subsecuencia(lcs, y)
            longitudes_lcs.add(len(lcs))
            mediciones.append({"n": n, "version": version, "longitud_lcs": len(lcs),
                               "cpu_s": segundos_cpu, "memoria_bytes": memoria_maxima})
            print(f"  n = {n:5d}  versión {version}:  {segundos_cpu:10.6f} s  {memoria_maxima / 1024:10.1f} KiB")
        assert len(longitudes_lcs) == 1, "las versiones no coinciden"
    return mediciones


def experimento_peor_caso():
    """Versión A con cadenas sin nada en común: llamadas = 2·C(2n, n) − 1."""
    mediciones = []
    for n in LONGITUDES_PEOR_CASO_A:
        x, y = "A" * n, "B" * n
        segundos_cpu = cpu_por_llamada(lcs_recursiva, x, y, llamadas_por_bloque(lcs_recursiva, x, y))
        llamadas_recursivas = 2 * math.comb(2 * n, n) - 1
        mediciones.append({"n": n, "llamadas": llamadas_recursivas, "cpu_s": segundos_cpu})
        print(f"  peor caso n = {n:2d}:  {llamadas_recursivas:12d} llamadas  {segundos_cpu:8.3f} s")
    return mediciones


def formato_tiempo(segundos):
    if segundos == "":
        return "no viable"
    if segundos < 1e-3:
        return f"{segundos * 1e6:.1f} µs"
    return f"{segundos * 1e3:.2f} ms" if segundos < 1 else f"{segundos:.2f} s"


def formato_memoria(num_bytes):
    if num_bytes == "":
        return "—"
    return f"{num_bytes / 1024:.1f} KiB" if num_bytes < 1024 ** 2 else f"{num_bytes / 1024 ** 2:.1f} MiB"


def guardar_tablas(mediciones, mediciones_peor_caso):
    por_longitud = {}                             # {n: {"A": medición, "B": medición, "C": medición}}
    for medicion in mediciones:
        por_longitud.setdefault(medicion["n"], {})[medicion["version"]] = medicion
    lineas = ["# Resultados", "",
              f"Entorno: Python {platform.python_version()}, {platform.system()} {platform.machine()}, "
              f"mediana de {REPETICIONES} repeticiones; las llamadas cortas se repiten en bloques "
              f"de al menos {SEGUNDOS_MINIMOS_POR_BLOQUE * 1e3:.0f} ms y se divide entre el número de llamadas.", "",
              "| n = m | LCS | CPU A | CPU B | CPU C | Memoria A | Memoria B | Memoria C |",
              "|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for n, por_version in por_longitud.items():
        tiempos = " | ".join(formato_tiempo(por_version[version]["cpu_s"]) for version in "ABC")
        memorias = " | ".join(formato_memoria(por_version[version]["memoria_bytes"]) for version in "ABC")
        lineas.append(f"| {n} | {por_version['C']['longitud_lcs']} | {tiempos} | {memorias} |")
    lineas += ["", "## Peor caso de la versión A", "",
               "| n = m | Llamadas 2·C(2n, n) − 1 | CPU | ns por llamada |", "|---:|---:|---:|---:|"]
    for medicion in mediciones_peor_caso:
        ns_por_llamada = medicion["cpu_s"] / medicion["llamadas"] * 1e9
        lineas.append(f"| {medicion['n']} | {medicion['llamadas']:,} | {formato_tiempo(medicion['cpu_s'])} | "
                      f"{ns_por_llamada:.0f} |".replace(",", " "))
    (CARPETA_RESULTADOS / "resultados.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def guardar_graficas(mediciones):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("  (matplotlib no está instalado: se omiten las gráficas)")
        return
    plt.rcParams.update({"font.size": 12.5, "axes.spines.top": False, "axes.spines.right": False})
    estilo_por_version = {"A": ("A · Recursiva directa", "#d35400", "o"),
                          "B": ("B · Hirschberg", "#1f6fd1", "s"),
                          "C": ("C · PD tabular", "#8a8a80", "^")}
    for medida, nombre_fichero, etiqueta_eje_y, titulo in [
        ("cpu_s", "figura1_tiempo.png", "Tiempo de CPU (s)", "Figura 1. Tiempo de CPU frente al tamaño"),
        ("memoria_bytes", "figura2_memoria.png", "Memoria máxima (bytes)", "Figura 2. Memoria máxima frente al tamaño"),
    ]:
        fig, ax = plt.subplots(figsize=(7, 4.3))
        for version, (leyenda, color, marcador) in estilo_por_version.items():
            puntos = [(medicion["n"], medicion[medida]) for medicion in mediciones
                      if medicion["version"] == version and medicion[medida] != ""]
            ax.plot(*zip(*puntos), marker=marcador, color=color, lw=2, label=leyenda)
        ax.set(xscale="log", yscale="log", xlabel="Longitud de las cadenas (n = m)", ylabel=etiqueta_eje_y)
        ax.set_title(titulo, loc="left", fontsize=13, fontweight="bold")
        ax.grid(True, alpha=0.3)
        ax.legend()
        fig.tight_layout()
        fig.savefig(CARPETA_RESULTADOS / nombre_fichero, dpi=200)
        plt.close(fig)


def main():
    CARPETA_RESULTADOS.mkdir(exist_ok=True)
    print("Experimento 1: parejas de longitud creciente")
    mediciones = experimento_principal()
    print("Experimento 2: peor caso de la versión A")
    mediciones_peor_caso = experimento_peor_caso()
    guardar_tablas(mediciones, mediciones_peor_caso)
    guardar_graficas(mediciones)
    print(f"Hecho: tablas y gráficas en {CARPETA_RESULTADOS}/")


if __name__ == "__main__":
    main()
