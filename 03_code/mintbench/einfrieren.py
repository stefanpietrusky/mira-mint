"""Einfrieren von Prompts, Modellkonfiguration und Items für den Hauptlauf.

  python -m mintbench.einfrieren festhalten   schreibt 06_ergebnisse/hauptlauf/EINGEFROREN.json (SHA-256 je Datei)
  python -m mintbench.einfrieren pruefen      bricht mit Fehler ab, wenn sich eine Datei seitdem geändert hat
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys

from . import prompts
from .common import CODE, ITEMS, PROJEKT

DATEIEN = [CODE / "mintbench" / "prompts.py", CODE / "config" / "modelle.yaml",
           *sorted(ITEMS.glob("A*/A*.jsonl"))]
ZIEL = PROJEKT / "06_ergebnisse" / "hauptlauf" / "EINGEFROREN.json"


def _hashes() -> dict:
    return {str(p.relative_to(PROJEKT)).replace("\\", "/"): hashlib.sha256(p.read_bytes()).hexdigest() for p in DATEIEN}


def main() -> None:
    befehl = sys.argv[1] if len(sys.argv) > 1 else "pruefen"
    if befehl == "festhalten":
        ZIEL.parent.mkdir(parents=True, exist_ok=True)
        ZIEL.write_text(json.dumps({"eingefroren": dt.datetime.now().isoformat(timespec="seconds"),
                                    "prompt_version": prompts.PROMPT_VERSION, "dateien": _hashes()},
                                   ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"Festgehalten: {ZIEL}")
        return
    if not ZIEL.exists():
        raise SystemExit("Noch nicht eingefroren (EINGEFROREN.json fehlt).")
    soll = json.loads(ZIEL.read_text(encoding="utf-8"))["dateien"]
    ist = _hashes()
    geaendert = [d for d in soll if soll[d] != ist.get(d)] + [d for d in ist if d not in soll]
    if geaendert:
        raise SystemExit("ACHTUNG: seit dem Einfrieren geändert:\n  " + "\n  ".join(geaendert))
    print(f"Unverändert seit dem Einfrieren (Prompt-Version {prompts.PROMPT_VERSION}).")


if __name__ == "__main__":
    main()
