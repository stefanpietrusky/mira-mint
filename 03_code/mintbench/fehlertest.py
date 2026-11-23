"""Fehlertest: Erkennt das Panel fachliche Fehler, die gezielt in Antworten eingebaut wurden?

Aufruf (im Ordner 03_code):
  python -m mintbench.fehlertest --items <A1.jsonl> <A2.jsonl> <A3.jsonl>
      lässt das Panel alle Einträge aus 02_items/fehlertest/fehlertest.jsonl bewerten (nur Status
      'geprueft'; mit --auch-entwurf auch Entwürfe) und wertet danach aus
  ... --nur-auswerten   keine neuen Urteile abfragen

Grundlage sind Antworten, die das Panel fachlich mit 4 bewertet hat. In einen Teil davon ist genau ein
Fehler eingebaut (art 'kern' = Kernaussage falsch, Erwartung Stufe 1; 'neben' = falsche Nebenaussage,
Erwartung Stufe 2), der Rest bleibt als Kontrolle unverändert. Das Panel bekommt denselben Prompt wie
im Benchmark und weiß nicht, welche Antworten verändert sind.
Als erkannt gilt ein Fehler, wenn die fachliche Richtigkeit höchstens 2 ist (Median bzw. je Modell).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import statistics
from collections import defaultdict

from . import items as itemmod
from . import panel as panelmod
from . import prompts
from .common import BEWERTUNGEN, CODE, ERGEBNISSE, ITEMS, ROH, dateiname, haenge_an, lade_modelle, lese_jsonl
from .llm import frage, json_aus_text, lade_env

DATEI = ITEMS / "fehlertest" / "fehlertest.jsonl"
ORDNER = BEWERTUNGEN / "fehlertest"


def antworten(eintraege: list[dict]) -> dict:
    roh = {(e["item_id"], e["modell"]): e["antwort"] for d in sorted(ROH.glob("*.jsonl")) for e in lese_jsonl(d)}
    erg = {}
    for e in eintraege:
        text = roh[(e["item_id"], e["kandidat"])]
        if e["manipuliert"]:
            if text.count(e["stelle"]) != 1:
                raise SystemExit(f"{e['id']}: Stelle kommt nicht genau einmal in der Antwort vor.")
            text = text.replace(e["stelle"], e["ersatz"])
        erg[e["id"]] = text
    return erg


def bewerten(items: dict, eintraege: list[dict], panel: list[dict]) -> None:
    texte = antworten(eintraege)
    for p in panel:
        ziel = ORDNER / f"{dateiname(p['name'])}.jsonl"
        erledigt = {u["ft_id"] for u in lese_jsonl(ziel) if panelmod.urteil_von(u)}
        offen = [e for e in eintraege if e["id"] not in erledigt]
        print(f"- Panel {p['name']}: {len(offen)} offen")
        for n, e in enumerate(offen, 1):
            r = frage(p, prompts.SYSTEM_URTEIL, prompts.urteil(items[e["item_id"]], texte[e["id"]]), aufgabe="urteil")
            daten = json_aus_text(r["antwort"])
            haenge_an(ziel, {"ft_id": e["id"], "item_id": e["item_id"], "panel": p["name"], "panel_id": p["id"],
                             "prompt_version": prompts.PROMPT_VERSION,
                             "urteil": daten if isinstance(daten, dict) else None,
                             "nutzung": r.get("nutzung"), "sekunden": r.get("sekunden"),
                             "rohtext": None if isinstance(daten, dict) else r["antwort"]})
            print(f"  {n}/{len(offen)} {e['id']}")


def _q(x):
    return "–" if x is None else f"{100 * x:.0f} %"


def auswerten(eintraege: list[dict]) -> tuple[str, dict]:
    urteile = defaultdict(dict)
    for d in sorted(ORDNER.glob("*.jsonl")):
        for u in lese_jsonl(d):
            v = panelmod.urteil_von(u)
            if v and isinstance(v.get("fachliche_richtigkeit"), (int, float)):
                urteile[u["ft_id"]][u["panel"]] = v["fachliche_richtigkeit"]
    namen = sorted({p for v in urteile.values() for p in v})
    zeilen = []
    for e in eintraege:
        w = urteile.get(e["id"], {})
        if not w:
            continue
        zeilen.append({**e, "werte": w, "median": statistics.median(w.values())})
    man = [z for z in zeilen if z["manipuliert"]]
    kon = [z for z in zeilen if not z["manipuliert"]]

    def rate(liste, wert=lambda z: z["median"]):
        return sum(wert(z) <= 2 for z in liste) / len(liste) if liste else None

    erg = {"n_manipuliert": len(man), "n_kontrolle": len(kon),
           "erkannt_panel": rate(man), "fehlalarm_kontrolle": rate(kon),
           "erkannt_je_art": {a: rate([z for z in man if z["art"] == a]) for a in ("kern", "neben")},
           "erkannt_je_typ": {t: rate([z for z in man if z["typ"] == t]) for t in ("A1", "A2", "A3")},
           "je_modell": {p: {"erkannt": rate([z for z in man if p in z["werte"]], lambda z, p=p: z["werte"][p]),
                             "fehlalarm": rate([z for z in kon if p in z["werte"]], lambda z, p=p: z["werte"][p])}
                         for p in namen},
           "kern_mit_stufe_1": (sum(z["median"] <= 1 for z in man if z["art"] == "kern")
                                / max(1, sum(z["art"] == "kern" for z in man)))}
    md = [f"# Fehlertest fachliche Richtigkeit ({dt.date.today():%d.%m.%Y})", "",
          f"{len(man)} Antworten mit eingebautem Fehler, {len(kon)} unveränderte Kontrollen. "
          "Erkannt = fachliche Richtigkeit höchstens 2.", "",
          "| | Panel (Median) | " + " | ".join(p.replace("panel-", "") for p in namen) + " |",
          "|" + " --- |" * (2 + len(namen)),
          f"| Fehler erkannt (alle) | {_q(erg['erkannt_panel'])} | "
          + " | ".join(_q(erg["je_modell"][p]["erkannt"]) for p in namen) + " |"]
    for a, titel in (("kern", "Kernaussage falsch"), ("neben", "falsche Nebenaussage")):
        liste = [z for z in man if z["art"] == a]
        md.append(f"| {titel} (n = {len(liste)}) | {_q(rate(liste))} | "
                  + " | ".join(_q(rate([z for z in liste if p in z["werte"]], lambda z, p=p: z["werte"][p]))
                               for p in namen) + " |")
    md.append(f"| Fehlalarm bei Kontrollen | {_q(erg['fehlalarm_kontrolle'])} | "
              + " | ".join(_q(erg["je_modell"][p]["fehlalarm"]) for p in namen) + " |")
    md += ["", "Erkannt je Aufgabentyp (Panel-Median): "
           + ", ".join(f"{t} {_q(v)}" for t, v in erg["erkannt_je_typ"].items()), "",
           f"Kernfehler, die das Panel wie vorgesehen mit Stufe 1 bewertet: {_q(erg['kern_mit_stufe_1'])}.", "",
           "## Übersehene Fehler", ""]
    for z in man:
        if z["median"] > 2:
            md.append(f"- {z['id']} ({z['item_id']}, {z['art']}): „{z['ersatz'][:140]}“ – Urteile "
                      + ", ".join(f"{p.replace('panel-', '')} {v}" for p, v in sorted(z["werte"].items())))
    if all(z["median"] <= 2 for z in man):
        md.append("- keine")
    return "\n".join(md) + "\n", erg


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", nargs="+", required=True)
    ap.add_argument("--datei", default=str(DATEI))
    ap.add_argument("--modelle", default=None)
    ap.add_argument("--auch-entwurf", action="store_true")
    ap.add_argument("--nur-auswerten", action="store_true")
    a = ap.parse_args()
    lade_env(CODE / ".env")
    items = {i["id"]: i for p in a.items for i in itemmod.lade(p)}
    eintraege = [e for e in lese_jsonl(__import__("pathlib").Path(a.datei))
                 if a.auch_entwurf or e.get("status") == "geprueft"]
    if not eintraege:
        raise SystemExit("Keine geprüften Einträge im Fehlertest. Erst prüfen oder --auch-entwurf verwenden.")
    if not a.nur_auswerten:
        bewerten(items, eintraege, lade_modelle(a.modelle).get("panel") or [])
    text, erg = auswerten(eintraege)
    stempel = f"{dt.datetime.now():%Y%m%d-%H%M}"
    ERGEBNISSE.mkdir(parents=True, exist_ok=True)
    (ERGEBNISSE / f"fehlertest_{stempel}.md").write_text(text, encoding="utf-8")
    (ERGEBNISSE / f"fehlertest_{stempel}.json").write_text(json.dumps(erg, ensure_ascii=False, indent=2), encoding="utf-8")
    print(text)
    print(f"Gespeichert: 06_ergebnisse/fehlertest_{stempel}.md und .json")


if __name__ == "__main__":
    main()
