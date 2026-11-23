@echo off
rem Kalibrierung Schritt 4: Die 33 A3-Antworten der Stichprobe mit dem eingefrorenen Panel-Prompt neu bewerten.
rem Prüft vorher die Verbindung zu den drei Bewertern (inkl. fester Denkstufe von Claude). Kosten: unter 1 Dollar.
rem Ergebnis: 06_ergebnisse\kalibrierung_nachbewertung_ mit Zeitstempel
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
set MINTBENCH_LAUF=
python -m mintbench.verbindung --nur panel-gpt-6.1-sol panel-claude-sonnet-5.5 panel-deepseek-v4.1-flash || goto :ende
python -m mintbench.nachbewertung --items ..\02_items\A3_fehlvorstellung\A3.jsonl
:ende
pause
