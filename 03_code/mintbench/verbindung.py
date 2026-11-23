"""Verbindungstest: schickt jedem eingetragenen Modell eine kurze Testanfrage.

Aufruf (im Ordner 03_code):  python -m mintbench.verbindung
Optional:                    python -m mintbench.verbindung --nur gemma4-12b gpt-oss-120b-cloud

Lokale Ollama-Modelle müssen vorher mit "ollama pull <name>" geladen sein, Cloud-Modelle
brauchen eine Anmeldung mit "ollama signin". Kosten: pro Modell nur wenige Tokens.
"""
from __future__ import annotations

import argparse

from .common import CODE, lade_modelle
from .llm import frage, lade_env


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--modelle", default=None)
    ap.add_argument("--nur", nargs="*", default=None)
    args = ap.parse_args()
    lade_env(CODE / ".env")
    cfg = lade_modelle(args.modelle)
    gesehen, fehler = set(), 0
    for gruppe in ("kandidaten", "panel"):
        for m in cfg.get(gruppe) or []:
            if (m["anbieter"], m["id"]) in gesehen or (args.nur and m["name"] not in args.nur):
                continue
            gesehen.add((m["anbieter"], m["id"]))
            if "<" in m["id"]:
                print(f"OFFEN   {m['name']:28} ID noch nicht eingetragen")
                fehler += 1
                continue
            try:
                r = frage(m, "Antworte nur mit OK.", "Test")
                print(f"OK      {m['name']:28} {r['sekunden']:>6} s  Antwort: {r['antwort'].strip()[:40]!r}")
            except Exception as e:  # noqa: BLE001 - alle Fehler sichtbar machen
                print(f"FEHLER  {m['name']:28} {type(e).__name__}: {str(e)[:120]}")
                fehler += 1
    print("Alles erreichbar." if not fehler else f"{fehler} Modell(e) nicht erreichbar oder nicht eingetragen.")
    if fehler:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
