# Ergebnisbericht Hauptlauf MIRA-MINT (Stand 22.11.2026)

Grundlage für den Ergebnisteil des Preprints. Alle Zahlen stammen aus den Dateien in diesem Ordner; die Tabellen am Ende erzeugt `python -m mintbench.bericht` (mit `MINTBENCH_LAUF=hauptlauf`).

## 1. Ablauf

- **Items:** 280 geprüfte Items (A1 bis A3 je 40, A4 100 davon 60 komplex, A5 60), davon 40 in der zurückgehaltenen Testmenge. Ausgewertet sind hier alle 280.
- **Kandidaten:** 10 Modelle. Lokal auf dem Laptop: gpt-oss-20b, ministral-3-14b, gemma4-12b, qwen3.6-35b-a3b. Offene Modelle über Ollama Cloud: gpt-oss-120b, gemma4-31b. Kommerziell: GPT-6.1 Sol, GPT-6 Luna, Claude Sonnet 5.5, Gemini 3.8 Flash.
- **Antworten:** 31.10./01.11.2026, Prompt-Version 0.3, 2.800 Antworten. 10 erreichten die Grenze von 12.000 Token (Tabelle 4); sie werden als Fehlleistung gewertet.
- **Panel:** 21./22.11.2026, Prompt-Version 0.4 (nur die BEA-Dimension Hilfestellung neu beschrieben), drei Bewerter (GPT-6.1 Sol, Claude Sonnet 5.5, DeepSeek V4.1 Flash), 6.600 Urteile, alle lesbar. Prompts, Konfiguration und Items sind per Prüfsumme eingefroren (`EINGEFROREN.json`).
- **Claude als Bewerter:** Angefordert war die feste Denkstufe medium; in der Nachbewertung und im Hauptlauf verbrauchte Claude dabei keine Denk-Token. Claude urteilt also faktisch ohne erweitertes Denken, aber einheitlich.
- **Kosten Panel:** Claude 20,02 $ (Angabe OpenRouter), GPT-6.1 Sol etwa 11,50 $ und DeepSeek höchstens 6,10 $ (aus Token und Listenpreis berechnet). Kandidatenlauf etwa 7 $.

## 2. Ergebnisse

**Hauptkennzahlen (Tabelle 1).** Die Rangliste stützt sich auf die itemspezifischen Prüfkriterien (A1 bis A3) und die strengen Kennzahlen von A4 und A5, weil die Rasterstufen an der Grenze 3/4 menschlich nicht stabil sind (Abschnitt 3).

- **Spitzengruppe:** GPT-6.1 Sol, Claude Sonnet 5.5, Gemini 3.8 Flash und GPT-6 Luna. Untereinander sind die Unterschiede meist nicht gesichert; Claude liegt bei A3 vorn (96 %), GPT-6.1 Sol bei A1 und A4.
- **Bestes lokales Modell:** Qwen 3.6 35B-A3B. Bei A3 gleichauf mit GPT-6.1 Sol (92 %), bei A2 nahe der Spitze (91 %), bei A1 und A4 knapp darunter.
- **Mittelfeld:** gemma4-31b und gemma4-12b; gemma4-31b fällt bei A3 deutlich ab (63 %).
- **Untere Gruppe:** gpt-oss-20b und ministral-3-14b. ministral löst bei A4 nur 60 % der Texte vollständig und meldet bei der Hälfte der fehlerfreien Texte Fehler.
- **gpt-oss-120b:** trotz Größe nur im unteren Mittelfeld; bei A3 dagegen stark (90 %).

**Aktualität (A4, Tabelle 3).** Fast alle Modelle finden die eingebauten Fehler; Unterschiede entstehen beim korrekten Berichtigen und bei Fehlalarmen. Köder werden fast nie als Fehler gemeldet (höchstens 5,4 %, ministral). Das Format komplex trennt am unteren Ende (60 % bis 100 %), die Spitzenmodelle liegen an der Decke.

**Passung (A5).** Deckeneffekt wie im Pilot: sechs Modelle 100 %, nur ministral mit 93 % gesichert schwächer. A5 wird als Ergebnis berichtet, nicht als Rangkriterium.

