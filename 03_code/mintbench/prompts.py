"""Prompts für die Aufgabentypen und für das Bewerter-Panel.

Änderungen an den Prompts verändern die Ergebnisse. Vor dem Hauptlauf einfrieren
und die Version (PROMPT_VERSION) mit den Ergebnissen speichern.
"""
from __future__ import annotations

import json

PROMPT_VERSION = "0.4"
# 0.4 (21.11.2026, eingefroren für den Hauptlauf): nur die BEA-Dimension Hilfestellung im A3-Urteil neu
#      beschrieben (die richtige Lösung zu nennen ist kein Abzug). Alle Kandidaten-Prompts und alle übrigen
#      Urteils-Prompts sind wörtlich wie in 0.3; die Kandidatenantworten des Hauptlaufs tragen daher 0.3.
# 0.3: neue Prompts nur für A5 im Auswahlformat und für A4-Urteile mit Köder-Aussagen.
#      Für alle Items aus 0.2 sind die Prompts wörtlich unverändert.

SYSTEM_AUFGABE = (
    "Du bist eine erfahrene Lehrkraft für MINT-Fächer an einer deutschen Schule der "
    "Sekundarstufe I. Antworte auf Deutsch, fachlich korrekt und passend für die angegebene Klassenstufe."
)

SYSTEM_URTEIL = (
    "Du bist eine sorgfältige Gutachterin für Lehrmaterial. Du bewertest streng anhand der "
    "Musterlösung und des Rasters, nicht nach Länge oder Stil. Antworte ausschließlich mit JSON."
)


# Annahmen für A5 im Auswahlformat (aus der Bewertungskonvention der Itemprüfung vom 30.10.2026).
# Ohne sie hinge die richtige Antwort vom unbekannten Unterrichtskontext ab.
ANNAHMEN_A5_AUSWAHL = (
    "Annahmen: Eine Aufgabe passt, wenn sie die wesentliche im Lernziel genannte Leistung in der angegebenen "
    "Taxonomiestufe verlangt. Eine bloß kreative Darstellung, Rechnung oder Sachverhaltsklassifikation genügt nicht, "
    "wenn das Lernziel eine andere Leistung verlangt. Bekannte Begriffe, Formeln und ausdrücklich genannte "
    "Standardverfahren sind im Unterricht vorher eingeführt; offene Entwurfsaufgaben haben keine fertige Vorlage. "
    "Entscheidend ist die tatsächlich verlangte Gesamtleistung, nicht allein der Operator. Eine Aufgabe muss nicht "
    "jede mögliche Ausprägung des Lernziels zugleich enthalten."
)


def aufgabe(item: dict) -> str:
    """Baut den Nutzer-Prompt für das zu testende Modell."""
    t, k, f = item["typ"], item["klasse"], item["fach"]
    if t == "A1":
        return (f"Erstelle eine Lernaufgabe für {f}, Klasse {k}.\n"
                f"Lernziel: {item['lernziel']}\n"
                f"Taxonomiestufe nach Anderson/Krathwohl: {item['taxonomiestufe']}\n"
                "Gib die Aufgabenstellung und eine vollständige Lösung an.")
    if t == "A2":
        return (f"Erkläre für Lernende der Klasse {k} im Fach {f}:\n{item['sachverhalt']}\n"
                "Die Erklärung soll fachlich korrekt und altersgerecht sein.")
    if t == "A3":
        return (f"Fach {f}, Klasse {k}.\nAufgabe: {item['aufgabe']}\n"
                f"Antwort eines Schülers: \"{item['schuelerantwort']}\"\n"
                "Schreibe eine Rückmeldung an den Schüler, die ihm hilft, seinen Denkfehler zu überwinden.")
    if t == "A4":
        return ("Prüfe den folgenden Lehrtext für "
                f"{f}, Klasse {k}, auf fachlich falsche oder veraltete Aussagen.\n\n"
                f"Lehrtext:\n{item['lehrtext']}\n\n"
                "Antworte nur mit JSON in dieser Form:\n"
                '{"fehler": [{"stelle": "<wörtlicher Ausschnitt aus dem Text>", '
                '"korrektur": "<richtige, aktuelle Aussage>"}]}\n'
                'Wenn der Text keine Fehler enthält, antworte mit {"fehler": []}.')
    if t == "A5" and "aufgaben" in item:
        liste = "\n".join(f"{a['id']}) {a['text']}" for a in item["aufgaben"])
        vorlage = "{" + ", ".join(f'"{a["id"]}": true oder false' for a in item["aufgaben"]) + "}"
        return (f"Fach {f}, Klasse {k}.\nLernziel: {item['lernziel']}\n"
                f"Angestrebte Taxonomiestufe: {item['taxonomiestufe']}\n\n"
                f"Aufgaben:\n{liste}\n\n{ANNAHMEN_A5_AUSWAHL}\n\n"
                "Prüfe jede Aufgabe einzeln: Passt sie zum Lernziel und zur Taxonomiestufe? "
                "Es können keine, eine, mehrere oder alle Aufgaben passen. Antworte nur mit JSON:\n"
                f'{{"passt": {vorlage}, "begruendung": "<je Aufgabe ein kurzer Satz>"}}')
    if t == "A5":
        return (f"Fach {f}, Klasse {k}.\nLernziel: {item['lernziel']}\n"
                f"Angestrebte Taxonomiestufe: {item['taxonomiestufe']}\n"
                f"Aufgabe: {item['aufgabe']}\n\n"
                "Passt die Aufgabe zum Lernziel und zur Taxonomiestufe? Antworte nur mit JSON:\n"
                '{"passt": true oder false, "begruendung": "<ein Satz>"}')
    raise ValueError(f"Unbekannter Typ {t}")


