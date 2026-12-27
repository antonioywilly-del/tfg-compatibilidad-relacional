"""Agregadores experimentales de resultados normalizados; no escalas validadas."""
import math

def quality(a, b, method="harmonic"):
    if not all(isinstance(x, (int, float)) and math.isfinite(x) and 0 <= x <= 1 for x in (a,b)):
        raise ValueError("Satisfacción requiere dos valores finitos en [0,1]")
    functions = {"harmonic": lambda: 0 if a+b == 0 else 2*a*b/(a+b),
                 "arithmetic": lambda: (a+b)/2, "geometric": lambda: math.sqrt(a*b),
                 "minimum": lambda: min(a,b)}
    if method not in functions:
        raise ValueError("Agregador desconocido")
    return 100 * functions[method]()
