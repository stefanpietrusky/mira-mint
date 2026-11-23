@echo off
rem Pilot Schritt 2: Das Panel bewertet A1 bis A4 (am besten abends oder am Wochenende,
rem dann kostet DeepSeek nur die Hälfte). Abbruch ist unkritisch: Datei erneut starten.
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
python -m mintbench.panel --items ..\02_items\A1_lernaufgaben\A1.jsonl ..\02_items\A2_erklaerung\A2.jsonl ..\02_items\A3_fehlvorstellung\A3.jsonl ..\02_items\A4_aktualitaet\A4.jsonl ..\02_items\A5_passung\A5.jsonl
pause
