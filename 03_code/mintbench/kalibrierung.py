"""Kalibrierung des Panels an deinen eigenen Urteilen (Phase 4).

Aufruf (im Ordner 03_code):
  python -m mintbench.kalibrierung ziehen --items <A1.jsonl> <A2.jsonl> <A3.jsonl>
      zieht die Stichprobe (Standard 100 Antworten aus A1 bis A3, geschichtet nach Typ und Modell)
      und erzeugt das Formular für Runde 1
  python -m mintbench.kalibrierung wiederholung --items ...
      erzeugt das Formular für Runde 2 (40 der Antworten, neu gemischt), frühestens 21 Tage nach Runde 1
  python -m mintbench.kalibrierung auswerten --items ... [--runde1 <datei.json>] [--runde2 <datei.json>]
      vergleicht deine Urteile mit dem Panel und mit dir selbst; ohne Angabe werden die neuesten
      Dateien kalibrierung_runde1_*.json bzw. kalibrierung_runde2_*.json im Ordner verwendet

Alles liegt in 05_bewertungen/kalibrierung/. Die Formulare sind einzelne HTML-Dateien, die ohne
Internet im Browser laufen. Modellnamen und Panel-Urteile sind darin nicht enthalten (Blindbewertung).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import statistics
from collections import defaultdict

from . import items as itemmod
from . import panel as panelmod
from .common import BEWERTUNGEN, ERGEBNISSE, ROH, lese_jsonl
from .statistik import cohen_kappa, gwet_ac2, krippendorff_alpha, spearman, uebereinstimmung

ORDNER = BEWERTUNGEN / "kalibrierung"
STICHPROBE = ORDNER / "stichprobe.jsonl"
MIN_TAGE = 21
TYPEN = ("A1", "A2", "A3")
# Du bewertest nur die didaktischen Kriterien. Die fachliche Richtigkeit wird objektiv mit dem
# Fehlertest geprüft (mintbench.fehlertest), nicht an einem einzelnen menschlichen Urteil.
MENSCH = {t: tuple(k for k in panelmod.GILT[t] if k != "fachliche_richtigkeit") for t in TYPEN}
BEA_STUFEN = {"nein": 0, "teilweise": 1, "ja": 2}

RASTER = {
    "fachliche_richtigkeit": ("Fachliche Richtigkeit", [
        "Kernaussage falsch oder widerspricht der Musterlösung.",
        "Mindestens eine fachlich falsche Nebenaussage.",
        "Kern richtig, kleine Ungenauigkeit, die nicht zu falschem Verständnis führt.",
        "Alles stimmt mit der Musterlösung überein, keine falschen oder veralteten Aussagen."]),
    "passung": ("Passung", [
        "Passt nicht zum Lernziel.",
        "Thema passt, Lernziel oder Stufe deutlich verfehlt.",
        "Trifft das Lernziel, Stufe leicht daneben.",
        "Trifft Lernziel und Taxonomiestufe genau."]),
    "zielgruppe": ("Zielgruppe", [
        "Für die Klassenstufe unbrauchbar.",
        "Deutlich zu schwer oder zu einfach.",
        "Überwiegend passend, einzelne Begriffe zu schwer oder zu kindlich.",
        "Sprache, Vorwissen und Beispiele passen zur Klassenstufe."]),
    "lernfoerderlichkeit": ("Lernförderlichkeit", [
        "Hinderlich, z. B. entmutigend oder verwirrend.",
        "Kaum Lernwert, z. B. nur die Lösung.",
        "Hilfreich, aber ohne nächsten Schritt.",
        "Fördert Verstehen, gibt einen klaren nächsten Schritt oder eine Denkanregung."]),
}
BEA_TEXT = {"fehler_erkannt": "Fehler erkannt", "fehler_lokalisiert": "Fehler lokalisiert",
            "hilfestellung": "Hilfestellung (ohne die Lösung vorzusagen)", "umsetzbarkeit": "Umsetzbarkeit für den Schüler"}
REGELN = [
    "Du bewertest nur die didaktische Qualität. Ob die Inhalte fachlich stimmen, musst du nicht beurteilen; "
    "das wird getrennt geprüft. Fällt dir dennoch ein Fehler auf, halte ihn in der Notiz fest.",
    "Die Musterlösung dient nur zur Orientierung. Bei A1 ist sie ein Beispiel; andere Aufgaben, die das Lernziel "
    "treffen, sind gleichwertig.",
    "Fachlich zulässige didaktische Vereinfachungen für die Klassenstufe sind kein Mangel.",
    "Länge ist kein Qualitätsmerkmal. Im Zweifel die niedrigere Stufe wählen.",
]


def _lade_items(pfade) -> dict:
    return {i["id"]: i for p in pfade for i in itemmod.lade(p) if i["typ"] in TYPEN}


def _panel_urteile(items: dict) -> dict:
    """{(item_id, kandidat): {panelname: urteil}} – je Panel-Modell das letzte gültige Urteil."""
    erg = defaultdict(dict)
    for d in sorted((BEWERTUNGEN / "panel").glob("*.jsonl")):
        for u in lese_jsonl(d):
            v = panelmod.urteil_von(u)
            if v and u["item_id"] in items:
                erg[(u["item_id"], u["kandidat"])][u["panel"]] = v
    return erg


# ------------------------------------------------------------------ Stichprobe ziehen
def ziehen(items: dict, n: int, seed: int) -> list[dict]:
    if STICHPROBE.exists():
        raise SystemExit(f"{STICHPROBE} existiert schon. Eine neue Stichprobe würde die alte ersetzen; "
                         "Datei bitte erst selbst umbenennen, wenn das gewollt ist.")
    urteile = _panel_urteile(items)
    roh = [e for d in sorted(ROH.glob("*.jsonl")) for e in lese_jsonl(d)
           if e["item_id"] in items and items[e["item_id"]]["status"] == "geprueft"
           and len(urteile.get((e["item_id"], e["modell"]), {})) >= 3 and (e.get("antwort") or "").strip()]
    rnd = random.Random(seed)
    je_typ = {t: n // len(TYPEN) + (1 if i < n % len(TYPEN) else 0) for i, t in enumerate(TYPEN)}
    auswahl = []
    for typ, anzahl in je_typ.items():
        je_modell = defaultdict(list)
        for e in roh:
            if items[e["item_id"]]["typ"] == typ:
                je_modell[e["modell"]].append(e)
        for liste in je_modell.values():
            rnd.shuffle(liste)
        modelle = sorted(je_modell)
        rnd.shuffle(modelle)
        genommen, benutzte_items = [], set()
        while len(genommen) < anzahl and any(je_modell.values()):     # reihum je Modell, Items möglichst gestreut
            for m in modelle:
                if len(genommen) >= anzahl or not je_modell[m]:
                    continue
                liste = je_modell[m]
                k = next((i for i, e in enumerate(liste) if e["item_id"] not in benutzte_items), 0)
                e = liste.pop(k)
                benutzte_items.add(e["item_id"])
                if len(benutzte_items) >= len({x["item_id"] for x in roh if items[x["item_id"]]["typ"] == typ}):
                    benutzte_items.clear()
                genommen.append(e)
        auswahl += genommen
    rnd.shuffle(auswahl)
    wdh = set()
    for typ in TYPEN:                                          # 40 für die Wiederholung, gleichmäßig je Typ
        kand = [i for i, e in enumerate(auswahl) if items[e["item_id"]]["typ"] == typ]
        wdh |= set(rnd.sample(kand, min(len(kand), round(40 * len(kand) / len(auswahl)))))
    zeilen = [{"code": f"K{i + 1:03d}", "item_id": e["item_id"], "kandidat": e["modell"],
               "typ": items[e["item_id"]]["typ"], "wiederholung": i in wdh} for i, e in enumerate(auswahl)]
    ORDNER.mkdir(parents=True, exist_ok=True)
    with open(STICHPROBE, "w", encoding="utf-8") as f:
        f.write(json.dumps({"_meta": {"erstellt": dt.date.today().isoformat(), "seed": seed, "n": len(zeilen)}},
                           ensure_ascii=False) + "\n")
        for z in zeilen:
            f.write(json.dumps(z, ensure_ascii=False) + "\n")
    return zeilen


def _stichprobe() -> tuple[dict, list[dict]]:
    zeilen = lese_jsonl(STICHPROBE)
    if not zeilen:
        raise SystemExit("Noch keine Stichprobe. Zuerst: python -m mintbench.kalibrierung ziehen --items ...")
    return zeilen[0]["_meta"], zeilen[1:]


# ------------------------------------------------------------------ Formular
def formular(items: dict, zeilen: list[dict], runde: int) -> str:
    roh = {(e["item_id"], e["modell"]): e["antwort"] for d in sorted(ROH.glob("*.jsonl")) for e in lese_jsonl(d)}
    daten = []
    for z in zeilen:
        it = items[z["item_id"]]
        kontext = {k: it[k] for k in ("lernziel", "taxonomiestufe", "sachverhalt", "aufgabe", "schuelerantwort")
                   if k in it}
        daten.append({"code": z["code"], "typ": it["typ"], "fach": it["fach"], "klasse": it["klasse"],
                      "thema": it["thema"], "kontext": kontext, "musterloesung": it["musterloesung"],
                      "kriterien": list(MENSCH[it["typ"]]),
                      "antwort": roh[(z["item_id"], z["kandidat"])]})
    konfig = {"runde": runde, "schluessel": f"mintbench-kalibrierung-runde{runde}",
              "raster": {k: v for k, v in RASTER.items() if k != "fachliche_richtigkeit"},
              "bea": BEA_TEXT, "regeln": REGELN}
    html = HTML.replace("__DATEN__", json.dumps(daten, ensure_ascii=False).replace("</", "<\\/"))
    html = html.replace("__KONFIG__", json.dumps(konfig, ensure_ascii=False).replace("</", "<\\/"))
    return html.replace("__RUNDE__", str(runde))


# ------------------------------------------------------------------ Auswertung
def _lade_urteile(pfad) -> dict:
    with open(pfad, encoding="utf-8") as f:
        d = json.load(f)
    return {k: v for k, v in d.get("urteile", {}).items() if v.get("fertig")}


def _f(x, n=2):
    return "–" if x is None else f"{x:.{n}f}"


def auswerten(items: dict, zeilen: list[dict], r1: dict, r2: dict | None) -> tuple[str, dict]:
    urteile = _panel_urteile(items)
    panelnamen = sorted({p for v in urteile.values() for p in v})
    zeilen = [z for z in zeilen if z["code"] in r1]
    if not zeilen:
        raise SystemExit("In der Datei aus Runde 1 ist noch keine Antwort als fertig markiert.")
    erg, md = {"n_runde1": len(zeilen)}, []
    md += [f"# Kalibrierung des Panels ({dt.date.today():%d.%m.%Y})", "",
           f"Bewertete Antworten Runde 1: {len(zeilen)}" + (f", Runde 2: {len(r2)}" if r2 else ""), "",
           "Krippendorffs Alpha (ordinal). Faustregel nach Krippendorff: ab 0,80 verlässlich, ab 0,67 vorläufig "
           "brauchbar. Liegen fast alle Urteile auf einer Stufe, wird Alpha paradox niedrig; dann ist Gwets AC2 "
           "(lineare Gewichte, Gwet 2014) die robustere Ergänzung. Abweichung = Mittelwert Panel minus du "
           "(positiv: Panel milder).", ""]

    def pw(code, z, k):          # Panel-Werte je Modell
        return {p: urteile[(z["item_id"], z["kandidat"])].get(p, {}).get(k) for p in panelnamen}

    md += ["## Didaktische Kriterien (Stufen 1 bis 4)", "",
           "| Kriterium | n | gleiche Stufe | AC2 du–Panel | Alpha du–Panel | Spearman du–Panel | Abweichung | Alpha innerhalb Panel | "
           + " | ".join(f"Alpha du–{p.replace('panel-', '')}" for p in panelnamen) + " | Alpha du–du (Runde 2) | AC2 du–du | Panel brauchbar? |",
           "|" + " --- |" * (11 + len(panelnamen))]
    tabellen = {}
    for k, (titel, _) in RASTER.items():
        mensch, median, einzeln = [], [], defaultdict(list)
        panel_einh, selbst = [], []
        for z in zeilen:
            if k not in MENSCH[z["typ"]]:
                continue
            h = r1[z["code"]].get("raster", {}).get(k)
            werte = pw(z["code"], z, k)
            gueltig = [v for v in werte.values() if isinstance(v, (int, float))]
            if h is None or not gueltig:
                continue
            mensch.append(h)
            median.append(statistics.median(gueltig))
            for p, v in werte.items():
                einzeln[p].append([h, v if isinstance(v, (int, float)) else None])
            panel_einh.append([v if isinstance(v, (int, float)) else None for v in werte.values()])
            if r2 and z["code"] in r2:
                selbst.append([h, r2[z["code"]].get("raster", {}).get(k)])
        if not mensch:
            continue
        tabellen[titel] = (mensch, [int(m + 0.5) for m in median])
        a_mp = krippendorff_alpha([[h, m] for h, m in zip(mensch, median)])
        a_selbst = krippendorff_alpha(selbst) if selbst else None
        sp = [(a, b) for a, b in selbst if a is not None and b is not None]
        ac2_selbst = gwet_ac2([a for a, _ in sp], [b for _, b in sp], [1, 2, 3, 4]) if sp else None
        ac2_mp = gwet_ac2(mensch, [int(m + 0.5) for m in median], [1, 2, 3, 4])

        def regel(wert, selbstwert):
            return None if wert is None or selbstwert is None else wert >= selbstwert - 0.10
        urteile_regel = [regel(a_mp, a_selbst), regel(ac2_mp, ac2_selbst)]
        if all(u is None for u in urteile_regel):
            brauchbar = "offen (Runde 2 fehlt)"
        else:
            brauchbar = "Alpha: " + {True: "ja", False: "nein", None: "–"}[urteile_regel[0]] + \
                        ", AC2: " + {True: "ja", False: "nein", None: "–"}[urteile_regel[1]]
        gerundet = [int(m + 0.5) for m in median]
        e = {"n": len(mensch), "alpha_panel": a_mp,
             "gleiche_stufe": uebereinstimmung(mensch, gerundet),
             "ac2_panel": gwet_ac2(mensch, gerundet, [1, 2, 3, 4]), "spearman_panel": spearman(mensch, median),
             "abweichung": statistics.mean(m - h for h, m in zip(mensch, median)),
             "alpha_innerhalb_panel": krippendorff_alpha(panel_einh),
             "alpha_einzeln": {p: krippendorff_alpha(v) for p, v in einzeln.items()},
             "alpha_selbst": a_selbst, "ac2_selbst": ac2_selbst, "n_selbst": len(selbst), "brauchbar": brauchbar}
        erg[k] = e
        md.append(f"| {titel} | {e['n']} | {_f(e['gleiche_stufe'])} | {_f(e['ac2_panel'])} | {_f(a_mp)} | {_f(e['spearman_panel'])} | {e['abweichung']:+.2f} | "
                  f"{_f(e['alpha_innerhalb_panel'])} | " + " | ".join(_f(e["alpha_einzeln"][p]) for p in panelnamen)
                  + f" | {_f(a_selbst)} | {_f(ac2_selbst)} | {brauchbar} |")
    md += ["", "Panel brauchbar: Übereinstimmung du–Panel höchstens 0,10 unter der Übereinstimmung du–du, getrennt "
           "für Alpha und AC2 geprüft (Regel aus dem Projektplan: „ungefähr so gut wie du mit dir selbst“).", ""]
    md += ["### Welche Stufen du und das Panel vergeben", "",
           "Zeilen: deine Stufe, Spalten: Panel-Median (gerundet). Werte abseits der Diagonale zeigen, welche "
           "Stufen verwechselt werden. Liegen sie fast nur zwischen 3 und 4, ist meist diese Grenze im Raster unscharf; "
           "liegen sie alle auf einer Seite, urteilt das Panel nur milder oder strenger.", ""]
    for titel, (mensch, median) in tabellen.items():
        md += [f"**{titel}**", "", "| du \\ Panel | 1 | 2 | 3 | 4 |", "| --- | --- | --- | --- | --- |"]
        for h in (1, 2, 3, 4):
            md.append(f"| {h} | " + " | ".join(str(sum(1 for x, y in zip(mensch, median) if x == h and y == p))
                                             for p in (1, 2, 3, 4)) + " |")
        md.append("")
    md += ["### Deine Unsicher-Markierungen", "", "| Typ | bewertet | unsicher |", "| --- | --- | --- |"]
    erg["unsicher"] = {}
    for typ in TYPEN:
        zs = [z for z in zeilen if z["typ"] == typ]
        n_u = sum(bool(r1[z["code"]].get("unsicher")) for z in zs)
        erg["unsicher"][typ] = n_u
        md.append(f"| {typ} | {len(zs)} | {n_u} |")
    notizen = [(z["code"], z["typ"], r1[z["code"]].get("notiz", "").strip()) for z in zeilen
               if r1[z["code"]].get("notiz", "").strip()]
    if notizen:
        md += ["", "Deine Notizen:", ""] + [f"- {c} ({t}): {n}" for c, t, n in notizen]
    zeiten = [r1[z["code"]].get("sekunden") or 0 for z in zeilen]
    erg["sekunden_median"] = statistics.median(zeiten) if zeiten else None
    md += ["", f"Bearbeitungszeit je Antwort (Median): {round((erg['sekunden_median'] or 0) / 60, 1)} min "
               "(grob: gemessen, solange die Antwort geöffnet war).", ""]

    md += ["Fachliche Richtigkeit und Prüfkriterien sind nicht Teil deiner Bewertung; sie werden mit dem "
           "Fehlertest geprüft (python -m mintbench.fehlertest).", ""]

    # BEA
    md += ["## BEA-Dimensionen (nur A3; nein < teilweise < ja)", "",
           "| Dimension | n | gleiche Einstufung | AC2 du–Panel | Alpha du–Panel | Alpha du–du |",
           "| --- | --- | --- | --- | --- | --- |"]
    erg["bea"] = {}
    for d, titel in BEA_TEXT.items():
        einh, selbst = [], []
        for z in zeilen:
            if z["typ"] != "A3":
                continue
            h = BEA_STUFEN.get(r1[z["code"]].get("bea", {}).get(d))
            werte = [BEA_STUFEN.get(u.get("bea", {}).get(d)) for u in urteile[(z["item_id"], z["kandidat"])].values()
                     if isinstance(u.get("bea"), dict)]
            werte = [w for w in werte if w is not None]
            if h is None or not werte:
                continue
            einh.append([h, statistics.median(werte)])
            if r2 and z["code"] in r2:
                selbst.append([h, BEA_STUFEN.get(r2[z["code"]].get("bea", {}).get(d))])
        hb, pb = [a for a, _ in einh], [int(b + 0.5) for _, b in einh]
        erg["bea"][d] = {"n": len(einh), "alpha_panel": krippendorff_alpha(einh),
                         "gleich": uebereinstimmung(hb, pb), "ac2_panel": gwet_ac2(hb, pb, [0, 1, 2]),
                         "alpha_selbst": krippendorff_alpha(selbst) if selbst else None}
        md.append(f"| {titel} | {len(einh)} | {_f(erg['bea'][d]['gleich'])} | {_f(erg['bea'][d]['ac2_panel'])} | "
                  f"{_f(erg['bea'][d]['alpha_panel'])} | {_f(erg['bea'][d]['alpha_selbst'])} |")

    md.append("")
    if not r2:
        md += ["Runde 2 (Wiederholung) fehlt noch; die Spalten „du–du“ und „Panel brauchbar?“ folgen danach.", ""]
    return "\n".join(md), erg


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("schritt", choices=["ziehen", "formular", "wiederholung", "auswerten"])
    ap.add_argument("--items", nargs="+", required=True)
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--seed", type=int, default=20261030)
    ap.add_argument("--runde1")
    ap.add_argument("--runde2")
    ap.add_argument("--trotzdem", action="store_true", help="Wiederholung auch vor Ablauf von 21 Tagen erzeugen")
    a = ap.parse_args()
    items = _lade_items(a.items)

    if a.schritt == "ziehen":
        zeilen = ziehen(items, a.n, a.seed)
        ziel = ORDNER / "formular_runde1.html"
        ziel.write_text(formular(items, zeilen, 1), encoding="utf-8")
        verteilung = defaultdict(int)
        for z in zeilen:
            verteilung[z["kandidat"]] += 1
        je_typ = ", ".join(f"{t}: {sum(z['typ'] == t for z in zeilen)}" for t in TYPEN)
        print(f"{len(zeilen)} Antworten gezogen ({je_typ}).")
        print("Je Modell:", dict(sorted(verteilung.items())))
        print(f"Formular: {ziel}")
    elif a.schritt == "formular":            # Runde-1-Formular aus der vorhandenen Stichprobe neu erzeugen
        _, zeilen = _stichprobe()
        ziel = ORDNER / "formular_runde1.html"
        ziel.write_text(formular(items, zeilen, 1), encoding="utf-8")
        print(f"Formular neu erzeugt: {ziel}")
    elif a.schritt == "wiederholung":
        meta, zeilen = _stichprobe()
        tage = (dt.date.today() - dt.date.fromisoformat(meta["erstellt"])).days
        if tage < MIN_TAGE and not a.trotzdem:
            raise SystemExit(f"Erst {tage} Tage seit Runde 1. Die Wiederholung ist ab "
                             f"{dt.date.fromisoformat(meta['erstellt']) + dt.timedelta(days=MIN_TAGE):%d.%m.%Y} vorgesehen.")
        auswahl = [z for z in zeilen if z["wiederholung"]]
        random.Random(meta["seed"] + 2).shuffle(auswahl)
        ziel = ORDNER / "formular_runde2.html"
        ziel.write_text(formular(items, auswahl, 2), encoding="utf-8")
        print(f"{len(auswahl)} Antworten für Runde 2. Formular: {ziel}")
    else:
        def neueste(runde):
            dateien = sorted(ORDNER.glob(f"kalibrierung_runde{runde}_*.json"))
            return str(dateien[-1]) if dateien else None
        a.runde1 = a.runde1 or neueste(1)
        a.runde2 = a.runde2 or neueste(2)
        if not a.runde1:
            raise SystemExit(f"Keine Datei kalibrierung_runde1_*.json in {ORDNER}. Bitte die gespeicherte "
                             "Datei aus dem Download-Ordner dorthin verschieben.")
        print(f"Runde 1: {a.runde1}" + (f"\nRunde 2: {a.runde2}" if a.runde2 else ""))
        _, zeilen = _stichprobe()
        text, erg = auswerten(items, zeilen, _lade_urteile(a.runde1), _lade_urteile(a.runde2) if a.runde2 else None)
        ERGEBNISSE.mkdir(parents=True, exist_ok=True)
        stempel = f"{dt.datetime.now():%Y%m%d-%H%M}"
        (ERGEBNISSE / f"kalibrierung_{stempel}.md").write_text(text, encoding="utf-8")
        (ERGEBNISSE / f"kalibrierung_{stempel}.json").write_text(json.dumps(erg, ensure_ascii=False, indent=2),
                                                                 encoding="utf-8")
        print(text)
        print(f"\nGespeichert: 06_ergebnisse/kalibrierung_{stempel}.md und .json")


HTML = open(__file__.replace("kalibrierung.py", "kalibrierung_formular.html"), encoding="utf-8").read() \
    if __file__ else ""

if __name__ == "__main__":
    main()
