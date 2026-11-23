"""Erzeugt eine Leseansicht (eine HTML-Datei) für Items, Modellantworten und Panel-Urteile.

Die Rohdaten bleiben unverändert; die Ansicht stellt Markdown und LaTeX im Browser dar (Bibliotheken aus
dem Netz, ohne Internet erscheint der Rohtext). Aufruf im Ordner 03_code:
  set MINTBENCH_LAUF=hauptlauf
  python -m mintbench.leseansicht --items ../02_items/A1_lernaufgaben/A1.jsonl ... --ziel ../leseansicht.html
Nur die übergebenen Items gehen in die Ansicht ein.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from . import items as itemmod
from .common import ERGEBNISSE, PANEL, ROH, lese_jsonl
from .panel import urteil_von

MAX_ZEICHEN = 30000
ITEMFELDER = ("id", "typ", "fach", "klasse", "thema", "lernziel", "taxonomiestufe", "sachverhalt", "aufgabe",
              "schuelerantwort", "fehlvorstellung", "lehrtext", "schwierigkeit", "musterloesung", "pruefkriterien",
              "fehler", "koeder", "aufgaben", "passt", "begruendung")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", nargs="+", required=True)
    ap.add_argument("--ziel", required=True)
    a = ap.parse_args()
    items = {i["id"]: {k: i[k] for k in ITEMFELDER if k in i} for p in a.items for i in itemmod.lade(p)}
    for i in items.values():
        for f in i.get("fehler") or []:
            for k in ("korrektur_stichworte", "beleg"):
                f.pop(k, None)
    antworten, abgeschnitten = {}, {}
    for d in sorted(ROH.glob("*.jsonl")):
        for e in lese_jsonl(d):
            if e["item_id"] in items:
                t = e.get("antwort") or ""
                if len(t) > MAX_ZEICHEN:
                    t = t[:MAX_ZEICHEN] + "\n\n[... in der Leseansicht gekürzt; vollständiger Text in 04_rohantworten]"
                antworten.setdefault(e["item_id"], {})[e["modell"]] = t
                if e.get("abgeschnitten"):
                    abgeschnitten.setdefault(e["item_id"], []).append(e["modell"])
    urteile = {}
    for d in sorted(PANEL.glob("*.jsonl")):
        for u in lese_jsonl(d):
            v = urteil_von(u)
            if u["item_id"] in items and v:
                urteile.setdefault(u["item_id"], {}).setdefault(u["kandidat"], {})[u["panel"].removeprefix("panel-")] = v
    zusammen = {}
    dateien = sorted(ERGEBNISSE.glob("panel_items_*.csv"))
    if dateien:
        for z in csv.DictReader(open(dateien[-1], encoding="utf-8"), delimiter=";"):
            if z["item_id"] in items:
                zusammen.setdefault(z["item_id"], {})[z["kandidat"]] = {k: v for k, v in z.items() if v != "" and k not in
                                                                       ("item_id", "typ", "status", "split", "schwierigkeit", "kandidat")}
    daten = {"items": items, "antworten": antworten, "urteile": urteile, "zusammen": zusammen,
             "abgeschnitten": abgeschnitten,
             "modelle": sorted({m for x in antworten.values() for m in x})}
    json_text = json.dumps(daten, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    vorlage = (Path(__file__).parent / "leseansicht_vorlage.html").read_text(encoding="utf-8")
    Path(a.ziel).write_text(vorlage.replace("__DATEN__", json_text), encoding="utf-8")
    print(f"Geschrieben: {a.ziel} ({len(items)} Items, {Path(a.ziel).stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