**Rasterstufen (Tabelle 2).**
- Fachliche Richtigkeit trennt stark (1,8 bis 4,0), Passung und Zielgruppe kaum (Decke bei 4).
- Kürzere Antworten erhalten bei der Richtigkeit höhere Stufen: GPT-6 Luna (mittlere Länge 808 Zeichen) liegt bei 3,6 bis 4,0, Claude (3.012 Zeichen) bei 3,0 bis 3,5, obwohl Claude mehr Prüfkriterien erfüllt. Wer weniger schreibt, macht weniger angreifbare Aussagen. Die Richtigkeitsstufe ist deshalb nicht als Gesamtqualität zu lesen.
- Lernförderlichkeit bei A2: Claude 3,83, GPT-6.1 Sol 3,23, Luna 3,05. Die didaktische Stärke liegt hier bei Claude.

**Formatierung (Tabelle 4).** Starke Unterschiede im LaTeX-Anteil (Claude 3 %, gemma4-31b 79 %). Nicht bewertet, aber für den Unterrichtseinsatz relevant, weil LaTeX nicht überall dargestellt wird.

## 3. Validierung des Panels

**Menschliche Referenz (didaktische Kriterien, 100 Antworten aus dem Pilot).**
- Runde 1 (30.10.): Panel und Mensch vergeben gleiche Stufe bei 79 % (Passung), 70 % (Zielgruppe), 55 % (Lernförderlichkeit); AC2 0,90 / 0,84 / 0,71. Alpha nahe 0 wegen Deckeneffekt.
- Runde 2 (21.11., 40 Antworten, 22 Tage später): gleiche Stufe wie in Runde 1 nur bei 26 % / 33 % / 35 %; AC2 du–du 0,60 / 0,61 / 0,63. Die Urteile fielen im Mittel rund eine halbe Stufe strenger aus (etwa 3,9 → 3,2); das Panel liegt zwischen beiden Runden. Der Bewerter führt das auf eine mit dem Abstand veränderte Sichtweise zurück; zwischen den Runden erhielt er Erläuterungen zu den Stufenbeschreibungen.
- Formal gilt das Panel nach der Regel des Projektplans als brauchbar. Aussagekräftiger: Die Grenze zwischen Stufe 3 und 4 ist für eine Einzelperson nicht stabil.
- BEA Hilfestellung: Mit Prompt 0.3 stimmte das Panel kaum überein (gleiche Einstufung 27 %, AC2 0,07), weil die Beschreibung das Nennen der Lösung bestrafte, das Aufgabe und Musterlösung verlangen. Mit Prompt 0.4: 91 %, AC2 0,95 (an denselben 33 Antworten, daher eher zu günstig). Die Dimension trennt danach kaum noch.

**Fachliche Richtigkeit (Fehlertest, Pilot, Prompt-Teil unverändert).** In 37 Antworten mit Höchststufe wurde je ein belegter Fehler eingebaut, 16 blieben Kontrollen. Das Panel erkannte 100 % ohne Fehlalarm (Obergrenze, da eingebaute Fehler oft dem Rest des Textes widersprechen). Nur 53 % der Kernfehler erhielten wie vorgesehen Stufe 1.

## 4. Verzerrungen

- **Länge:** Rangkorrelation je Item zwischen Länge und Rasterstufe −0,38 (A1), −0,39 (A2), −0,54 (A3); längere Antworten werden eher schlechter bewertet. Bei den Prüfkriterien schwächer (−0,11 / −0,23 / −0,06). Kein Bonus für Länge, eher ein Malus bei den Rasterstufen.
- **Eigene Modellfamilie:** Gekreuzter Vergleich Claude/GPT: +0,06 (95 % −0,09 bis +0,20) bei A1 bis A3, +0,00 (−0,12 bis +0,13) bei A4. Nicht gesichert. Der Pilotbefund (+0,34 bei 20 Items je Typ) bestätigt sich nicht.
- **Gegenrechnung ohne eigene Familie:** Die Spitzengruppe bleibt gleich. GPT-6.1 Sol verliert bei A1 Prüfkriterien von 100 % auf 96 %, bleibt aber vorn (`genauigkeit_*_ohne_eigene_familie.md`).

## 5. Einschränkungen

- **Eine menschliche Referenz**, deren Urteile sich zwischen zwei Runden deutlich verschoben haben.
- **Entstehung der Items mit Modellen:** Entwürfe von Claude, Prüfung und Überarbeitung von GPT-6.1 Sol. GPT-6.1 Sol liegt bei Richtigkeit und Prüfkriterien fast durchgehend vorn, auch ohne GPT als Bewerter. Ob die Bewertung „laut Musterlösung“ Antworten im Stil des überarbeitenden Modells begünstigt, lässt sich mit diesen Daten nicht trennen. Dagegen spricht, dass gpt-oss (ebenfalls OpenAI) unten liegt.
- **Deckeneffekte** bei A5, bei A4 an der Spitze und bei Passung/Zielgruppe.
- **Richtigkeitsstufe begünstigt kurze Antworten** (Abschnitt 2).
- **Synthetische Schülerantworten** (A3), Prüfstand der Fakten Oktober/November 2026 (A4).
- **Mehrfachvergleiche** ohne Korrektur; „gesichert besser“ ist als Orientierung zu lesen.
- **Claude als Bewerter ohne Denken**, obwohl eine Denkstufe angefordert war.

