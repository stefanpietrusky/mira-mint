"""Gemeinsame Pfade und Hilfsfunktionen."""
from __future__ import annotations

import json
import os
from pathlib import Path

PROJEKT = Path(__file__).resolve().parents[2]          # Ordner MINT-Benchmark
CODE = PROJEKT / "03_code"
ITEMS = PROJEKT / "02_items"
BEWERTUNGEN = PROJEKT / "05_bewertungen"

# Lauf: ohne Umgebungsvariable gelten die Pilotordner (Kalibrierung und Fehlertest beziehen sich darauf).
# Mit MINTBENCH_LAUF=hauptlauf liegen Rohantworten, Panel-Urteile und Ergebnisse in eigenen Unterordnern.
LAUF = os.environ.get("MINTBENCH_LAUF", "").strip()
if LAUF:
    ROH = PROJEKT / "04_rohantworten" / LAUF
    PANEL = BEWERTUNGEN / f"panel_{LAUF}"
    ERGEBNISSE = PROJEKT / "06_ergebnisse" / LAUF
    for _d in (ROH, PANEL, ERGEBNISSE):
        _d.mkdir(parents=True, exist_ok=True)
else:
    ROH = PROJEKT / "04_rohantworten"
    PANEL = BEWERTUNGEN / "panel"
    ERGEBNISSE = PROJEKT / "06_ergebnisse"


def lade_modelle(pfad: str | Path | None = None) -> dict:
    import yaml

    pfad = Path(pfad) if pfad else CODE / "config" / "modelle.yaml"
    with open(pfad, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    for gruppe in ("kandidaten", "panel"):
        for m in cfg.get(gruppe) or []:
            for feld in ("name", "anbieter", "id"):
                if feld not in m:
                    raise ValueError(f"{pfad}: Modell in '{gruppe}' ohne Feld '{feld}': {m}")
    return cfg


def lese_jsonl(pfad: Path) -> list[dict]:
    if not pfad.exists():
        return []
    with open(pfad, encoding="utf-8") as f:
        return [json.loads(z) for z in f if z.strip()]


def haenge_an(pfad: Path, eintrag: dict) -> None:
    pfad.parent.mkdir(parents=True, exist_ok=True)
    with open(pfad, "a", encoding="utf-8") as f:
        f.write(json.dumps(eintrag, ensure_ascii=False) + "\n")


def dateiname(name: str) -> str:
    """Macht aus einem Modellnamen einen sicheren Dateinamen."""
    return "".join(c if c.isalnum() or c in "-_." else "_" for c in name)
