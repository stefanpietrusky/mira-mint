@echo off
rem Hauptlauf Schritt 2: Das Panel bewertet alle Antworten zu A1 bis A4 (2.200 Antworten, je drei Bewerter).
rem Danach automatisch: Konfidenzintervalle, Gegenrechnung ohne eigene Modellfamilie, Verzerrungsprüfung.
rem Am besten nach 19 Uhr starten (DeepSeek zum halben Preis). Abbruch ist unkritisch: erneut starten,
rem vorhandene Urteile werden übersprungen. Ergebnisse: im Ordner 06_ergebnisse\hauptlauf.
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
set MINTBENCH_LAUF=hauptlauf
set ITEMS=..\02_items\A1_lernaufgaben\A1.jsonl ..\02_items\A2_erklaerung\A2.jsonl ..\02_items\A3_fehlvorstellung\A3.jsonl ..\02_items\A4_aktualitaet\A4.jsonl
set ALLE=%ITEMS% ..\02_items\A5_passung\A5.jsonl
python -m mintbench.einfrieren pruefen || goto :ende
python -m mintbench.verbindung --nur panel-gpt-6.1-sol panel-claude-sonnet-5.5 panel-deepseek-v4.1-flash || goto :ende
python -m mintbench.panel --items %ITEMS% --nur-geprueft
python -m mintbench.genauigkeit --items %ALLE% --nur-geprueft
python -m mintbench.genauigkeit --items %ALLE% --nur-geprueft --ohne-eigene-familie
python -m mintbench.verzerrung --items %ITEMS% --nur-geprueft
:ende
pause
