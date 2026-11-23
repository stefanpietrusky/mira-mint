"""Items laden und prüfen.

Aufruf:  python -m mintbench.items <datei.jsonl> [<datei2.jsonl> ...]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

FAECHER = {"Mathematik", "Physik", "Chemie", "Biologie"}
STUFEN = {"erinnern", "verstehen", "anwenden", "analysieren", "bewerten", "erschaffen"}
STATUS = {"entwurf", "geprueft", "beispiel"}
SPLITS = {"oeffentlich", "test"}
SCHWIERIGKEITEN = {"leicht", "schwer", "komplex"}

GEMEINSAM = ["id", "typ", "fach", "klasse", "thema", "quelle", "lizenz", "status", "split"]
JE_TYP = {
    "A1": ["lernziel", "taxonomiestufe", "musterloesung", "pruefkriterien"],
    "A2": ["sachverhalt", "musterloesung", "pruefkriterien"],
    "A3": ["aufgabe", "schuelerantwort", "fehlvorstellung", "quelle_fehlvorstellung",
           "musterloesung", "pruefkriterien"],
    "A4": ["lehrtext", "fehler"],
    "A5": ["lernziel", "taxonomiestufe"],   # dazu entweder aufgabe/passt/begruendung oder aufgaben
}


def lade(pfad: str | Path) -> list[dict]:
    """Liest eine JSONL-Datei. Leere Zeilen werden übersprungen."""
    items = []
    with open(pfad, encoding="utf-8") as f:
        for nr, zeile in enumerate(f, 1):
            if not zeile.strip():
                continue
            try:
                items.append(json.loads(zeile))
            except json.JSONDecodeError as e:
                raise ValueError(f"{pfad}, Zeile {nr}: kein gültiges JSON ({e})") from e
    return items


def pruefe(item: dict) -> list[str]:
    """Gibt eine Liste von Fehlermeldungen zurück (leer = in Ordnung)."""
    fehler = []
    iid = item.get("id", "<ohne id>")
    for feld in GEMEINSAM:
        if feld not in item:
            fehler.append(f"{iid}: Feld '{feld}' fehlt")
    typ = item.get("typ")
    if typ not in JE_TYP:
        fehler.append(f"{iid}: unbekannter Typ '{typ}'")
        return fehler
    for feld in JE_TYP[typ]:
        if feld not in item:
            fehler.append(f"{iid}: Feld '{feld}' fehlt für {typ}")
    if item.get("fach") not in FAECHER:
        fehler.append(f"{iid}: Fach '{item.get('fach')}' nicht in {sorted(FAECHER)}")
    if not isinstance(item.get("klasse"), int) or not 7 <= item.get("klasse", 0) <= 10:
        fehler.append(f"{iid}: Klasse muss eine Zahl von 7 bis 10 sein")
    if item.get("status") not in STATUS:
        fehler.append(f"{iid}: Status '{item.get('status')}' ungültig")
    if item.get("split") not in SPLITS:
        fehler.append(f"{iid}: Split '{item.get('split')}' ungültig")
    if "taxonomiestufe" in item and item["taxonomiestufe"] not in STUFEN:
        fehler.append(f"{iid}: Taxonomiestufe '{item['taxonomiestufe']}' ungültig")
    if "pruefkriterien" in item:
        pk = item["pruefkriterien"]
        if not isinstance(pk, list) or not 2 <= len(pk) <= 6:
            fehler.append(f"{iid}: 'pruefkriterien' braucht 2 bis 6 Einträge")
    if typ == "A3" and isinstance(item.get("musterloesung"), dict):
        for feld in ("diagnose", "rueckmeldung_kern"):
            if feld not in item["musterloesung"]:
                fehler.append(f"{iid}: musterloesung.{feld} fehlt")
    if typ == "A4":
        text = item.get("lehrtext", "")
        for i, f in enumerate(item.get("fehler", [])):
            for feld in ("stelle", "art", "korrektur", "korrektur_stichworte", "beleg"):
                if feld not in f:
                    fehler.append(f"{iid}: fehler[{i}].{feld} fehlt")
            if f.get("stelle") and f["stelle"] not in text:
                fehler.append(f"{iid}: fehler[{i}].stelle steht nicht wörtlich im Lehrtext")
            if f.get("art") not in ("ersetzt", "falsch"):
                fehler.append(f"{iid}: fehler[{i}].art muss 'ersetzt' oder 'falsch' sein")
            if item.get("status") == "geprueft" and not f.get("korrektur_kriterium"):
                fehler.append(f"{iid}: fehler[{i}].korrektur_kriterium fehlt (Pflicht bei status 'geprueft')")
            if not isinstance(f.get("korrektur_stichworte", []), list):
                fehler.append(f"{iid}: fehler[{i}].korrektur_stichworte muss eine Liste sein")
    if "bewertungshinweis" in item and not isinstance(item["bewertungshinweis"], str):
        fehler.append(f"{iid}: 'bewertungshinweis' muss ein Text sein")
    if "schwierigkeit" in item and item["schwierigkeit"] not in SCHWIERIGKEITEN:
        fehler.append(f"{iid}: schwierigkeit '{item['schwierigkeit']}' ungültig")
    if typ == "A4":
        stellen = [f.get("stelle", "") for f in item.get("fehler", [])]
        for i, k in enumerate(item.get("koeder", [])):
            if not isinstance(k, dict) or not k.get("stelle") or not k.get("hinweis"):
                fehler.append(f"{iid}: koeder[{i}] braucht 'stelle' und 'hinweis'")
            elif k["stelle"] not in text:
                fehler.append(f"{iid}: koeder[{i}].stelle steht nicht wörtlich im Lehrtext")
            elif any(k["stelle"] in s or s in k["stelle"] for s in stellen if s):
                fehler.append(f"{iid}: koeder[{i}] überschneidet sich mit einem eingebauten Fehler")
    if typ == "A5":
        if "aufgaben" in item:                      # Auswahlformat: mehrere Aufgaben zu einem Lernziel
            liste = item["aufgaben"]
            if not isinstance(liste, list) or not 3 <= len(liste) <= 5:
                fehler.append(f"{iid}: 'aufgaben' braucht 3 bis 5 Einträge")
                liste = []
            kennungen = [a.get("id") for a in liste if isinstance(a, dict)]
            if len(set(kennungen)) != len(liste):
                fehler.append(f"{iid}: aufgaben brauchen eindeutige 'id'")
            for a in liste:
                for feld in ("id", "text", "passt", "begruendung"):
                    if not isinstance(a, dict) or feld not in a:
                        fehler.append(f"{iid}: aufgaben-Eintrag ohne '{feld}'")
                if isinstance(a, dict) and not isinstance(a.get("passt"), bool):
                    fehler.append(f"{iid}: aufgaben[{a.get('id')}].passt muss true oder false sein")
            if "aufgabe" in item or "passt" in item:
                fehler.append(f"{iid}: entweder 'aufgabe'/'passt' oder 'aufgaben', nicht beides")
        else:
            for feld in ("aufgabe", "passt", "begruendung"):
                if feld not in item:
                    fehler.append(f"{iid}: Feld '{feld}' fehlt für A5")
            if not isinstance(item.get("passt"), bool):
                fehler.append(f"{iid}: 'passt' muss true oder false sein")
    return fehler


def pruefe_datei(pfad: str | Path) -> list[str]:
    items = lade(pfad)
    meldungen = []
    ids = set()
    for item in items:
        meldungen += pruefe(item)
        if item.get("id") in ids:
            meldungen.append(f"{item.get('id')}: id kommt doppelt vor")
        ids.add(item.get("id"))
    return meldungen


def main() -> int:
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    gesamt = 0
    for pfad in sys.argv[1:]:
        meldungen = pruefe_datei(pfad)
        anzahl = len(lade(pfad))
        if meldungen:
            print(f"{pfad}: {len(meldungen)} Problem(e) in {anzahl} Items")
            for m in meldungen:
                print("  -", m)
        else:
            print(f"{pfad}: {anzahl} Items, alles in Ordnung")
        gesamt += len(meldungen)
    return 1 if gesamt else 0


if __name__ == "__main__":
    sys.exit(main())
