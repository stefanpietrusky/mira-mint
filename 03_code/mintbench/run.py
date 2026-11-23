"""Modelle auf Items antworten lassen und Rohantworten speichern.

Beispiele (im Ordner 03_code ausführen):
  python -m mintbench.run --items ../02_items/A4_aktualitaet/A4.jsonl
  python -m mintbench.run --items ../02_items/beispiele.jsonl --mit-beispielen --nur dummy

Bereits vorhandene Antworten werden übersprungen, ein abgebrochener Lauf kann also einfach
neu gestartet werden. Ergebnis: 04_rohantworten/<modell>.jsonl
"""
from __future__ import annotations

import argparse
import datetime as dt
import json

from . import items as itemmod
from . import prompts
from .common import ROH, CODE, dateiname, haenge_an, lade_modelle, lese_jsonl
from .llm import MAX_TOKENS, frage, lade_env


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", nargs="+", required=True, help="eine oder mehrere JSONL-Dateien")
    ap.add_argument("--modelle", default=None, help="Konfiguration, Standard: config/modelle.yaml")
    ap.add_argument("--nur", nargs="*", default=None, help="nur diese Modellnamen")
    ap.add_argument("--mit-beispielen", action="store_true", help="auch Items mit status 'beispiel'")
    ap.add_argument("--split", choices=["oeffentlich", "test", "alle"], default="alle")
    ap.add_argument("--nur-geprueft", action="store_true", help="nur Items mit status 'geprueft'")
    args = ap.parse_args()

    lade_env(CODE / ".env")
    cfg = lade_modelle(args.modelle)
    modelle = [m for m in cfg["kandidaten"] if not args.nur or m["name"] in args.nur]
    if not modelle:
        raise SystemExit("Keine passenden Modelle in der Konfiguration.")

    alle = []
    for pfad in args.items:
        meldungen = itemmod.pruefe_datei(pfad)
        if meldungen:
            raise SystemExit(f"{pfad} hat Fehler, bitte zuerst prüfen:\n" + "\n".join(meldungen))
        alle += itemmod.lade(pfad)
    alle = [i for i in alle
            if (args.mit_beispielen or i["status"] != "beispiel")
            and (args.split == "alle" or i["split"] == args.split)
            and (not args.nur_geprueft or i["status"] == "geprueft")]
    print(f"{len(alle)} Items, {len(modelle)} Modelle")

    for m in modelle:
        ziel = ROH / f"{dateiname(m['name'])}.jsonl"
        grenze = m.get("max_tokens", MAX_TOKENS)
        vorhanden = lese_jsonl(ziel)
        behalten = [e for e in vorhanden
                    if ((e.get("nutzung") or {}).get("completion_tokens") or 0) <= grenze]
        if len(behalten) < len(vorhanden):
            print(f"  {len(vorhanden) - len(behalten)} Antwort(en) über der Token-Grenze entfernt, werden neu abgefragt")
            with open(ziel, "w", encoding="utf-8") as f:
                for e in behalten:
                    f.write(json.dumps(e, ensure_ascii=False) + "\n")
        erledigt = {e["item_id"] for e in behalten}
        offen = [i for i in alle if i["id"] not in erledigt]
        print(f"- {m['name']}: {len(offen)} offen, {len(erledigt)} schon vorhanden")
        for n, item in enumerate(offen, 1):
            r = frage(m, prompts.SYSTEM_AUFGABE, prompts.aufgabe(item), aufgabe=item["typ"])
            haenge_an(ziel, {
                "item_id": item["id"], "typ": item["typ"], "modell": m["name"], "modell_id": m["id"],
                "anbieter": m["anbieter"], "prompt_version": prompts.PROMPT_VERSION,
                "zeitpunkt": dt.datetime.now().isoformat(timespec="seconds"), **r,
            })
            hinweis = "  ABGESCHNITTEN (Token-Grenze erreicht)" if r.get("abgeschnitten") else ""
            print(f"  {n}/{len(offen)} {item['id']} ({r['sekunden']} s){hinweis}")


if __name__ == "__main__":
    main()
