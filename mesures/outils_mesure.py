"""Outils communs aux scripts de mesure."""

import statistics
import timeit
from collections.abc import Callable
from functools import partial

REPETITIONS = 5


def sku_numero(i: int) -> str:
    """Fabrique un SKU valide et unique."""
    bloc, numero = divmod(i, 10_000)
    lettres = "".join(chr(ord("A") + (bloc // 26**k) % 26) for k in (2, 1, 0))
    return f"{lettres}-{numero:04d}"


def mediane_ms(fonction: Callable, *arguments, nombre: int = 1) -> float:
    appel = partial(fonction, *arguments)
    durees = timeit.repeat(appel, number=nombre, repeat=REPETITIONS)
    return statistics.median(durees) / nombre * 1000
