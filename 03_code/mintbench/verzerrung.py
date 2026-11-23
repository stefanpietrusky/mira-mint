"""Verzerrungen des Bewerter-Panels: Länge der Antwort und Bevorzugung der eigenen Modellfamilie.

Aufruf (im Ordner 03_code; für den Hauptlauf vorher MINTBENCH_LAUF=hauptlauf setzen):
  python -m mintbench.verzerrung --items <A1.jsonl> <A2.jsonl> <A3.jsonl> <A4.jsonl>

1. Länge: Je Item Rangkorrelation (Spearman) zwischen Antwortlänge und Panel-Urteil über die Kandidaten,
   gemittelt über die Items. So bleibt die Schwierigkeit des Items außen vor. Zum Vergleich dieselbe
   Korrelation für den Anteil erfüllter Prüfkriterien: Steigt auch er mit der Länge, sind längere
   Antworten wohl tatsächlich vollständiger; steigt nur die Rasterstufe, spricht das für Längenbias.
2. Eigene Familie: gekreuzter Vergleich zweier Bewerter, deren Familien auch als Kandidaten antreten
   (hier OpenAI und Anthropic). Vorsprung von Familie A vor Familie B im Urteil von A minus derselbe
   Vorsprung im Urteil von B, je Bewerter z-standardisiert. Die tatsächliche Qualität fällt heraus,
   weil beide dieselben Antworten bewerten. Dazu eine beschreibende Tabelle je Kandidat gegenüber dem
   neutralen Bewerter (DeepSeek).
   95-%-Intervall per Bootstrap über Items.
Ergebnis: 06_ergebnisse/verzerrung_<zeit>.md
"""
from __future__ import annotations

import argparse
import datetime as dt
import random
import statistics
from collections import defaultdict

from . import items as itemmod
from .common import ERGEBNISSE, PANEL, ROH, lese_jsonl
from .genauigkeit import perzentil
from .panel import GILT, TYPEN, _a4_lesbar, _zeile_a4, urteil_von, zusammenfassen
from .statistik import spearman

FAMILIEN = (("gpt-oss", "OpenAI"), ("gpt", "OpenAI"), ("claude", "Anthropic"), ("gemini", "Google"),
            ("gemma", "Google"), ("deepseek", "DeepSeek"), ("ministral", "Mistral"), ("mistral", "Mistral"),
            ("qwen", "Alibaba"), ("llama", "Meta"))
ZIEHUNGEN = 2000
SEED = 20261101


def familie(name: str) -> str:
    n = name.lower().removeprefix("panel-")
    for praefix, fam in FAMILIEN:
        if n.startswith(praefix):
            return fam
    return "andere"


def stufe(item: dict, u: dict):
    """Ein Wert je Urteil: Mittel der Rasterstufen (A1 bis A3) bzw. gelöst 0/1 (A4)."""
    if item["typ"] == "A4":
        return None
    w = [u[k] for k in GILT[item["typ"]] if isinstance(u.get(k), (int, float))]
    return statistics.mean(w) if w else None


def laengen_bias(items: dict) -> list[str]:
    laenge = {(e["item_id"], e["modell"]): len(e.get("antwort") or "")
              for d in sorted(ROH.glob("*.jsonl")) for e in lese_jsonl(d)}
    je_item = defaultdict(list)
    for z in zusammenfassen({k: v for k, v in items.items() if v["typ"] in ("A1", "A2", "A3")}):
        st = [z[k] for k in GILT[z["typ"]] if z[k] != ""]
        if st:
            je_item[z["item_id"]].append((laenge.get((z["item_id"], z["kandidat"]), 0),
                                          statistics.mean(st), z["pruefkriterien_erfuellt"]))
    t = ["## Länge der Antwort", "",
         "| Typ | Items | Spearman Länge–Rasterstufe | Spearman Länge–Prüfkriterien |", "| --- | --- | --- | --- |"]
    for typ in ("A1", "A2", "A3"):
        r_st, r_pk = [], []
        for iid, werte in je_item.items():
            if items[iid]["typ"] != typ or len(werte) < 4:
                continue
            l, s, p = zip(*werte)
            for ziel, r in ((r_st, spearman(list(l), list(s))), (r_pk, spearman(list(l), list(p)))):
                if r is not None and r == r:
                    ziel.append(r)
        if r_st or r_pk:
            t.append(f"| {typ} | {len(r_st)} | {statistics.mean(r_st):.2f} | "
                     f"{(statistics.mean(r_pk) if r_pk else float('nan')):.2f} |")
    t += ["", "Mittel der Korrelationen je Item (nur Items mit Streuung).", ""]
    return t


