"""Nachbewertung der A3-Antworten aus der Kalibrierung mit dem eingefrorenen Panel-Prompt (0.4).

Zweck: zeigen, wie sich die neue Beschreibung der BEA-Dimension Hilfestellung und die feste Denkstufe
von Claude auf die Urteile auswirken, bevor das Panel alle Antworten des Hauptlaufs bewertet.
Bewertet werden nur die A3-Antworten der Kalibrierungsstichprobe (Pilotantworten), je Panel-Modell einmal.

Aufruf (im Ordner 03_code, OHNE MINTBENCH_LAUF):
  python -m mintbench.nachbewertung --items ../02_items/A3_fehlvorstellung/A3.jsonl
Urteile: 05_bewertungen/kalibrierung/panel_<promptversion>/<panel>.jsonl (vorhandene werden übersprungen)
Bericht: 06_ergebnisse/kalibrierung_nachbewertung_<zeit>.md
"""
from __future__ import annotations

import argparse
import datetime as dt
import glob
import json
import statistics
from collections import Counter

from . import items as itemmod
from . import prompts
from .common import BEWERTUNGEN, CODE, ERGEBNISSE, ROH, dateiname, haenge_an, lade_modelle, lese_jsonl
from .llm import frage, json_aus_text, lade_env
from .panel import urteil_von
from .statistik import gwet_ac2, uebereinstimmung

ORDNER = BEWERTUNGEN / "kalibrierung"
STUFEN = ["nein", "teilweise", "ja"]


