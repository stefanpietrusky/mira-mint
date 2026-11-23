@echo off
rem Kalibrierung auswerten: nimmt die neuesten gespeicherten Dateien aus 05_bewertungen\kalibrierung.
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
python -m mintbench.kalibrierung auswerten --items ..\02_items\A1_lernaufgaben\A1.jsonl ..\02_items\A2_erklaerung\A2.jsonl ..\02_items\A3_fehlvorstellung\A3.jsonl
pause