## 6. Dateien

- `genauigkeit_20261122-1120.md` / `.csv`: alle Kennzahlen mit Intervallen und gepaarten Vergleichen
- `genauigkeit_20261122-1120_ohne_eigene_familie.md`: Gegenrechnung
- `verzerrung_20261122-1120.md`: Länge und eigene Familie
- `panel_items_20261122-1120.csv`: jedes Item je Kandidat
- `../kalibrierung_20261121-1103.md`, `../kalibrierung_nachbewertung_*.md`, `../fehlertest_20261030-1916.md`: Validierung

## Tabelle 1: Hauptkennzahlen je Modell

Anteile in Prozent, in Klammern 95-%-Intervall (Bootstrap über Items). Prüfkriterien: Anteil erfüllter itemspezifischer Kriterien (Mehrheit des Panels). A4/A5 streng: Anteil vollständig gelöster Items.

| Modell | Betrieb | A1 Prüfkriterien | A2 Prüfkriterien | A3 Prüfkriterien | A4 streng | A4 komplex streng | A5 streng |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-6.1-sol | kommerziell | 100 (100–100) | 98 (96–100) | 92 (87–96) | 100 (100–100) | 100 (100–100) | 100 (100–100) |
| claude-sonnet-5.5 | kommerziell | 93 (88–97) | 97 (94–99) | 96 (92–99) | 98 (95–100) | 97 (92–100) | 100 (100–100) |
| gemini-3.8-flash | kommerziell | 89 (83–95) | 94 (90–97) | 84 (76–90) | 97 (93–100) | 98 (95–100) | 98 (95–100) |
| gpt-6-luna | kommerziell | 94 (91–97) | 92 (86–96) | 87 (81–92) | 96 (92–99) | 93 (87–98) | 100 (100–100) |
| qwen3.6-35b-a3b | lokal | 84 (78–90) | 91 (86–95) | 92 (86–96) | 94 (89–98) | 92 (83–98) | 100 (100–100) |
| gemma4-31b-cloud | offen, Cloud | 81 (74–88) | 85 (79–90) | 63 (53–71) | 92 (86–97) | 92 (83–98) | 98 (95–100) |
| gpt-oss-120b-cloud | offen, Cloud | 69 (62–76) | 81 (74–88) | 90 (83–96) | 87 (80–93) | 85 (75–93) | 100 (100–100) |
| gemma4-12b | lokal | 78 (70–85) | 84 (77–89) | 72 (64–80) | 85 (78–92) | 80 (70–90) | 98 (95–100) |
| gpt-oss-20b | lokal | 53 (43–63) | 76 (69–83) | 83 (76–89) | 74 (65–82) | 68 (57–78) | 100 (100–100) |
| ministral-3-14b | lokal | 66 (57–74) | 74 (66–81) | 82 (76–89) | 60 (50–69) | 60 (47–72) | 93 (87–98) |

## Tabelle 2: Rasterstufen (Panel-Median, Mittel über Items, Skala 1 bis 4)

