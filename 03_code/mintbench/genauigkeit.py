"""Konfidenzintervalle und gepaarte Modellvergleiche (Bootstrap über Items).

Aufruf (im Ordner 03_code; für den Hauptlauf vorher MINTBENCH_LAUF=hauptlauf setzen):
  python -m mintbench.genauigkeit --items <A1.jsonl> <A2.jsonl> <A3.jsonl> <A4.jsonl> <A5.jsonl>

Je Kennzahl und Modell: Mittelwert über die Items mit 95-%-Intervall (Perzentil-Bootstrap über Items,
2000 Ziehungen, fester Seed). Bei Ja/Nein-Kennzahlen zusätzlich das Wilson-Intervall, weil der
Bootstrap bei 0 % oder 100 % kein Intervall liefert.
Gepaarter Vergleich: In jeder Ziehung werden dieselben Items für alle Modelle verwendet. Ein Modell gilt
als gesichert besser, wenn das 95-%-Intervall der Differenz die Null nicht enthält (ohne Korrektur für
Mehrfachvergleiche; im Bericht so ausweisen).
Quellen: A1 bis A4 aus den Panel-Urteilen (Median bzw. Mehrheit), A5 automatisch aus den Rohantworten.
Mit --ohne-eigene-familie: Sensitivitätsrechnung, bei der für jeden Kandidaten das Urteil des Bewerters
aus derselben Modellfamilie ausgelassen wird (gegen Selbstbevorzugung).
Ergebnis: 06_ergebnisse/genauigkeit_<zeit>.md und .csv
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import math
import random
import statistics
from collections import defaultdict

from . import items as itemmod
from .auswertung import bewerte_a5
from .common import ERGEBNISSE, ROH, lese_jsonl
from .panel import GILT, TYPEN, zusammenfassen

ZIEHUNGEN = 2000
SEED = 20261101
JA_NEIN = ("A4_streng", "A4_streng_komplex", "A5_streng")


def kennwerte(items: dict, ohne_eigene_familie: bool = False) -> dict:
    """Kennzahl -> Modell -> Item -> Wert."""
    w = defaultdict(lambda: defaultdict(dict))
    panel_items = {k: v for k, v in items.items() if v["typ"] in TYPEN}
    if panel_items:
        ohne = None
        if ohne_eigene_familie:
            from .verzerrung import familie
            ohne = lambda panel, kandidat: familie(panel) == familie(kandidat)
        for z in zusammenfassen(panel_items, ohne):
            t, k, iid = z["typ"], z["kandidat"], z["item_id"]
            if t == "A4":
                w["A4_streng"][k][iid] = z["a4_geloest"]
                if z["schwierigkeit"] == "komplex":
                    w["A4_streng_komplex"][k][iid] = z["a4_geloest"]
            else:
                for kr in GILT[t]:
                    if z[kr] != "":
                        w[f"{t}_{kr}"][k][iid] = float(z[kr])
                w[f"{t}_pruefkriterien"][k][iid] = z["pruefkriterien_erfuellt"]
    for d in sorted(ROH.glob("*.jsonl")):
        for e in lese_jsonl(d):
            it = items.get(e["item_id"])
            if it and it["typ"] == "A5":
                r = bewerte_a5(it, e.get("antwort") or "")
                w["A5_streng"][e["modell"]][it["id"]] = int(r["lesbar"] and all(s == i for s, i in r["paare"]))
    return w


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    mitte = (p + z * z / (2 * n)) / (1 + z * z / n)
    breite = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, mitte - breite), min(1.0, mitte + breite))


def perzentil(werte: list[float], q: float) -> float:
    s = sorted(werte)
    i = q * (len(s) - 1)
    u, o = math.floor(i), math.ceil(i)
    return s[u] + (s[o] - s[u]) * (i - u)


def auswerten(daten: dict) -> tuple[list[dict], dict]:
    """Je Kennzahl: Tabellenzeilen und gesicherte Paarvergleiche."""
    zeilen, vergleiche = [], {}
    rnd = random.Random(SEED)
    for kz in sorted(daten):
        modelle = sorted(daten[kz])
        gemeinsam = sorted(set.intersection(*(set(daten[kz][m]) for m in modelle)))
        if not gemeinsam:
            continue
        mat = {m: [daten[kz][m][i] for i in gemeinsam] for m in modelle}
        n = len(gemeinsam)
        boot = {m: [] for m in modelle}
        diffs = defaultdict(list)
        for _ in range(ZIEHUNGEN):
            idx = [rnd.randrange(n) for _ in range(n)]
            mw = {m: sum(mat[m][j] for j in idx) / n for m in modelle}
            for m in modelle:
                boot[m].append(mw[m])
            for a in modelle:
                for b in modelle:
                    if a < b:
                        diffs[(a, b)].append(mw[a] - mw[b])
        gesichert = defaultdict(list)
        for (a, b), d in diffs.items():
            lo, hi = perzentil(d, 0.025), perzentil(d, 0.975)
            if lo > 0:
                gesichert[a].append(b)
            elif hi < 0:
                gesichert[b].append(a)
        vergleiche[kz] = gesichert
        for m in modelle:
            z = {"kennzahl": kz, "modell": m, "n": n, "mittel": round(statistics.mean(mat[m]), 3),
                 "ki_unten": round(perzentil(boot[m], 0.025), 3), "ki_oben": round(perzentil(boot[m], 0.975), 3),
                 "besser_als": len(gesichert[m])}
            if kz in JA_NEIN:
                lo, hi = wilson(int(sum(mat[m])), n)
                z["wilson_unten"], z["wilson_oben"] = round(lo, 3), round(hi, 3)
            zeilen.append(z)
    return zeilen, vergleiche


def bericht(zeilen: list[dict], vergleiche: dict) -> str:
    t = [f"# Genauigkeit der Ergebnisse ({dt.date.today():%d.%m.%Y})", "",
         f"95-%-Intervalle per Bootstrap über Items ({ZIEHUNGEN} Ziehungen, Seed {SEED}). "
         "„Gesichert besser als“: Das Intervall der gepaarten Differenz enthält die Null nicht "
         "(ohne Korrektur für Mehrfachvergleiche). Rasterkriterien auf der Skala 1 bis 4, sonst Anteile.", ""]
    for kz in sorted({z["kennzahl"] for z in zeilen}):
        zs = sorted((z for z in zeilen if z["kennzahl"] == kz), key=lambda z: -z["mittel"])
        jn = kz in JA_NEIN
        t += [f"## {kz} (n = {zs[0]['n']} Items)", "",
              "| Modell | Mittel | 95-%-Intervall" + (" | Wilson" if jn else "") + " | gesichert besser als |",
              "| --- | --- | ---" + (" | ---" if jn else "") + " | --- |"]
        for z in zs:
            besser = ", ".join(sorted(vergleiche[kz].get(z["modell"], []))) or "–"
            t.append(f"| {z['modell']} | {z['mittel']} | {z['ki_unten']}–{z['ki_oben']}"
                     + (f" | {z['wilson_unten']}–{z['wilson_oben']}" if jn else "") + f" | {besser} |")
        t.append("")
    return "\n".join(t)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", nargs="+", required=True)
    ap.add_argument("--nur-geprueft", action="store_true")
    ap.add_argument("--split", choices=["oeffentlich", "test", "alle"], default="alle")
    ap.add_argument("--ohne-eigene-familie", action="store_true",
                    help="Sensitivität: Urteile des Bewerters aus der Familie des Kandidaten auslassen")
    a = ap.parse_args()
    items = {i["id"]: i for p in a.items for i in itemmod.lade(p)
             if (not a.nur_geprueft or i["status"] == "geprueft") and (a.split == "alle" or i["split"] == a.split)}
    zeilen, vergleiche = auswerten(kennwerte(items, a.ohne_eigene_familie))
    if not zeilen:
        raise SystemExit("Keine Daten.")
    ERGEBNISSE.mkdir(parents=True, exist_ok=True)
    stempel = f"{dt.datetime.now():%Y%m%d-%H%M}" + ("_ohne_eigene_familie" if a.ohne_eigene_familie else "")
    text = bericht(zeilen, vergleiche)
    if a.ohne_eigene_familie:
        text = text.replace("\n", "\n\n**Sensitivitätsrechnung:** Für jeden Kandidaten ohne das Urteil des Bewerters "
                            "seiner eigenen Modellfamilie (Median bzw. Mehrheit der übrigen Bewerter).\n", 1)
    (ERGEBNISSE / f"genauigkeit_{stempel}.md").write_text(text, encoding="utf-8")
    spalten = list(dict.fromkeys(k for z in zeilen for k in z))
    with open(ERGEBNISSE / f"genauigkeit_{stempel}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=spalten, delimiter=";", restval="")
        w.writeheader()
        w.writerows(zeilen)
    print(f"Gespeichert: 06_ergebnisse/.../genauigkeit_{stempel}.md und .csv")


if __name__ == "__main__":
    main()
