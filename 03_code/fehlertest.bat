@echo off
rem Fehlertest: Das Panel bewertet 60 Antworten, in 39 davon ist ein fachlicher Fehler eingebaut.
rem Erst starten, wenn 02_items\fehlertest\fehlertest.jsonl geprueft ist. Abends startet DeepSeek guenstiger.
cd /d "%~dp0"
if exist .venv\Scripts\activate.bat call .venv\Scripts\activate.bat
python -m mintbench.fehlertest --items ..\02_items\A1_lernaufgaben\A1.jsonl ..\02_items\A2_erklaerung\A2.jsonl ..\02_items\A3_fehlvorstellung\A3.jsonl
pause