def raenge(werte: list[float]) -> list[float]:
    """Durchschnittsränge, auf 0 (schlechtester) bis 1 (bester) normiert."""
    ordnung = sorted(range(len(werte)), key=lambda i: werte[i])
    r = [0.0] * len(werte)
    i = 0
    while i < len(ordnung):
        j = i
        while j + 1 < len(ordnung) and werte[ordnung[j + 1]] == werte[ordnung[i]]:
            j += 1
        for k in range(i, j + 1):
            r[ordnung[k]] = (i + j) / 2
        i = j + 1
    n = len(werte) - 1
    return [x / n for x in r] if n > 0 else [0.5] * len(werte)


def _urteile_je_antwort(items: dict) -> dict:
    """(item, kandidat) -> bewerter -> Wert (A1 bis A3: Mittel der Rasterstufen; A4: gelöst 0/1)."""
    urteile = defaultdict(dict)
    roh = {(e["item_id"], e["modell"]): e.get("antwort") or ""
           for d in sorted(ROH.glob("*.jsonl")) for e in lese_jsonl(d)}
    for d in sorted(PANEL.glob("*.jsonl")):
        for u in lese_jsonl(d):
            item = items.get(u["item_id"])
            v = urteil_von(u)
            if not item or not v or item["typ"] not in TYPEN:
                continue
            if item["typ"] == "A4":
                wert = _zeile_a4(item, [v], _a4_lesbar(roh.get((u["item_id"], u["kandidat"]), "")))["a4_geloest"]
            else:
                wert = stufe(item, v)
            if wert is not None:
                urteile[(u["item_id"], u["kandidat"])][u["panel"]] = float(wert)
    return urteile


def _z_standardisiert(urteile: dict, bewerter: list[str]) -> dict:
    """Je Bewerter auf Mittel 0 und Streuung 1 bringen, damit Strenge und Spreizung nicht als Bevorzugung zählen."""
    kenn = {}
    for p in bewerter:
        w = [d[p] for d in urteile.values() if p in d]
        sd = statistics.pstdev(w) if len(w) > 1 else 0
        kenn[p] = (statistics.mean(w) if w else 0, sd or 1)
    return {k: {p: (v - kenn[p][0]) / kenn[p][1] for p, v in d.items()} for k, d in urteile.items()}