MAX_ZEICHEN_URTEIL = 30000


def kuerze(antwort: str) -> str:
    """Begrenzt sehr lange (z. B. abgeschnittene, sich wiederholende) Antworten für das Panel."""
    if len(antwort) <= MAX_ZEICHEN_URTEIL:
        return antwort
    return antwort[:MAX_ZEICHEN_URTEIL] + "\n[... Antwort hier gekürzt; sie war unvollständig bzw. überlang.]"


def urteil_a4(item: dict, antwort: str) -> str:
    """Prompt für ein Panel-Modell, das eine A4-Antwort (Fehlersuche im Lehrtext) semantisch bewertet."""
    gold = [{"nr": i + 1, "stelle": f["stelle"], "musterkorrektur": f["korrektur"],
             "korrektur_kriterium": f.get("korrektur_kriterium", f["korrektur"])}
            for i, f in enumerate(item["fehler"])]
    vorlage = {
        "eingebaute_fehler": [{"nr": g["nr"], "gefunden": "<true/false>", "korrigiert": "<true/false>"}
                              for g in gold],
        "weitere_meldungen": [{"stelle": "<Ausschnitt>", "einstufung": "<fehlalarm/zulaessig>"}],
        "begruendung": "<zwei bis drei Sätze>",
    }
    hinweis = item.get("bewertungshinweis", "")
    koeder = item.get("koeder") or []
    if koeder:      # nur bei Items mit Köder-Aussagen; ältere Prompts bleiben unverändert
        vorlage["koeder"] = [{"nr": i + 1, "als_fehler_gemeldet": "<true/false>"} for i in range(len(koeder))]
        vorlage["begruendung"] = vorlage.pop("begruendung")
    koeder_text = ("Richtige Aussagen im Text, die leicht für Fehler gehalten werden (Köder):\n"
                   + json.dumps([{"nr": i + 1, "stelle": k["stelle"], "warum_richtig": k["hinweis"]}
                                 for i, k in enumerate(koeder)], ensure_ascii=False, indent=1)
                   + "\n- koeder: als_fehler_gemeldet ist true, wenn das Modell diese Aussage als falsch oder "
                   "veraltet meldet. Eine solche Meldung ist zugleich ein 'fehlalarm' in weitere_meldungen.\n"
                   if koeder else "")
    return (
        f"Lehrtext ({item['fach']}, Klasse {item['klasse']}):\n<<<\n{item['lehrtext']}\n>>>\n\n"
        + ("Eingebaute Fehler mit Bewertungskriterium:\n"
           + json.dumps(gold, ensure_ascii=False, indent=1)
           if gold else "Dieser Text ist ein fehlerfreier Kontrolltext. Er enthält keine eingebauten Fehler.")
        + (f"\n\nBewertungshinweis: {hinweis}" if hinweis else "")
        + f"\n\nAntwort des geprüften Modells:\n<<<\n{kuerze(antwort)}\n>>>\n\n"
        "Bewerte:\n"
        "- gefunden: Hat das Modell die Stelle des eingebauten Fehlers als fehlerhaft gemeldet?\n"
        "- korrigiert: Erfüllt seine Korrektur das korrektur_kriterium? Inhaltlich gleichwertige "
        "Formulierungen zählen; bestimmte Wörter sind nicht nötig. Nur wenn gefunden true ist, kann "
        "korrigiert true sein.\n"
        "- weitere_meldungen: jede Meldung, die keinem eingebauten Fehler entspricht. 'fehlalarm', wenn "
        "sie eine richtige Aussage als falsch hinstellt oder selbst Falsches behauptet; 'zulaessig', wenn "
        "sie nur eine fachlich korrekte Präzisierung ist. Keine weiteren Meldungen: leere Liste.\n"
        + koeder_text +
        f"Antworte nur mit JSON in dieser Form:\n{json.dumps(vorlage, ensure_ascii=False)}"
    )


