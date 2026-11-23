"""Einheitlicher Zugriff auf Modelle über OpenRouter, OpenAI, Ollama (lokal und Cloud) oder ein Testmodell.

Alle echten Anbieter werden über die OpenAI-kompatible Schnittstelle angesprochen.
Der Anbieter 'dummy' liefert feste Antworten und dient nur zum Testen ohne API-Key.
"""
from __future__ import annotations

import json
import os
import re
import time
from pathlib import Path

ANBIETER = {
    "openrouter": {"base_url": "https://openrouter.ai/api/v1", "key_env": "OPENROUTER_API_KEY"},
    "openai": {"base_url": "https://api.openai.com/v1", "key_env": "OPENAI_API_KEY"},
    # Ollama lokal; Cloud-Modelle (Tags mit ":cloud" bzw. "-cloud") laufen nach "ollama signin"
    # ebenfalls über den lokalen Ollama-Dienst.
    "ollama": {"base_url_env": "OLLAMA_BASE_URL", "base_url": "http://localhost:11434/v1",
               "key": "ollama"},
}


MAX_TOKENS = 12000          # Obergrenze je Antwort (inkl. Denk-Tokens); schützt vor Endlosschleifen


def lade_env(pfad: str | Path = ".env") -> None:
    """Liest KEY=WERT-Zeilen aus .env in die Umgebung, ohne vorhandene Werte zu überschreiben."""
    p = Path(pfad)
    if not p.exists():
        return
    for zeile in p.read_text(encoding="utf-8").splitlines():
        zeile = zeile.strip()
        if not zeile or zeile.startswith("#") or "=" not in zeile:
            continue
        k, v = zeile.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def _client(anbieter: str):
    from openai import OpenAI  # erst hier importieren, damit der Dummy ohne Paket läuft

    cfg = ANBIETER[anbieter]
    base_url = os.environ.get(cfg.get("base_url_env", ""), cfg["base_url"])
    if "key_env" in cfg:
        key = os.environ.get(cfg["key_env"])
        if not key:
            raise RuntimeError(f"{cfg['key_env']} fehlt. Bitte in 03_code/.env eintragen.")
    else:
        key = cfg["key"]
    return OpenAI(base_url=base_url, api_key=key)


def frage(modell: dict, system: str, nutzer: str, aufgabe: str = "") -> dict:
    """Schickt eine Anfrage und gibt Antworttext plus Metadaten zurück.

    modell: Eintrag aus config/modelle.yaml mit 'name', 'anbieter', 'id' und optional 'temperatur', 'seed'.
    aufgabe: Kennung wie 'A4' oder 'urteil'; nur der Dummy nutzt sie.
    """
    start = time.time()
    if modell["anbieter"] == "dummy":
        text = _dummy(aufgabe, nutzer)
        nutzung = {}
    else:
        client = _client(modell["anbieter"])
        params = {
            "model": modell["id"],
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": nutzer}],
        }
        # temperatur: null in der Konfiguration = Parameter weglassen (manche Denkmodelle lehnen ihn ab)
        if modell.get("temperatur", 0) is not None:
            params["temperature"] = modell.get("temperatur", 0)
        if "seed" in modell:
            params["seed"] = modell["seed"]
        grenze = modell.get("max_tokens", MAX_TOKENS)
        if modell["anbieter"] == "openai":
            params["max_completion_tokens"] = grenze
        else:
            params["max_tokens"] = grenze
        # reasoning: feste Denkstufe (z. B. low, medium, high) für Reproduzierbarkeit
        if modell.get("reasoning"):
            if modell["anbieter"] == "openai":
                params["reasoning_effort"] = modell["reasoning"]
            else:
                params["extra_body"] = {"reasoning": {"effort": modell["reasoning"]}}
        for versuch in range(3):
            try:
                r = client.chat.completions.create(**params)
                break
            except Exception:
                if versuch == 2:
                    raise
                time.sleep(5 * (versuch + 1))
        text = entferne_denktext(r.choices[0].message.content or "")
        nutzung = r.usage.model_dump() if getattr(r, "usage", None) else {}
        abgeschnitten = r.choices[0].finish_reason == "length"
        return {"antwort": text, "sekunden": round(time.time() - start, 2), "nutzung": nutzung,
                "abgeschnitten": abgeschnitten}
    return {"antwort": text, "sekunden": round(time.time() - start, 2), "nutzung": nutzung,
            "abgeschnitten": False}


