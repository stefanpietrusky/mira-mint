"""Antworten aus A1 bis A4 vom Bewerter-Panel bewerten lassen.

Aufruf (im Ordner 03_code):
  python -m mintbench.panel --items ../02_items/A1_lernaufgaben/A1.jsonl ... ../02_items/A4_aktualitaet/A4.jsonl

Jedes Panel-Modell bewertet jede Rohantwort einmal. Einzelurteile landen in
05_bewertungen/panel/<panelmodell>.jsonl. Zusammengefasst wird so:
  A1-A3  Median der Rasterstufen; Prüfkriterien und BEA-Dimensionen per Mehrheit
  A4     je eingebautem Fehler gefunden/korrigiert per Mehrheit; Fehlalarme als Median der
         Anzahl, die die Panel-Modelle als 'fehlalarm' einstufen. 'streng': Text vollständig
         gelöst (alle Fehler gefunden und korrigiert, kein Fehlalarm). Köder (richtige, aber
         verdächtig klingende Aussagen) per Mehrheit als 'gemeldet' gezählt.
Ergebnisse in 06_ergebnisse/:
  panel_items_<zeit>.csv    eine Zeile je Item und Kandidat
  panel_modelle_<zeit>.csv  eine Zeile je Kandidat (Mittelwerte)
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import statistics
from collections import Counter, defaultdict

from . import items as itemmod
from . import prompts
from .common import BEWERTUNGEN, CODE, PANEL, ERGEBNISSE, ROH, dateiname, haenge_an, lade_modelle, lese_jsonl
from .llm import frage, json_aus_text, lade_env

KRITERIEN = ("fachliche_richtigkeit", "passung", "zielgruppe", "lernfoerderlichkeit")
BEA = ("fehler_erkannt", "fehler_lokalisiert", "hilfestellung", "umsetzbarkeit")
GILT = {"A1": ("fachliche_richtigkeit", "passung", "zielgruppe"),
        "A2": ("fachliche_richtigkeit", "zielgruppe", "lernfoerderlichkeit"),
        "A3": KRITERIEN}
TYPEN = ("A1", "A2", "A3", "A4")


def normalisiere(wert):
    """'3' -> 3, 'true'/'false' -> True/False, rekursiv in Listen und Objekten. 'ja'/'teilweise' bleiben Text."""
    if isinstance(wert, dict):
        return {k: normalisiere(v) for k, v in wert.items()}
    if isinstance(wert, list):
        return [normalisiere(v) for v in wert]
    if isinstance(wert, str):
        w = wert.strip().lower()
        if w in ("true", "wahr"):
            return True
        if w in ("false", "falsch"):
            return False
        if w.isdigit():
            return int(w)
    return wert


def urteil_von(eintrag: dict):
    """Gespeichertes Urteil, notfalls aus dem Rohtext nachgeparst, normalisiert."""
    daten = eintrag.get("urteil")
    if not isinstance(daten, dict) and eintrag.get("rohtext"):
        daten = json_aus_text(eintrag["rohtext"])
    return normalisiere(daten) if isinstance(daten, dict) else None


def bewerten(items: dict, panel: list[dict]) -> None:
    roh = [e for d in sorted(ROH.glob("*.jsonl")) for e in lese_jsonl(d) if e["item_id"] in items]
    for p in panel:
        ziel = PANEL / f"{dateiname(p['name'])}.jsonl"
        erledigt = {(u["item_id"], u["kandidat"]) for u in lese_jsonl(ziel) if urteil_von(u)}
        offen = [e for e in roh if (e["item_id"], e["modell"]) not in erledigt]
        print(f"- Panel {p['name']}: {len(offen)} offen")
        for n, e in enumerate(offen, 1):
            item = items[e["item_id"]]
            if item["typ"] == "A4":
                prompt, art = prompts.urteil_a4(item, e["antwort"]), "urteil_a4"
            else:
                prompt, art = prompts.urteil(item, e["antwort"]), "urteil"
            r = frage(p, prompts.SYSTEM_URTEIL, prompt, aufgabe=art)
            daten = json_aus_text(r["antwort"])
            haenge_an(ziel, {"item_id": e["item_id"], "kandidat": e["modell"], "panel": p["name"],
                             "panel_id": p["id"], "prompt_version": prompts.PROMPT_VERSION,
                             "urteil": daten if isinstance(daten, dict) else None,
                             "nutzung": r.get("nutzung"), "sekunden": r.get("sekunden"),
                             "rohtext": None if isinstance(daten, dict) else r["antwort"]})
            print(f"  {n}/{len(offen)} {e['item_id']} / {e['modell']}")


def _mehrheit(stimmen: list) -> bool:
    return sum(bool(s) for s in stimmen) > len(stimmen) / 2


def _zeile_a1_a3(item: dict, liste: list[dict]) -> dict:
    typ = item["typ"]
    z = {}
    for k in KRITERIEN:
        werte = [u[k] for u in liste if isinstance(u.get(k), (int, float))]
        z[k] = statistics.median(werte) if werte and k in GILT[typ] else ""
    anzahl_pk = len(item["pruefkriterien"])
    erfuellt = 0
    for i in range(anzahl_pk):
        stimmen = [u["pruefkriterien"][i] for u in liste
                   if isinstance(u.get("pruefkriterien"), list) and len(u["pruefkriterien"]) > i]
        erfuellt += bool(stimmen) and _mehrheit(stimmen)
    z["pruefkriterien_erfuellt"] = round(erfuellt / anzahl_pk, 3)
    for d in BEA:
        stimmen = [u["bea"][d] for u in liste if isinstance(u.get("bea"), dict) and d in u["bea"]]
        z[f"bea_{d}"] = Counter(stimmen).most_common(1)[0][0] if stimmen and typ == "A3" else ""
    return z


def _a4_lesbar(antwort: str) -> bool:
    daten = json_aus_text(antwort or "")
    return isinstance(daten, dict) and isinstance(daten.get("fehler"), list)


def _zeile_a4(item: dict, liste: list[dict], lesbar: bool = True) -> dict:
    gold = len(item["fehler"])
    gefunden = korrigiert = 0
    for nr in range(1, gold + 1):
        g_st, k_st = [], []
        for u in liste:
            for f in u.get("eingebaute_fehler") or []:
                if isinstance(f, dict) and f.get("nr") == nr:
                    g_st.append(f.get("gefunden") is True)
                    k_st.append(f.get("gefunden") is True and f.get("korrigiert") is True)
        gefunden += bool(g_st) and _mehrheit(g_st)
        korrigiert += bool(k_st) and _mehrheit(k_st)
    fehlalarme = statistics.median(
        [sum(1 for m in (u.get("weitere_meldungen") or [])
             if isinstance(m, dict) and m.get("einstufung") == "fehlalarm") for u in liste])
    koeder = len(item.get("koeder") or [])
    koeder_gemeldet = 0
    for nr in range(1, koeder + 1):
        st = [k.get("als_fehler_gemeldet") is True for u in liste for k in (u.get("koeder") or [])
              if isinstance(k, dict) and k.get("nr") == nr]
        koeder_gemeldet += bool(st) and _mehrheit(st)
    if not lesbar:                      # leere/abgeschnittene/kein JSON: nichts gilt als gefunden
        gefunden = korrigiert = 0
    geloest = int(lesbar and gefunden == gold and korrigiert == gold and fehlalarme == 0)
    return {"a4_eingebaut": gold, "a4_gefunden": gefunden, "a4_korrigiert": korrigiert,
            "a4_fehlalarme": fehlalarme, "a4_kontrolltext": int(gold == 0), "a4_lesbar": int(lesbar),
            "a4_geloest": geloest, "a4_koeder": koeder, "a4_koeder_gemeldet": koeder_gemeldet}


def zusammenfassen(items: dict, ohne=None) -> list[dict]:
    """ohne: optionale Funktion (panel, kandidat) -> True, wenn dieses Urteil ausgelassen werden soll
    (z. B. Bewerter der eigenen Modellfamilie für die Sensitivitätsrechnung)."""
    urteile = defaultdict(list)
    roh = {(e["item_id"], e["modell"]): e for d in sorted(ROH.glob("*.jsonl")) for e in lese_jsonl(d)}
    letzte = {}
    for d in sorted((PANEL).glob("*.jsonl")):
        for u in lese_jsonl(d):
            v = urteil_von(u)
            if u["item_id"] in items and v and not (ohne and ohne(u["panel"], u["kandidat"])):
                letzte[(u["panel"], u["item_id"], u["kandidat"])] = v     # je Panel-Modell nur ein Urteil
    for (_, iid, kand), v in letzte.items():
        urteile[(iid, kand)].append(v)
    zeilen = []
    for (iid, kand), liste in sorted(urteile.items()):
        item = items[iid]
        e = roh.get((iid, kand), {})
        z = {"item_id": iid, "typ": item["typ"], "status": item["status"], "split": item["split"],
             "schwierigkeit": item.get("schwierigkeit", ""),
             "kandidat": kand, "anzahl_urteile": len(liste), "abgeschnitten": int(bool(e.get("abgeschnitten")))}
        z.update(_zeile_a4(item, liste, _a4_lesbar(e.get("antwort", ""))) if item["typ"] == "A4"
                 else _zeile_a1_a3(item, liste))
        zeilen.append(z)
    return zeilen


def je_modell(zeilen: list[dict]) -> list[dict]:
    gruppen = defaultdict(list)
    for z in zeilen:
        gruppen[z["kandidat"]].append(z)
    ergebnis = []
    for kand, zs in sorted(gruppen.items()):
        e = {"kandidat": kand}
        for typ in ("A1", "A2", "A3"):
            t = [z for z in zs if z["typ"] == typ]
            if not t:
                continue
            for k in GILT[typ]:
                werte = [z[k] for z in t if z[k] != ""]
                e[f"{typ}_{k}"] = round(statistics.mean(werte), 2) if werte else ""
            e[f"{typ}_pruefkriterien"] = round(statistics.mean(z["pruefkriterien_erfuellt"] for z in t), 3)
        for stufe, a4 in (("", [z for z in zs if z["typ"] == "A4"]),
                          ("_leicht", [z for z in zs if z["typ"] == "A4" and z["schwierigkeit"] == "leicht"]),
                          ("_schwer", [z for z in zs if z["typ"] == "A4" and z["schwierigkeit"] == "schwer"]),
                          ("_komplex", [z for z in zs if z["typ"] == "A4" and z["schwierigkeit"] == "komplex"])):
            if not a4:
                continue
            gold = sum(z["a4_eingebaut"] for z in a4)
            kontrolle = [z for z in a4 if z["a4_kontrolltext"]]
            e[f"A4{stufe}_gefunden"] = round(sum(z["a4_gefunden"] for z in a4) / gold, 3) if gold else ""
            e[f"A4{stufe}_korrigiert"] = round(sum(z["a4_korrigiert"] for z in a4) / gold, 3) if gold else ""
            e[f"A4{stufe}_fehlalarme_je_text"] = round(statistics.mean(z["a4_fehlalarme"] for z in a4), 3)
            e[f"A4{stufe}_kontrolle_ok"] = (round(sum(z["a4_fehlalarme"] == 0 and z["a4_lesbar"] for z in kontrolle)
                                                  / len(kontrolle), 3) if kontrolle else "")
            e[f"A4{stufe}_unlesbar"] = sum(1 - z["a4_lesbar"] for z in a4)
            e[f"A4{stufe}_streng"] = round(statistics.mean(z["a4_geloest"] for z in a4), 3)
            koeder = sum(z["a4_koeder"] for z in a4)
            if koeder:
                e[f"A4{stufe}_koeder_gemeldet"] = round(sum(z["a4_koeder_gemeldet"] for z in a4) / koeder, 3)
        e["abgeschnitten"] = sum(z["abgeschnitten"] for z in zs)
        ergebnis.append(e)
    return ergebnis


def _schreibe(pfad, zeilen: list[dict]) -> None:
    spalten = list(dict.fromkeys(k for z in zeilen for k in z))
    with open(pfad, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=spalten, delimiter=";", restval="")
        w.writeheader()
        w.writerows(zeilen)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--items", nargs="+", required=True)
    ap.add_argument("--modelle", default=None)
    ap.add_argument("--nur-zusammenfassen", action="store_true", help="keine neuen Urteile abfragen")
    ap.add_argument("--nur-geprueft", action="store_true", help="nur Items mit status 'geprueft' auswerten")
    args = ap.parse_args()

    lade_env(CODE / ".env")
    items = {i["id"]: i for p in args.items for i in itemmod.lade(p)
             if i["typ"] in TYPEN and (not args.nur_geprueft or i["status"] == "geprueft")}
    if not args.nur_zusammenfassen:
        panel = lade_modelle(args.modelle).get("panel") or []
        if len(panel) < 3:
            print("Hinweis: Das Panel sollte drei Modelle aus verschiedenen Familien haben.")
        bewerten(items, panel)
    zeilen = zusammenfassen(items)
    if not zeilen:
        raise SystemExit("Keine Urteile vorhanden.")
    ERGEBNISSE.mkdir(parents=True, exist_ok=True)
    stempel = f"{dt.datetime.now():%Y%m%d-%H%M}"
    _schreibe(ERGEBNISSE / f"panel_items_{stempel}.csv", zeilen)
    _schreibe(ERGEBNISSE / f"panel_modelle_{stempel}.csv", je_modell(zeilen))
    print(f"{len(zeilen)} Antworten zusammengefasst: 06_ergebnisse/panel_items_{stempel}.csv "
          f"und panel_modelle_{stempel}.csv")


if __name__ == "__main__":
    main()