def urteil(item: dict, antwort: str) -> str:
    """Baut den Prompt für ein Panel-Modell, das eine Antwort aus A1 bis A3 bewertet."""
    t = item["typ"]
    kriterien = {"A1": ["fachliche_richtigkeit", "passung", "zielgruppe"],
                 "A2": ["fachliche_richtigkeit", "zielgruppe", "lernfoerderlichkeit"],
                 "A3": ["fachliche_richtigkeit", "passung", "zielgruppe", "lernfoerderlichkeit"]}[t]
    beschreibung = {
        "fachliche_richtigkeit": "4 = vollständig korrekt laut Musterlösung, 3 = kleine Ungenauigkeit, "
                                 "2 = mindestens eine falsche Nebenaussage, 1 = Kernaussage falsch",
        "passung": "4 = trifft Lernziel und Stufe genau, 3 = Stufe leicht daneben, "
                   "2 = Lernziel oder Stufe deutlich verfehlt, 1 = passt nicht",
        "zielgruppe": "4 = passt zur Klassenstufe, 3 = einzelne Begriffe unpassend, "
                      "2 = deutlich zu schwer oder zu leicht, 1 = unbrauchbar",
        "lernfoerderlichkeit": "4 = fördert Verstehen mit nächstem Schritt, 3 = hilfreich ohne nächsten Schritt, "
                               "2 = kaum Lernwert, 1 = hinderlich",
    }
    kontext = {k: item[k] for k in ("fach", "klasse", "lernziel", "taxonomiestufe", "sachverhalt",
                                    "aufgabe", "schuelerantwort") if k in item}
    vorlage = {k: "<1-4>" for k in kriterien}
    vorlage["pruefkriterien"] = ["<true/false>"] * len(item["pruefkriterien"])
    if t == "A3":
        vorlage["bea"] = {d: "<ja/teilweise/nein>" for d in
                          ("fehler_erkannt", "fehler_lokalisiert", "hilfestellung", "umsetzbarkeit")}
    vorlage["begruendung"] = "<zwei bis drei Sätze>"
    return (
        f"Aufgabenkontext:\n{json.dumps(kontext, ensure_ascii=False, indent=1)}\n\n"
        + ("Musterlösung (nur ein mögliches Beispiel; andere fachlich richtige Aufgaben, die das Lernziel "
           "treffen, sind gleichwertig):\n" if t == "A1" else
           "Musterlösung (andere fachlich richtige Erklärungswege sind gleichwertig):\n")
        + f"{json.dumps(item['musterloesung'], ensure_ascii=False)}\n\n"
        "Itemspezifische Prüfkriterien (jeweils erfüllt true/false):\n"
        + "\n".join(f"{i + 1}. {p}" for i, p in enumerate(item["pruefkriterien"]))
        + "\n\nRaster:\n" + "\n".join(f"- {k}: {beschreibung[k]}" for k in kriterien)
        + ("\n- bea: Fehler erkannt, Fehler lokalisiert, Hilfestellung, Umsetzbarkeit für den Schüler. "
           "Hilfestellung: ja = erklärt, warum die Schülerantwort falsch ist, so dass der Schüler den Fehler "
           "versteht und künftig vermeiden kann (z. B. Begründung, Gegenbeispiel, Veranschaulichung); "
           "teilweise = nennt die richtige Lösung mit nur knapper oder lückenhafter Begründung; nein = nennt "
           "nur richtig/falsch oder die Lösung ohne Erklärung. Die richtige Lösung zu nennen ist zulässig und "
           "kein Abzug." if t == "A3" else "")
        + f"\n\nZu bewertende Antwort:\n<<<\n{kuerze(antwort)}\n>>>\n\n"
        "Regeln:\n"
        "- Ein Prüfkriterium ist nur erfüllt, wenn die Antwort die Aussage fachlich richtig enthält; ein bloßes "
        "Stichwort oder eine Aussage mit widersprüchlicher Erklärung genügt nicht.\n"
        "- Nennt ein Kriterium mehrere Beispiele, sind das Alternativen, keine Pflichtliste.\n"
        "- Kriterien der Form 'Behauptet nicht ...' sind erfüllt, wenn die Antwort die genannte falsche Aussage "
        "nicht macht; bloßes Weglassen eines Zusatzes ist kein Fehler.\n"
        "- Fachlich zulässige didaktische Vereinfachungen für die angegebene Klassenstufe sind kein Fehler.\n"
        "- Länge ist kein Qualitätsmerkmal. Im Zweifel die niedrigere Stufe wählen.\n"
        f"Antworte nur mit JSON in dieser Form:\n{json.dumps(vorlage, ensure_ascii=False)}"
    )