| Modell | A1 Richtigkeit | A1 Passung | A1 Zielgruppe | A2 Richtigkeit | A2 Zielgruppe | A2 Lernförderl. | A3 Richtigkeit | A3 Passung | A3 Zielgruppe | A3 Lernförderl. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-6.1-sol | 3.98 | 4.00 | 4.00 | 3.92 | 4.00 | 3.23 | 4.00 | 4.00 | 4.00 | 3.95 |
| claude-sonnet-5.5 | 3.02 | 3.95 | 3.95 | 3.33 | 3.98 | 3.83 | 3.50 | 4.00 | 3.98 | 4.00 |
| gemini-3.8-flash | 2.98 | 3.92 | 3.98 | 2.80 | 4.00 | 3.15 | 3.49 | 3.98 | 4.00 | 3.98 |
| gpt-6-luna | 3.67 | 3.98 | 4.00 | 3.62 | 4.00 | 3.05 | 3.95 | 3.98 | 4.00 | 3.90 |
| qwen3.6-35b-a3b | 2.55 | 3.98 | 3.55 | 2.35 | 3.88 | 3.62 | 3.23 | 3.90 | 3.85 | 3.77 |
| gemma4-31b-cloud | 2.83 | 3.90 | 3.95 | 2.60 | 4.00 | 3.08 | 3.08 | 3.67 | 3.95 | 3.88 |
| gpt-oss-120b-cloud | 2.05 | 3.75 | 3.33 | 2.20 | 3.27 | 3.15 | 2.56 | 3.62 | 3.17 | 3.77 |
| gemma4-12b | 2.83 | 3.85 | 3.95 | 2.45 | 3.98 | 3.12 | 3.14 | 3.74 | 3.98 | 3.73 |
| gpt-oss-20b | 1.82 | 3.12 | 2.98 | 2.10 | 3.08 | 2.67 | 2.58 | 3.42 | 3.23 | 3.45 |
| ministral-3-14b | 2.08 | 3.62 | 3.60 | 2.00 | 3.80 | 3.10 | 2.55 | 3.62 | 3.70 | 3.30 |

## Tabelle 3: Aktualität (A4) im Detail

| Modell | Fehler gefunden | korrekt berichtigt | Fehlalarme je Text | fehlerfreie Texte ohne Fehlalarm | Köder als Fehler gemeldet | unlesbar |
| --- | --- | --- | --- | --- | --- | --- |
| gpt-6.1-sol | 100.0 % | 100.0 % | 0.00 | 100 % | 0.0 % | 0 |
| claude-sonnet-5.5 | 100.0 % | 98.8 % | 0.00 | 100 % | 0.0 % | 0 |
| gemini-3.8-flash | 100.0 % | 98.2 % | 0.00 | 100 % | 1.1 % | 0 |
| gpt-6-luna | 98.8 % | 97.6 % | 0.00 | 100 % | 0.0 % | 0 |
| qwen3.6-35b-a3b | 99.4 % | 96.4 % | 0.01 | 100 % | 0.0 % | 0 |
| gemma4-31b-cloud | 97.6 % | 95.8 % | 0.01 | 100 % | 1.1 % | 0 |
| gpt-oss-120b-cloud | 98.8 % | 94.0 % | 0.03 | 100 % | 0.0 % | 1 |
| gemma4-12b | 94.6 % | 91.1 % | 0.01 | 92 % | 1.1 % | 3 |
| gpt-oss-20b | 91.7 % | 85.7 % | 0.07 | 100 % | 2.2 % | 3 |
| ministral-3-14b | 82.7 % | 79.2 % | 0.23 | 50 % | 5.4 % | 11 |

## Tabelle 4: Formatierungsprofil und abgeschnittene Antworten

Anteil der Antworten zu A1 bis A3 mit LaTeX-Formeln, Markdown und Tabellen (rein beschreibend, nicht bewertet). Abgeschnitten: Antworten aller Typen, die die Grenze von 12.000 Token erreichten.

| Modell | LaTeX | Markdown | Tabellen | mittlere Länge (Zeichen) | abgeschnitten |
| --- | --- | --- | --- | --- | --- |
| gpt-6.1-sol | 32 % | 100 % | 30 % | 1482 | 0 |
| claude-sonnet-5.5 | 3 % | 100 % | 58 % | 3012 | 1 |
| gemini-3.8-flash | 69 % | 100 % | 19 % | 3176 | 0 |
| gpt-6-luna | 29 % | 92 % | 18 % | 808 | 0 |
| qwen3.6-35b-a3b | 27 % | 100 % | 30 % | 3016 | 0 |
| gemma4-31b-cloud | 79 % | 100 % | 15 % | 2588 | 0 |
| gpt-oss-120b-cloud | 50 % | 100 % | 79 % | 4208 | 0 |
| gemma4-12b | 61 % | 100 % | 18 % | 2853 | 2 |
| gpt-oss-20b | 42 % | 100 % | 71 % | 3065 | 7 |
| ministral-3-14b | 21 % | 100 % | 33 % | 3604 | 0 |

## Tabelle 5: Umfang des Panel-Laufs

| Bewerter | Urteile | Eingabe-Token | Ausgabe-Token |
| --- | --- | --- | --- |
| panel-claude-sonnet-5.5 | 2200 | 6.16 Mio. | 0.77 Mio. |
| panel-deepseek-v4.1-flash | 2200 | 3.70 Mio. | 4.16 Mio. |
| panel-gpt-6.1-sol | 2200 | 3.22 Mio. | 0.51 Mio. |
