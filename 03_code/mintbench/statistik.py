"""Übereinstimmungsmaße ohne Zusatzpakete: Krippendorffs Alpha, Spearman, Cohens Kappa.

Krippendorffs Alpha folgt Krippendorff (2011), "Computing Krippendorff's Alpha-Reliability":
Koinzidenzmatrix über alle paarbaren Werte, beobachtete gegen erwartete Abweichung.
"""
from __future__ import annotations

import math
from collections import Counter, defaultdict
from itertools import permutations


def krippendorff_alpha(einheiten: list[list], skala: str = "ordinal") -> float | None:
    """einheiten: je Einheit die Liste der Werte aller Bewerter (None = fehlt).

    skala: 'nominal', 'ordinal' oder 'intervall'. Gibt None zurück, wenn es nichts zu vergleichen gibt.
    """
    o = defaultdict(float)
    for werte in einheiten:
        w = [x for x in werte if x is not None]
        m = len(w)
        if m < 2:
            continue
        for a, b in permutations(range(m), 2):
            o[(w[a], w[b])] += 1 / (m - 1)
    if not o:
        return None
    n_c = Counter()
    for (c, _), v in o.items():
        n_c[c] += v
    n = sum(n_c.values())
    werte = sorted(n_c)
    if len(werte) < 2:
        return None          # keine Varianz: Alpha nicht definiert

    if skala == "nominal":
        def d2(c, k):
            return 0.0 if c == k else 1.0
    elif skala == "intervall":
        def d2(c, k):
            return float(c - k) ** 2
    elif skala == "ordinal":
        pos = {v: i for i, v in enumerate(werte)}

        def d2(c, k):
            i, j = sorted((pos[c], pos[k]))
            s = sum(n_c[werte[g]] for g in range(i, j + 1)) - (n_c[werte[i]] + n_c[werte[j]]) / 2
            return s * s
    else:
        raise ValueError(skala)

    d_o = sum(v * d2(c, k) for (c, k), v in o.items()) / n
    d_e = sum(n_c[c] * n_c[k] * d2(c, k) for c in werte for k in werte) / (n * (n - 1))
    return None if d_e == 0 else 1 - d_o / d_e


def _raenge(x: list[float]) -> list[float]:
    reihenfolge = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[reihenfolge[j + 1]] == x[reihenfolge[i]]:
            j += 1
        for k in range(i, j + 1):
            r[reihenfolge[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x: list[float], y: list[float]) -> float | None:
    paare = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    if len(paare) < 3:
        return None
    rx, ry = _raenge([a for a, _ in paare]), _raenge([b for _, b in paare])
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sxx = sum((a - mx) ** 2 for a in rx)
    syy = sum((b - my) ** 2 for b in ry)
    return None if sxx == 0 or syy == 0 else sxy / math.sqrt(sxx * syy)


def cohen_kappa(x: list, y: list) -> float | None:
    paare = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    if not paare:
        return None
    n = len(paare)
    p_o = sum(a == b for a, b in paare) / n
    kx, ky = Counter(a for a, _ in paare), Counter(b for _, b in paare)
    p_e = sum(kx[k] * ky[k] for k in set(kx) | set(ky)) / (n * n)
    return None if p_e == 1 else (p_o - p_e) / (1 - p_e)


def uebereinstimmung(x: list, y: list) -> float | None:
    paare = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    return sum(a == b for a, b in paare) / len(paare) if paare else None


def gwet_ac2(x: list, y: list, kategorien: list, gewichte: str = "linear") -> float | None:
    """Gwets AC2 für zwei Bewerter (Gwet 2014, Handbook of Inter-Rater Reliability, Kap. 3).

    Robust gegenüber stark ungleich verteilten Kategorien (z. B. fast alles Stufe 4), wo Kappa und
    Alpha paradox niedrig werden. gewichte: 'linear', 'quadratisch' oder 'keine' (dann AC1).
    """
    paare = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    if not paare:
        return None
    q = len(kategorien)
    pos = {k: i for i, k in enumerate(kategorien)}
    spann = q - 1

    def w(i, j):
        if gewichte == "keine":
            return 1.0 if i == j else 0.0
        d = abs(i - j) / spann
        return 1 - d if gewichte == "linear" else 1 - d * d

    n = len(paare)
    p_a = sum(w(pos[a], pos[b]) for a, b in paare) / n
    pi = [(sum(pos[a] == k for a, _ in paare) + sum(pos[b] == k for _, b in paare)) / (2 * n) for k in range(q)]
    t_w = sum(w(i, j) for i in range(q) for j in range(q))
    p_e = t_w / (q * (q - 1)) * sum(p * (1 - p) for p in pi)
    return None if p_e == 1 else (p_a - p_e) / (1 - p_e)