def eigene_familie(items: dict) -> list[str]:
    roh_urteile = _urteile_je_antwort(items)
    bewerter = sorted({p for d in roh_urteile.values() for p in d})
    kandidaten_fam = {familie(k) for (_, k) in roh_urteile}
    befangen = [p for p in bewerter if familie(p) in kandidaten_fam]
    neutral = [p for p in bewerter if familie(p) not in kandidaten_fam]
    rnd = random.Random(SEED)
    t = ["## Bevorzugung der eigenen Modellfamilie", "",
         "Gekreuzter Vergleich zweier Bewerter A und B, deren Familien auch als Kandidaten antreten: Je Item der "
         "Vorsprung der Familie A vor der Familie B im Urteil von A minus derselbe Vorsprung im Urteil von B. "
         "Weil beide Bewerter dieselben Antworten bewerten, fällt die tatsächliche Qualität heraus; positiv = "
         "mindestens einer der beiden bevorzugt die eigene Familie. Werte je Bewerter z-standardisiert "
         "(Mittel 0, Streuung 1), damit unterschiedliche Strenge nicht als Bevorzugung zählt. "
         "A1 bis A3: Mittel der Rasterstufen; A4: gelöst ja/nein.", "",
         "| Bewerter A | Bewerter B | Bereich | Items | Bevorzugung (z) | 95-%-Intervall |", "| --- | --- | --- | --- | --- | --- |"]
    for bereich, typen in (("A1–A3", ("A1", "A2", "A3")), ("A4", ("A4",))):
        teil = {k: d for k, d in roh_urteile.items() if items[k[0]]["typ"] in typen}
        z = _z_standardisiert(teil, bewerter)
        for i, pa in enumerate(befangen):
            for pb in befangen[i + 1:]:
                fa, fb = familie(pa), familie(pb)
                je_item = defaultdict(lambda: defaultdict(list))   # item -> (bewerter, familie) -> werte
                for (iid, kand), d in z.items():
                    if pa in d and pb in d and familie(kand) in (fa, fb):
                        for p in (pa, pb):
                            je_item[iid][(p, familie(kand))].append(d[p])
                ids = [iid for iid, g in je_item.items() if all(g[(p, f)] for p in (pa, pb) for f in (fa, fb))]
                if not ids:
                    continue

                def effekt(auswahl):
                    m = lambda iid, p, f: statistics.mean(je_item[iid][(p, f)])
                    return statistics.mean((m(i, pa, fa) - m(i, pa, fb)) - (m(i, pb, fa) - m(i, pb, fb))
                                           for i in auswahl)
                boot = [effekt([rnd.choice(ids) for _ in ids]) for _ in range(ZIEHUNGEN)]
                t.append(f"| {pa} | {pb} | {bereich} | {len(ids)} | {effekt(ids):+.3f} | "
                         f"{perzentil(boot, 0.025):+.3f} bis {perzentil(boot, 0.975):+.3f} |")
    t += ["", "Enthält das Intervall die Null nicht, ist eine Bevorzugung der eigenen Familie gesichert.", ""]
    # Beschreibende Übersicht je Kandidat
    if neutral:
        t += ["### Rangvorteil je Kandidat gegenüber dem neutralen Bewerter (A1–A3)", "",
              f"Neutral: {', '.join(neutral)}. Je Item Rangfolge der Kandidaten (0 = schlechtester, 1 = bester); "
              "Wert = mittlerer Rang beim Bewerter minus beim neutralen Bewerter. Starke Kandidaten erhalten bei "
              "strengen Bewertern oft einen Vorteil, weil der milde neutrale Bewerter sie gleichauf an die Decke setzt; "
              "eine Bevorzugung zeigt sich erst, wenn die eigene Familie deutlich mehr gewinnt als gleich starke andere.", ""]
        teil = {k: d for k, d in roh_urteile.items() if items[k[0]]["typ"] in ("A1", "A2", "A3")}
        gruppen = defaultdict(list)
        for (iid, kand), d in teil.items():
            if all(p in d for p in bewerter):
                gruppen[iid].append((kand, d))
        vorteil = defaultdict(lambda: defaultdict(list))
        for iid, zeilen in gruppen.items():
            if len(zeilen) < 3:
                continue
            r_n = raenge([statistics.mean(d[q] for q in neutral) for _, d in zeilen])
            for p in befangen:
                r_p = raenge([d[p] for _, d in zeilen])
                for (kand, _), a, b in zip(zeilen, r_p, r_n):
                    vorteil[kand][p].append(a - b)
        t += ["| Kandidat | Familie | " + " | ".join(befangen) + " |", "| --- | --- | " + " | ".join("---" for _ in befangen) + " |"]
        for kand in sorted(vorteil, key=lambda k: -statistics.mean(vorteil[k][befangen[0]])):
            t.append(f"| {kand} | {familie(kand)} | " + " | ".join(f"{statistics.mean(vorteil[kand][p]):+.3f}" for p in befangen) + " |")
        t.append("")
    return t


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", nargs="+", required=True)
    ap.add_argument("--nur-geprueft", action="store_true")
    a = ap.parse_args()
    items = {i["id"]: i for p in a.items for i in itemmod.lade(p)
             if not a.nur_geprueft or i["status"] == "geprueft"}
    t = [f"# Verzerrungen des Panels ({dt.date.today():%d.%m.%Y})", ""] + laengen_bias(items) + eigene_familie(items)
    ERGEBNISSE.mkdir(parents=True, exist_ok=True)
    stempel = f"{dt.datetime.now():%Y%m%d-%H%M}"
    (ERGEBNISSE / f"verzerrung_{stempel}.md").write_text("\n".join(t), encoding="utf-8")
    print("\n".join(t))


if __name__ == "__main__":
    main()
