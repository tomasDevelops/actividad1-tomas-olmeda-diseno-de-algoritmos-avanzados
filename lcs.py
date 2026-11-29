"""Tres algoritmos para la subsecuencia común más larga (LCS) de dos cadenas.

Versión A: lcs_recursiva   -> recursiva directa, sin memorización.
Versión B: lcs_hirschberg  -> divide y conquista de Hirschberg.
Versión C: lcs_tabular     -> programación dinámica tabular.
"""

import sys
from array import array


# ---------------------------------------------------------------------------
# Versión A: recursiva directa
# ---------------------------------------------------------------------------

def lcs_recursiva(x, y):
    """Aplica la recurrencia tal cual. Tiempo O(2^(n+m)), espacio O(n+m)."""
    sys.setrecursionlimit(max(sys.getrecursionlimit(), len(x) + len(y) + 100))

    def lcs_de_prefijos(i, j):
        """LCS de x[:i] e y[:j]."""
        if i == 0 or j == 0:                      # caso base: un prefijo vacío
            return ""
        if x[i - 1] == y[j - 1]:                  # coinciden: el símbolo entra en la LCS
            return lcs_de_prefijos(i - 1, j - 1) + x[i - 1]
        lcs_quitando_de_x = lcs_de_prefijos(i - 1, j)   # descartar el último símbolo de x
        lcs_quitando_de_y = lcs_de_prefijos(i, j - 1)   # descartar el último símbolo de y
        if len(lcs_quitando_de_x) >= len(lcs_quitando_de_y):
            return lcs_quitando_de_x
        return lcs_quitando_de_y

    return lcs_de_prefijos(len(x), len(y))

# ---------------------------------------------------------------------------
# Versión B: divide y conquista de Hirschberg
# ---------------------------------------------------------------------------

def ultima_fila(x, y):
    """Última fila de la tabla de x frente a y, guardando solo dos filas. Espacio Θ(m)."""
    fila_anterior = nueva_fila(len(y) + 1)
    for simbolo_x in x:
        fila_actual = nueva_fila(len(y) + 1)
        for j, simbolo_y in enumerate(y, 1):
            if simbolo_x == simbolo_y:
                fila_actual[j] = fila_anterior[j - 1] + 1
            else:
                fila_actual[j] = max(fila_anterior[j], fila_actual[j - 1])
        fila_anterior = fila_actual
    return fila_anterior


def lcs_hirschberg(x, y):
    """Tiempo Θ(n·m) y espacio lineal. Las filas tienen la longitud de la cadena corta."""
    if len(y) > len(x):
        x, y = y, x                               # la LCS es simétrica
    return _hirschberg(x, y)


def _hirschberg(x, y):
    n, m = len(x), len(y)
    if n == 0 or m == 0:
        return ""
    if n == 1:                                    # caso base: un solo símbolo
        return x if x in y else ""
    mitad = n // 2                                # DIVIDIR: x por la mitad
    fila_izquierda = ultima_fila(x[:mitad], y)                 # F en la memoria: primera mitad hacia delante
    fila_derecha = ultima_fila(x[mitad:][::-1], y[::-1])       # R en la memoria: segunda mitad hacia atrás
    corte = max(range(m + 1), key=lambda k: fila_izquierda[k] + fila_derecha[m - k])   # mejor k para cortar y
    del fila_izquierda, fila_derecha              # se liberan antes de bajar
    return _hirschberg(x[:mitad], y[:corte]) + _hirschberg(x[mitad:], y[corte:])   # VENCER y COMBINAR

# ---------------------------------------------------------------------------
# Versión C: programación dinámica tabular
# ---------------------------------------------------------------------------

def nueva_fila(longitud):
    """Fila de ceros con enteros de 4 bytes (array('i'))."""
    return array("i", [0]) * longitud


def tabla_lcs(x, y):
    """Tabla (n+1) x (m+1) con tabla[i][j] = longitud de la LCS de x[:i] e y[:j]."""
    tabla = [nueva_fila(len(y) + 1)]              # fila 0: caso base
    for simbolo_x in x:
        fila_anterior, fila_actual = tabla[-1], nueva_fila(len(y) + 1)
        for j, simbolo_y in enumerate(y, 1):
            if simbolo_x == simbolo_y:
                fila_actual[j] = fila_anterior[j - 1] + 1
            else:
                fila_actual[j] = max(fila_anterior[j], fila_actual[j - 1])
        tabla.append(fila_actual)
    return tabla


def lcs_tabular(x, y):
    """Rellena la tabla y reconstruye la LCS hacia atrás. Tiempo y espacio Θ(n·m)."""
    tabla = tabla_lcs(x, y)
    i, j, simbolos_lcs = len(x), len(y), []
    while i > 0 and j > 0:
        if x[i - 1] == y[j - 1]:                  # diagonal: el símbolo es de la LCS
            simbolos_lcs.append(x[i - 1])
            i, j = i - 1, j - 1
        elif tabla[i - 1][j] >= tabla[i][j - 1]:  # en empate se sube (arriba)
            i -= 1
        else:
            j -= 1
    return "".join(reversed(simbolos_lcs))        # se recogieron del final al principio