def _median_kategorie(werte: list[str]):
    w = sorted(STUFEN.index(x) for x in werte if x in STUFEN)
    return STUFEN[w[len(w) // 2]] if w else None


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", nargs="+", required=True)
    ap.add_argument("--modelle", default=None)
    ap.add_argument("--nur-bericht", action="store_true", help="keine neuen Urteile abfragen")
    a = ap.parse_args()
    lade_env(CODE / ".env")
    items = {i["id"]: i for p in a.items for i in itemmod.lade(p) if i["typ"] == "A3"}
    stichprobe = [s for s in lese_jsonl(ORDNER / "stichprobe.jsonl") if "code" in s and s.get("typ") == "A3"]
    roh = {(e["item_id"], e["modell"]): e for d in sorted(ROH.glob("*.jsonl")) for e in lese_jsonl(d)}
    ziel_ordner = ORDNER / f"panel_{prompts.PROMPT_VERSION}"
    panel = lade_modelle(a.modelle).get("panel") or []

    if not a.nur_bericht:
        for p in panel:
            ziel = ziel_ordner / f"{dateiname(p['name'])}.jsonl"
            erledigt = {u["code"] for u in lese_jsonl(ziel) if urteil_von(u)}
            offen = [s for s in stichprobe if s["code"] not in erledigt]
            print(f"- {p['name']}: {len(offen)} offen")
            for n, s in enumerate(offen, 1):
                item, e = items[s["item_id"]], roh[(s["item_id"], s["kandidat"])]
                r = frage(p, prompts.SYSTEM_URTEIL, prompts.urteil(item, e["antwort"]), aufgabe="urteil")
                daten = json_aus_text(r["antwort"])
                haenge_an(ziel, {"code": s["code"], "item_id": s["item_id"], "kandidat": s["kandidat"],
                                 "panel": p["name"], "prompt_version": prompts.PROMPT_VERSION,
                                 "urteil": daten if isinstance(daten, dict) else None,
                                 "nutzung": r.get("nutzung"), "sekunden": r.get("sekunden"),
                                 "rohtext": None if isinstance(daten, dict) else r["antwort"]})
                print(f"  {n}/{len(offen)} {s['code']}")

    # Urteile laden: neu (dieser Ordner), alt (Pilot-Panel), Mensch (Runde 1 und 2)
    neu, alt = {}, {}
    for d in ziel_ordner.glob("*.jsonl"):
        for u in lese_jsonl(d):
            v = urteil_von(u)
            if v:
                neu.setdefault(u["code"], {})[u["panel"]] = v
    for d in (BEWERTUNGEN / "panel").glob("*.jsonl"):
        for u in lese_jsonl(d):
            v = urteil_von(u)
            if v:
                alt.setdefault((u["item_id"], u["kandidat"]), {})[u["panel"]] = v
    mensch = {}
    for runde in (1, 2):
        dateien = sorted(glob.glob(str(ORDNER / f"kalibrierung_runde{runde}_*.json")))
        mensch[runde] = json.load(open(dateien[-1], encoding="utf-8"))["urteile"] if dateien else {}

    def bea(v, d):
        return (v.get("bea") or {}).get(d) if isinstance(v.get("bea"), dict) else None

    t = [f"# Nachbewertung der Kalibrierung mit Prompt {prompts.PROMPT_VERSION} ({dt.date.today():%d.%m.%Y})", "",
         f"A3-Antworten der Stichprobe: {len(stichprobe)}. Panel-Median über alle Bewerter mit lesbarem Urteil.", "",
         "## BEA-Dimensionen: Übereinstimmung mit dir", "",
         "| Dimension | Vergleich | n | gleiche Einstufung | AC2 |", "| --- | --- | --- | --- | --- |"]
    for d in ("fehler_erkannt", "fehler_lokalisiert", "hilfestellung", "umsetzbarkeit"):
        for name, quelle in (("Panel 0.3", "alt"), (f"Panel {prompts.PROMPT_VERSION}", "neu")):
            for runde in (1, 2):
                x, y = [], []
                for s in stichprobe:
                    m = (mensch[runde].get(s["code"]) or {}).get("bea") or {}
                    if d not in m:
                        continue
                    urteile = (alt.get((s["item_id"], s["kandidat"])) if quelle == "alt" else neu.get(s["code"])) or {}
                    med = _median_kategorie([bea(v, d) for v in urteile.values()])
                    if med is not None:
                        x.append(m[d])
                        y.append(med)
                if x:
                    ue, ac2 = uebereinstimmung(x, y), gwet_ac2(x, y, STUFEN)
                    t.append(f"| {d} | {name} – du Runde {runde} | {len(x)} | {ue:.2f} | "
                             f"{'–' if ac2 is None else f'{ac2:.2f}'} |")
    t += ["", "## Hilfestellung je Bewerter", "", "| Bewerter | Prompt | ja | teilweise | nein |", "| --- | --- | --- | --- | --- |"]
    for p in panel:
        for name, werte in (("0.3", [bea((alt.get((s["item_id"], s["kandidat"])) or {}).get(p["name"], {}), "hilfestellung")
                                      for s in stichprobe]),
                            (prompts.PROMPT_VERSION, [bea((neu.get(s["code"]) or {}).get(p["name"], {}), "hilfestellung")
                                                      for s in stichprobe])):
            c = Counter(w for w in werte if w)
            t.append(f"| {p['name']} | {name} | {c['ja']} | {c['teilweise']} | {c['nein']} |")
    t += ["", "## Rasterstufen A3 (Panel-Median, Mittel über die Stichprobe)", "",
          "Hier ändert sich der Prompt nicht; Unterschiede kommen aus der festen Denkstufe von Claude und der "
          "Zufallsstreuung der Bewerter.", "", "| Kriterium | Panel 0.3 | Panel " + prompts.PROMPT_VERSION + " |", "| --- | --- | --- |"]
    for k in ("fachliche_richtigkeit", "passung", "zielgruppe", "lernfoerderlichkeit"):
        def mittel(quelle):
            w = []
            for s in stichprobe:
                urteile = (alt.get((s["item_id"], s["kandidat"])) if quelle == "alt" else neu.get(s["code"])) or {}
                z = [v[k] for v in urteile.values() if isinstance(v.get(k), (int, float))]
                if z:
                    w.append(statistics.median(z))
            return f"{statistics.mean(w):.2f}" if w else "–"
        t.append(f"| {k} | {mittel('alt')} | {mittel('neu')} |")
    tok = [u.get("nutzung") or {} for d in ziel_ordner.glob("*claude*.jsonl") for u in lese_jsonl(d)]
    if tok:
        ct = [n.get("completion_tokens") or 0 for n in tok]
        t += ["", f"Claude mit fester Denkstufe: im Mittel {statistics.mean(ct):.0f} Ausgabe-Token je Urteil "
                  f"(inkl. Denken), Kosten laut OpenRouter {sum(n.get('cost') or 0 for n in tok):.2f} $."]
    ERGEBNISSE.mkdir(parents=True, exist_ok=True)
    pfad = ERGEBNISSE / f"kalibrierung_nachbewertung_{dt.datetime.now():%Y%m%d-%H%M}.md"
    pfad.write_text("\n".join(t) + "\n", encoding="utf-8")
    print("\n".join(t))
    print(f"\nGespeichert: {pfad.name}")


if __name__ == "__main__":
    main()
