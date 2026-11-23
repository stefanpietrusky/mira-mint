"""Automatische Auswertung von A5 (Passung) und Stichwort-Vorprüfung von A4 (Aktualität).

Aufruf (im Ordner 03_code):
  python -m mintbench.auswertung --items ../02_items/A4_aktualitaet/A4.jsonl ../02_items/A5_passung/A5.jsonl

A5 wird hier vollständig ausgewertet (im Auswahlformat zählt jede Aufgabe einzeln):
  A5_genauigkeit      Anteil richtiger passt/passt-nicht-Urteile
  A5_f1_unpassend     F1-Wert für das Erkennen unpassender Aufgaben
  A5_streng           Anteil der Items, bei denen alle Urteile stimmen

A4 wird hier nur VORGEPRÜFT (Spalten mit 'vor'). Ob eine Korrektur inhaltlich stimmt und ob
eine zusätzliche Meldung ein echter Fehlalarm oder eine zulässige Präzisierung ist, entscheidet
das Panel anhand von korrektur_kriterium und bewertungshinweis (python -m mintbench.panel).
Die Stichworte sind nur Suchhilfen: Ein Treffer beweist keine richtige Korrektur, ein
fehlender Treffer keine falsche. Die Vorprüfung dient als Plausibilitätskontrolle für das Panel.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import unicodedata
from difflib import SequenceMatcher

from . import items as itemmod
from .common import ERGEBNISSE, ROH, lese_jsonl
from .llm import json_aus_text


def norm(s: str) -> str:
    """Vereinheitlicht Unicode, Groß-/Kleinschreibung, Malzeichen, Minuszeichen und Leerraum."""
    s = unicodedata.normalize("NFKC", s or "").lower()
    s = s.replace("−", "-").replace("–", "-")
    s = re.sub(r"\s*[·⋅×*]\s*", "*", s)
    return " ".join(s.split())


def stellen_passen(gold: str, vorhersage: str, schwelle: float = 0.5) -> bool:
    """True, wenn sich beide Ausschnitte zu mindestens 'schwelle' des kürzeren überlappen."""
    a, b = norm(gold), norm(vorhersage)
    if not a or not b:
        return False
    m = SequenceMatcher(None, a, b).find_longest_match(0, len(a), 0, len(b))
    return m.size / min(len(a), len(b)) >= schwelle


def stichwort_treffer(fehler: dict, korrektur: str) -> bool:
    """Jede Liste ist eine UND-Verknüpfung, 'A|B' innerhalb eines Eintrags eine ODER-Gruppe."""
    text = norm(korrektur)
    return all(any(norm(alt) in text for alt in w.split("|")) for w in fehler.get("korrektur_stichworte", []))


def gemeldete_fehler(antwort: str) -> tuple[list[dict], bool]:
    daten = json_aus_text(antwort)
    liste = daten.get("fehler", []) if isinstance(daten, dict) else []
    return [g for g in liste if isinstance(g, dict) and g.get("stelle")], daten is not None


def zuordnen(gold: list[dict], gemeldet: list[dict]) -> dict[int, int]:
    """Ordnet jedem eingebauten Fehler höchstens eine Meldung zu: {gold_index: meldung_index}."""
    zuordnung, belegt = {}, set()
    for i, f in enumerate(gold):
        for j, g in enumerate(gemeldet):
            if j not in belegt and stellen_passen(f["stelle"], g["stelle"]):
                zuordnung[i] = j
                belegt.add(j)
                break
    return zuordnung


def vorpruefung_a4(item: dict, antwort: str) -> dict:
    gemeldet, lesbar = gemeldete_fehler(antwort)
    gold = item["fehler"]
    z = zuordnen(gold, gemeldet)
    treffer = sum(stichwort_treffer(gold[i], gemeldet[j].get("korrektur", "")) for i, j in z.items())
    return {"gold": len(gold), "gefunden": len(z), "stichwort": treffer,
            "weitere": len(gemeldet) - len(z), "kontrolltext": not gold, "lesbar": lesbar}


def _bool(w):
    if isinstance(w, str) and w.strip().lower() in ("true", "false"):
        return w.strip().lower() == "true"
    return w if isinstance(w, bool) else None


def bewerte_a5(item: dict, antwort: str) -> dict:
    """Liefert je Aufgabe ein Paar (soll, ist). Einzelformat: ein Paar; Auswahlformat: eines je Aufgabe."""
    daten = json_aus_text(antwort)
    urteil = daten.get("passt") if isinstance(daten, dict) else None
    if "aufgaben" not in item:
        ist = _bool(urteil)
        return {"paare": [(item["passt"], ist)], "lesbar": ist is not None}
    urteil = urteil if isinstance(urteil, dict) else {}
    paare = [(a["passt"], _bool(urteil.get(a["id"]))) for a in item["aufgaben"]]
    return {"paare": paare, "lesbar": any(i is not None for _, i in paare)}


def kennzahlen(zeilen_a4: list[dict], zeilen_a5: list[dict]) -> dict:
    k = {}
    if zeilen_a4:
        gold = sum(z["gold"] for z in zeilen_a4)
        kontrolle = [z for z in zeilen_a4 if z["kontrolltext"]]
        k["A4_texte"] = len(zeilen_a4)
        k["A4_vor_gefunden"] = round(sum(z["gefunden"] for z in zeilen_a4) / gold, 3) if gold else None
        k["A4_vor_stichwort"] = round(sum(z["stichwort"] for z in zeilen_a4) / gold, 3) if gold else None
        k["A4_vor_weitere_je_text"] = round(sum(z["weitere"] for z in zeilen_a4) / len(zeilen_a4), 3)
        k["A4_vor_kontrolle_leer"] = (round(sum(z["weitere"] == 0 and z["lesbar"] for z in kontrolle) / len(kontrolle), 3)
                                      if kontrolle else None)
        k["A4_unlesbar"] = sum(not z["lesbar"] for z in zeilen_a4)
    if zeilen_a5:
        paare = [p for z in zeilen_a5 for p in z["paare"]]
        k["A5_items"] = len(zeilen_a5)
        k["A5_genauigkeit"] = round(sum(s == i for s, i in paare) / len(paare), 3)
        tp = sum(s is False and i is False for s, i in paare)
        fp = sum(s is True and i is False for s, i in paare)
        fn = sum(s is False and i is not False for s, i in paare)
        k["A5_f1_unpassend"] = round(2 * tp / (2 * tp + fp + fn), 3) if tp + fp + fn else None
        k["A5_unlesbar"] = sum(not z["lesbar"] for z in zeilen_a5)
        k["A5_streng"] = round(sum(all(s == i for s, i in z["paare"]) for z in zeilen_a5) / len(zeilen_a5), 3)
    return k


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", nargs="+", required=True)
    args = ap.parse_args()

    items = {}
    for pfad in args.items:
        for i in itemmod.lade(pfad):
            if i["typ"] in ("A4", "A5"):
                items[i["id"]] = i

    ergebnisse = {}
    for datei in sorted(ROH.glob("*.jsonl")):
        a4, a5 = [], []
        for e in lese_jsonl(datei):
            item = items.get(e["item_id"])
            if not item:
                continue
            stufe = item.get("schwierigkeit", "")
            if item["typ"] == "A4":
                a4.append((stufe, vorpruefung_a4(item, e["antwort"])))
            else:
                a5.append((stufe, bewerte_a5(item, e["antwort"])))
        if a4 or a5:
            k = kennzahlen([z for _, z in a4], [z for _, z in a5])
            for stufe in ("leicht", "schwer", "komplex"):
                teil = kennzahlen([z for s, z in a4 if s == stufe], [z for s, z in a5 if s == stufe])
                k.update({f"{n}_{stufe}": v for n, v in teil.items()})
            ergebnisse[datei.stem] = k

    if not ergebnisse:
        raise SystemExit("Keine passenden Rohantworten gefunden.")
    ERGEBNISSE.mkdir(parents=True, exist_ok=True)
    stempel = dt.datetime.now().strftime("%Y%m%d-%H%M")
    (ERGEBNISSE / f"auto_{stempel}.json").write_text(
        json.dumps(ergebnisse, ensure_ascii=False, indent=2), encoding="utf-8")
    spalten = sorted({k for v in ergebnisse.values() for k in v})
    with open(ERGEBNISSE / f"auto_{stempel}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["modell"] + spalten)
        for modell, k in ergebnisse.items():
            w.writerow([modell] + [k.get(s, "") for s in spalten])
    for modell, k in ergebnisse.items():
        print(modell, k)
    print(f"Gespeichert: 06_ergebnisse/auto_{stempel}.json und .csv")
    if any("A4_texte" in k for k in ergebnisse.values()):
        print("Hinweis: A4-Werte sind nur eine Stichwort-Vorprüfung. Maßgeblich ist mintbench.panel.")


if __name__ == "__main__":
    main()
