@echo off
rem Kalibrierung Runde 2: erst ab 20.11.2026 (21 Tage nach Runde 1). Erzeugt und oeffnet das Formular.
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
python -m mintbench.kalibrierung wiederholung --items ..\02_items\A1_lernaufgaben\A1.jsonl ..\02_items\A2_erklaerung\A2.jsonl ..\02_items\A3_fehlvorstellung\A3.jsonl && start "" "..\05_bewertungen\kalibrierung\formular_runde2.html"
pause
