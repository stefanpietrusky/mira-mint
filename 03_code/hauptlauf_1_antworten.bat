@echo off
rem Hauptlauf Schritt 1: Alle Kandidaten beantworten alle 280 geprüften Items (inkl. Testmenge).
rem Ergebnis: 04_rohantworten\hauptlauf\<modell>.jsonl. Die Pilotdaten bleiben unverändert.
rem Abbruch ist unkritisch: Datei erneut starten, vorhandene Antworten werden übersprungen.
rem Erst Cloud- und API-Modelle (schnell), dann die lokalen Modelle (mehrere Stunden).
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
set MINTBENCH_LAUF=hauptlauf
set ITEMS=..\02_items\A1_lernaufgaben\A1.jsonl ..\02_items\A2_erklaerung\A2.jsonl ..\02_items\A3_fehlvorstellung\A3.jsonl ..\02_items\A4_aktualitaet\A4.jsonl ..\02_items\A5_passung\A5.jsonl
python -m mintbench.verbindung || goto :ende
python -m mintbench.run --items %ITEMS% --nur-geprueft --nur gpt-oss-120b-cloud gemma4-31b-cloud gpt-6.1-sol gpt-6-luna claude-sonnet-5.5 gemini-3.8-flash
python -m mintbench.run --items %ITEMS% --nur-geprueft --nur gpt-oss-20b ministral-3-14b gemma4-12b qwen3.6-35b-a3b
python -m mintbench.auswertung --items %ITEMS%
:ende
pause
