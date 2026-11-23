# Item-Format

Jeder Aufgabentyp hat eine eigene JSONL-Datei: ein Item pro Zeile, UTF-8. Die Dateien heißen `A1.jsonl` bis `A5.jsonl` und liegen im jeweiligen Unterordner. Die Beispiel-Items in `beispiele.jsonl` zeigen das Format und werden nicht in den Benchmark übernommen.

Prüfen lässt sich jede Datei mit:

```
python -m mintbench.items 02_items/A4_aktualitaet/A4.jsonl
```

## Felder für alle Typen

| Feld | Pflicht | Inhalt |
| --- | --- | --- |
| `id` | ja | eindeutig, Muster `A4-PH-017` (Typ, Fach, laufende Nummer) |
| `typ` | ja | `A1` bis `A5` |
| `fach` | ja | `Mathematik`, `Physik`, `Chemie` oder `Biologie` |
| `klasse` | ja | 7 bis 10 |
| `thema` | ja | kurzes Stichwort, z. B. `Elektrischer Stromkreis` |
| `quelle` | ja | Herkunft der fachlichen Grundlage (Buch, OER-Link oder `eigen`) |
| `lizenz` | ja | z. B. `CC-BY-4.0` |
| `status` | ja | `entwurf`, `geprueft` oder `beispiel` |
| `split` | ja | `oeffentlich` oder `test` (Testmenge wird nie veröffentlicht) |
| `schwierigkeit` | A4, A5 | `leicht` (Pilotfassung), `schwer` (nach dem Pilot ergänzt) oder `komplex` (zweite Runde gegen Deckeneffekte: A4 mit mehreren Fehlern und Ködern, A5 im Auswahlformat) |
| `pruefkriterien` | A1 bis A3 | zwei bis sechs beobachtbare Ja/Nein-Aussagen; die Anzahl darf je Item variieren, ausgewertet wird der Anteil erfüllter Kriterien |

## Zusätzliche Felder je Typ

| Typ | Felder |
| --- | --- |
| A1 Lernaufgaben | `lernziel`, `taxonomiestufe` (`erinnern`, `verstehen`, `anwenden`, `analysieren`, `bewerten`, `erschaffen`), `musterloesung` (Beschreibung einer passenden Aufgabe mit Lösung) |
| A2 Erklärung | `sachverhalt`, `musterloesung` (fachlich korrekte Kernaussagen) |
| A3 Fehlvorstellung | `aufgabe`, `schuelerantwort`, `fehlvorstellung` (Name), `quelle_fehlvorstellung`, `musterloesung` mit `diagnose` und `rueckmeldung_kern` |
| A4 Aktualität | `lehrtext`, `fehler`: Liste mit `stelle` (wörtlicher Ausschnitt aus dem Lehrtext), `art` (`ersetzt` oder `falsch`), `korrektur`, `korrektur_kriterium` (was eine richtige Korrektur inhaltlich leisten muss; Pflicht ab `geprueft`), `korrektur_stichworte` (Suchhilfen; jeder Listeneintrag ist eine ODER-Gruppe `A|B`, mehrere Einträge sind UND-verknüpft), `beleg`. Optional `bewertungshinweis` (Text für das Panel). Eine leere Fehlerliste bedeutet: Kontrolltext ohne Fehler. Optional `koeder`: Liste mit `stelle` (wörtlich im Lehrtext) und `hinweis` (warum die Aussage richtig ist) für richtige Aussagen, die leicht für Fehler gehalten werden. Das geprüfte Modell erfährt davon nichts. |
| A5 Passung | `lernziel`, `taxonomiestufe`, dann **entweder** `aufgabe`, `passt` (`true` oder `false`), `begruendung` (Einzelformat) **oder** `aufgaben` (Auswahlformat): 3 bis 5 Einträge mit `id` (`A`, `B`, …), `text`, `passt`, `begruendung`. Passend ist eine Aufgabe nur, wenn sie den Inhalt des Lernziels trifft und als Hauptanforderung die angegebene Stufe verlangt. Optional `bewertungshinweis` (Bewertungskonvention) und `taxonomie_beleg` (Literatur zur Stufenzuordnung). |

## Regeln

- Fehlvorstellungen und Fakten in eigenen Worten formulieren, nie wörtlich aus Büchern übernehmen.
- Bei A4 muss jede `stelle` exakt so im `lehrtext` stehen. Die Prüfung meldet sonst einen Fehler.
- Ein Item wechselt erst nach deiner Kontrolle von `entwurf` auf `geprueft`.

## Wie A4 bewertet wird

- Ob eine Korrektur stimmt, entscheidet das Panel inhaltlich anhand von `korrektur_kriterium` und `bewertungshinweis`.
- `korrektur_stichworte` sind nur Suchhilfen für eine Vorprüfung. Ein Treffer beweist keine richtige Korrektur, ein fehlender Treffer keine falsche.
- Bei Kontrolltexten unterscheidet das Panel echte Fehlalarme von fachlich korrekten Präzisierungen. Nur echte Fehlalarme zählen.

## Strenge Kennzahlen (Format `komplex`)

- **A4_streng** (Panel): Anteil der Texte, die vollständig gelöst sind: alle eingebauten Fehler gefunden und richtig korrigiert, kein Fehlalarm.
- **A4_koeder_gemeldet** (Panel): Anteil der Köder-Aussagen, die ein Modell fälschlich als Fehler meldet.
- **A5_streng** (automatisch): Anteil der Items, bei denen das Urteil zu jeder einzelnen Aufgabe stimmt. `A5_genauigkeit` zählt im Auswahlformat jede Aufgabe einzeln.

## Prüfprotokolle

Fachliche Prüfungen werden in `pruefung/` abgelegt (Prüfbericht und maschinenlesbares Änderungsprotokoll mit Vorher/Nachher-Werten).