def entferne_denktext(text: str) -> str:
    """Entfernt Denkabschnitte, die manche lokalen Modelle in die Antwort schreiben (<think>...</think>)."""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S | re.I)
    if "</think>" in text.lower():          # Denktext ohne öffnendes Tag
        text = re.split(r"</think>", text, flags=re.I)[-1]
    return text.strip()


def json_aus_text(text: str):
    """Holt das JSON-Objekt (oder die JSON-Liste) aus einer Modellantwort.

    Reparaturen: deutsche Anführungszeichen „…", fehlendes schließendes " vor }.
    Liefert ein Modell mehrere Objekte (z. B. Selbstkorrektur), zählt das letzte.
    """
    repariert = re.sub(r'„([^"\n]*?)"', "„\\1“", text)   # „…" -> „…“ (bricht sonst das JSON)
    dec = json.JSONDecoder()
    for kandidat in (text, repariert):                  # alle vollständigen Objekte, das letzte zählt
        gefunden, i = [], kandidat.find("{")
        while i != -1:
            try:
                obj, ende = dec.raw_decode(kandidat, i)
                if isinstance(obj, dict):
                    gefunden.append(obj)
                i = kandidat.find("{", ende)
            except json.JSONDecodeError:
                i = kandidat.find("{", i + 1)
        if gefunden:
            return gefunden[-1]
    for kandidat in (text, repariert):                  # abgeschnittenes "…}  ->  "…"}
        a, b = kandidat.find("{"), kandidat.rfind("}")
        if a != -1 and b > a:
            try:
                return json.loads(kandidat[a:b].rstrip() + '"}')
            except json.JSONDecodeError:
                pass
    for kandidat in (text, repariert):                  # zuletzt Listen
        a, b = kandidat.find("["), kandidat.rfind("]")
        if a != -1 and b > a:
            try:
                return json.loads(kandidat[a:b + 1])
            except json.JSONDecodeError:
                continue
    return None


def _dummy(aufgabe: str, nutzer: str) -> str:
    """Feste Testantworten, damit der ganze Ablauf ohne API-Key geprüft werden kann."""
    if aufgabe == "A4":
        return json.dumps({"fehler": [{
            "stelle": "das Kilogramm, ist über das Urkilogramm definiert",
            "korrektur": "Seit 2019 ist das Kilogramm über die Planck-Konstante definiert."}]},
            ensure_ascii=False)
    if aufgabe == "A5":
        return json.dumps({"passt": False, "begruendung": "Nur Wissenswiedergabe."}, ensure_ascii=False)
    if aufgabe == "urteil_a4":
        anzahl = nutzer.split("Antwort des geprüften Modells")[0].count('"nr":')
        return json.dumps({"eingebaute_fehler": [{"nr": i + 1, "gefunden": True, "korrigiert": i == 0}
                                                 for i in range(anzahl)],
                           "weitere_meldungen": [],
                           "begruendung": "Testurteil des Dummy-Modells."}, ensure_ascii=False)
    if aufgabe == "urteil":
        return json.dumps({"fachliche_richtigkeit": 3, "passung": 3, "zielgruppe": 4,
                           "lernfoerderlichkeit": 2, "pruefkriterien": [True, True, False, True],
                           "bea": {"fehler_erkannt": "ja", "fehler_lokalisiert": "teilweise",
                                   "hilfestellung": "nein", "umsetzbarkeit": "teilweise"},
                           "begruendung": "Testurteil des Dummy-Modells."}, ensure_ascii=False)
    return "Dies ist eine Testantwort des Dummy-Modells."
