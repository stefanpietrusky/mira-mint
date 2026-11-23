"""Tabellen für den Ergebnisbericht des Hauptlaufs aus den neuesten Auswertungsdateien.

Aufruf (im Ordner 03_code, mit MINTBENCH_LAUF=hauptlauf):
  python -m mintbench.bericht
Schreibt 06_ergebnisse/hauptlauf/bericht_tabellen.md. Der Fließtext des Berichts steht in Ergebnisbericht_Hauptlauf.md.
"""
from __future__ import annotations

import csv
import json
import re
import statistics

from .common import ERGEBNISSE, PANEL, ROH, lese_jsonl

GRUPPE = {"gpt-oss-20b": "lokal", "ministral-3-14b": "lokal", "gemma4-12b": "lokal", "qwen3.6-35b-a3b": "lokal",
          "gpt-oss-120b-cloud": "offen, Cloud", "gemma4-31b-cloud": "offen, Cloud",
          "gpt-6.1-sol": "kommerziell", "gpt-6-luna": "kommerziell", "claude-sonnet-5.5": "kommerziell",
          "gemini-3.8-flash": "kommerziell"}


def neueste(muster: str):
    d = sorted(ERGEBNISSE.glob(muster))
    return d[-1] if d else None


def lade_csv(pfad):
    return list(csv.DictReader(open(pfad, encoding="utf-8"), delimiter=";"))


def pz(x, n=0):
    return f"{float(x) * 100:.{n}f} %"


def main() -> None:
    gen = {(r["kennzahl"], r["modell"]): r for r in lade_csv(neueste("genauigkeit_*[0-9].csv"))}
    modelle = sorted({m for _, m in gen}, key=lambda m: -float(gen[("A4_streng", m)]["mittel"]))
    pm = {r["kandidat"]: r for r in lade_csv(neueste("panel_modelle_*.csv"))}
    t = []

    def zelle(kz, m, prozent=True):
        r = gen.get((kz, m))
        if not r:
            return "–"
        if prozent:
            return f"{pz(r['mittel'])} ({pz(r['ki_unten'])}–{pz(r['ki_oben'])})".replace(" %", "").replace(")", ") %", 1) if False else \
                f"{float(r['mittel'])*100:.0f} ({float(r['ki_unten'])*100:.0f}–{float(r['ki_oben'])*100:.0f})"
        return f"{float(r['mittel']):.2f} ({float(r['ki_unten']):.2f}–{float(r['ki_oben']):.2f})"

    t += ["## Tabelle 1: Hauptkennzahlen je Modell", "",
          "Anteile in Prozent, in Klammern 95-%-Intervall (Bootstrap über Items). Prüfkriterien: Anteil erfüllter "
          "itemspezifischer Kriterien (Mehrheit des Panels). A4/A5 streng: Anteil vollständig gelöster Items.", "",
          "| Modell | Betrieb | A1 Prüfkriterien | A2 Prüfkriterien | A3 Prüfkriterien | A4 streng | A4 komplex streng | A5 streng |",
          "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for m in modelle:
        t.append(f"| {m} | {GRUPPE.get(m, '')} | " + " | ".join(zelle(k, m) for k in
                 ("A1_pruefkriterien", "A2_pruefkriterien", "A3_pruefkriterien", "A4_streng", "A4_streng_komplex", "A5_streng")) + " |")
    t += ["", "## Tabelle 2: Rasterstufen (Panel-Median, Mittel über Items, Skala 1 bis 4)", "",
          "| Modell | A1 Richtigkeit | A1 Passung | A1 Zielgruppe | A2 Richtigkeit | A2 Zielgruppe | A2 Lernförderl. | A3 Richtigkeit | A3 Passung | A3 Zielgruppe | A3 Lernförderl. |",
          "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    spalten = ["A1_fachliche_richtigkeit", "A1_passung", "A1_zielgruppe", "A2_fachliche_richtigkeit", "A2_zielgruppe",
               "A2_lernfoerderlichkeit", "A3_fachliche_richtigkeit", "A3_passung", "A3_zielgruppe", "A3_lernfoerderlichkeit"]
    for m in modelle:
        t.append(f"| {m} | " + " | ".join(f"{float(pm[m][s]):.2f}" for s in spalten) + " |")
    t += ["", "## Tabelle 3: Aktualität (A4) im Detail", "",
          "| Modell | Fehler gefunden | korrekt berichtigt | Fehlalarme je Text | fehlerfreie Texte ohne Fehlalarm | Köder als Fehler gemeldet | unlesbar |",
          "| --- | --- | --- | --- | --- | --- | --- |"]
    for m in modelle:
        r = pm[m]
        t.append(f"| {m} | {pz(r['A4_gefunden'], 1)} | {pz(r['A4_korrigiert'], 1)} | {float(r['A4_fehlalarme_je_text']):.2f} | "
                 f"{pz(r['A4_kontrolle_ok'])} | {pz(r['A4_koeder_gemeldet'], 1)} | {r['A4_unlesbar']} |")
    # Formatierungsprofil und Abbrüche aus den Rohantworten
    t += ["", "## Tabelle 4: Formatierungsprofil und abgeschnittene Antworten", "",
          "Anteil der Antworten zu A1 bis A3 mit LaTeX-Formeln, Markdown und Tabellen (rein beschreibend, nicht bewertet). "
          "Abgeschnitten: Antworten aller Typen, die die Grenze von 12.000 Token erreichten.", "",
          "| Modell | LaTeX | Markdown | Tabellen | mittlere Länge (Zeichen) | abgeschnitten |", "| --- | --- | --- | --- | --- | --- |"]
    for m in modelle:
        alle = lese_jsonl(ROH / f"{m}.jsonl")
        a = [e.get("antwort") or "" for e in alle if e["typ"] in ("A1", "A2", "A3")]
        lat = sum(bool(re.search(r"\$[^$\n]+\$|\\\(|\\\[|\\frac|\\cdot|\\text\{", x)) for x in a) / len(a)
        md = sum(bool(re.search(r"^#{1,4} |\*\*", x, re.M)) for x in a) / len(a)
        tab = sum(bool(re.search(r"^\|.*\|\s*$", x, re.M)) for x in a) / len(a)
        lang = statistics.median(len(x) for x in a)
        ab = sum(1 for e in alle if e.get("abgeschnitten"))
        t.append(f"| {m} | {pz(lat)} | {pz(md)} | {pz(tab)} | {lang:.0f} | {ab} |")
    # Kosten des Panels
    t += ["", "## Tabelle 5: Umfang des Panel-Laufs", "", "| Bewerter | Urteile | Eingabe-Token | Ausgabe-Token |", "| --- | --- | --- | --- |"]
    for d in sorted(PANEL.glob("*.jsonl")):
        L = lese_jsonl(d)
        nu = [e.get("nutzung") or {} for e in L]
        t.append(f"| {d.stem} | {len({(e['item_id'], e['kandidat']) for e in L})} | "
                 f"{sum(n.get('prompt_tokens') or 0 for n in nu) / 1e6:.2f} Mio. | {sum(n.get('completion_tokens') or 0 for n in nu) / 1e6:.2f} Mio. |")
    ziel = ERGEBNISSE / "bericht_tabellen.md"
    ziel.write_text("# Tabellen zum Ergebnisbericht (automatisch erzeugt)\n\n" + "\n".join(t) + "\n", encoding="utf-8")
    print("\n".join(t))


if __name__ == "__main__":
    main()
