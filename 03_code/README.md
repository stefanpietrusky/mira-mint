# mintbench – Auswertungscode

## Einrichten (einmalig, im Ordner `03_code`)

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Danach in `.env` den OpenRouter-Key eintragen. Für lokale Modelle muss Ollama laufen.

## Ablauf

| Schritt | Befehl | Ergebnis |
| --- | --- | --- |
| 0. Modelle testen | `python -m mintbench.verbindung` | OK oder Fehler je Modell |
| 1. Items prüfen | `python -m mintbench.items ..\02_items\A4_aktualitaet\A4.jsonl` | Fehlerliste oder „alles in Ordnung“ |
| 2. Modelle antworten lassen | `python -m mintbench.run --items ..\02_items\A4_aktualitaet\A4.jsonl` | `04_rohantworten\<modell>.jsonl` |
| 3. A5 auswerten, A4 vorprüfen | `python -m mintbench.auswertung --items <A4.jsonl> <A5.jsonl>` | `06_ergebnisse\auto_<zeit>.csv` |
| 4. A1 bis A4 vom Panel bewerten | `python -m mintbench.panel --items <A1.jsonl> <A2.jsonl> <A3.jsonl> <A4.jsonl>` | `05_bewertungen\panel\`, `06_ergebnisse\panel_items_<zeit>.csv` und `panel_modelle_<zeit>.csv` |

Bei A4 ist die Stichwort-Vorprüfung aus Schritt 3 nur eine Plausibilitätskontrolle. Die maßgeblichen A4-Werte (gefunden, korrigiert, Fehlalarme) kommen aus Schritt 4.

Mit `--nur-geprueft` (bei `run` und `panel`) werden nur Items mit Status `geprueft` verwendet. Für den Hauptlauf ist das Pflicht; für den Pilot dürfen Entwürfe mitlaufen.

Welche Modelle laufen, steht in `config\modelle.yaml`.

## Test ohne API-Key

`config\test.yaml` enthält ein Dummy-Modell. Damit läuft der ganze Ablauf mit den Beispiel-Items:

```
python -m mintbench.items ..\02_items\beispiele.jsonl
python -m mintbench.run --items ..\02_items\beispiele.jsonl --mit-beispielen --modelle config\test.yaml
python -m mintbench.auswertung --items ..\02_items\beispiele.jsonl
python -m mintbench.panel --items ..\02_items\beispiele.jsonl --modelle config\test.yaml
```

Danach die Testdateien in `04_rohantworten`, `05_bewertungen\panel` und `06_ergebnisse` löschen.

## Kalibrierung (Phase 4)

| Schritt | Datei | Ergebnis |
| --- | --- | --- |
| Stichprobe ziehen (einmalig, erledigt am 30.10.2026) | `python -m mintbench.kalibrierung ziehen --items <A1> <A2> <A3>` | `05_bewertungen\kalibrierung\stichprobe.jsonl` und `formular_runde1.html` |
| Runde 1 bewerten | `kalibrierung_1_formular.bat` | gespeicherte `kalibrierung_runde1_*.json` nach `05_bewertungen\kalibrierung` verschieben |
| Runde 2 (40 Antworten, frühestens 3 Wochen nach Runde 1) | `kalibrierung_2_wiederholung.bat` | `formular_runde2.html`, danach `kalibrierung_runde2_*.json` |
| Auswerten | `kalibrierung_3_auswertung.bat` | `06_ergebnisse\kalibrierung_<zeit>.md` und `.json` |

Gemessen werden Krippendorffs Alpha (ordinal) und Spearman zwischen dir und dem Panel-Median, zwischen dir und jedem Panel-Modell, innerhalb des Panels und zwischen deinen beiden Runden; dazu Cohens Kappa für die Prüfkriterien und die Fehlerquote bei der fachlichen Richtigkeit. Die Formeln stehen in `mintbench\statistik.py` und wurden gegen die Pakete `krippendorff`, `scipy` und `scikit-learn` geprüft (Abweichung unter 10⁻¹⁵).

## Fehlertest (fachliche Richtigkeit)

`02_items\fehlertest\fehlertest.jsonl` enthält 60 Pilot-Antworten; in 39 ist genau ein fachlicher Fehler eingebaut (`stelle` wird durch `ersatz` ersetzt), 21 sind Kontrollen. Nach der Prüfung (Status `geprueft`) startet `fehlertest.bat` den Panel-Lauf und erzeugt `06_ergebnisse\fehlertest_<zeit>.md`: Erkennungsrate gesamt, je Fehlerart, je Typ und je Panel-Modell sowie Fehlalarme bei den Kontrollen.
