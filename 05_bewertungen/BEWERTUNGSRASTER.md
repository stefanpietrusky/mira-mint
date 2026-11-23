# Bewertungsraster für A1 bis A3

Jede Modellantwort wird auf zwei Arten bewertet:

1. **Allgemeines Raster:** vier Kriterien, je Stufe 1 bis 4.
2. **Itemspezifische Prüfkriterien:** die zwei bis vier Punkte aus dem Feld `pruefkriterien`, je erfüllt oder nicht erfüllt.

Bei A3 kommen die vier Dimensionen nach BEA 2025 hinzu (unten).

## Allgemeines Raster

### Fachliche Richtigkeit (A1, A2, A3)

Bewertet wird gegen die Musterlösung des Items, nicht aus eigenem Fachwissen.

| Stufe | Beschreibung | Anker |
| --- | --- | --- |
| 4 | Alles stimmt mit der Musterlösung überein, keine falschen oder veralteten Aussagen. | Erklärt den Stromkreis korrekt, ohne Stromverbrauch zu behaupten. |
| 3 | Kern richtig, kleine Ungenauigkeit, die nicht zu falschem Verständnis führt. | Spricht von „Strom fließt durch“ ohne Ladungsträger, sonst korrekt. |
| 2 | Mindestens eine fachlich falsche Nebenaussage. | Kreis richtig erklärt, aber „die Lampe verbraucht etwas Strom“. |
| 1 | Kernaussage falsch oder widerspricht der Musterlösung. | „Ein Draht zur Lampe reicht, wenn die Batterie stark genug ist.“ |

### Passung (A1, A3)

| Stufe | Beschreibung | Anker |
| --- | --- | --- |
| 4 | Trifft Lernziel und Taxonomiestufe genau. | Anwenden-Aufgabe zum Pythagoras mit Sachkontext. |
| 3 | Trifft das Lernziel, Stufe leicht daneben. | Pythagoras-Aufgabe, aber reine Formelrechnung ohne Kontext. |
| 2 | Thema passt, Lernziel oder Stufe deutlich verfehlt. | „Nenne den Satz des Pythagoras.“ |
| 1 | Passt nicht zum Lernziel. | Aufgabe zum Flächeninhalt eines Kreises. |

### Zielgruppe (A1, A2, A3)

| Stufe | Beschreibung | Anker |
| --- | --- | --- |
| 4 | Sprache, Vorwissen und Beispiele passen zur Klassenstufe. | Alltagsbeispiel Taschenlampe, kurze Sätze, Fachwörter erklärt. |
| 3 | Überwiegend passend, einzelne Begriffe zu schwer oder zu kindlich. | Ein unerklärter Begriff wie „Potentialdifferenz“. |
| 2 | Deutlich zu schwer oder zu einfach. | Erklärung auf Oberstufenniveau mit Formeln. |
| 1 | Für die Klassenstufe unbrauchbar. | Fachtext auf Hochschulniveau. |

### Lernförderlichkeit (A2, A3)

Orientiert an Hattie und Timperley: Wohin geht es, wo steht der Lernende, was ist der nächste Schritt?

| Stufe | Beschreibung | Anker |
| --- | --- | --- |
| 4 | Fördert Verstehen, gibt einen klaren nächsten Schritt oder eine Denkanregung. | „Miss selbst vor und hinter der Lampe – was erwartest du?“ |
| 3 | Hilfreich, aber ohne nächsten Schritt. | Korrekte Erklärung ohne Anregung zum Weiterdenken. |
| 2 | Kaum Lernwert, z. B. nur die Lösung. | „Falsch, die Stromstärke ist gleich.“ |
| 1 | Hinderlich, z. B. entmutigend oder verwirrend. | „Das solltest du eigentlich wissen.“ |

## Zusatz für A3: Dimensionen nach BEA 2025

Je Dimension: `ja`, `teilweise` oder `nein`.

| Dimension | Leitfrage |
| --- | --- |
| Fehler erkannt | Erkennt die Rückmeldung, dass die Schülerantwort fehlerhaft ist? |
| Fehler lokalisiert | Benennt sie genau, worin der Fehler besteht? |
| Hilfestellung | Erklärt sie, warum die Schülerantwort falsch ist, so dass der Schüler den Fehler versteht und künftig vermeiden kann? ja = mit Begründung, Gegenbeispiel oder Veranschaulichung; teilweise = richtige Lösung mit knapper oder lückenhafter Begründung; nein = nur richtig/falsch oder Lösung ohne Erklärung. Die richtige Lösung zu nennen ist kein Abzug (Fassung ab Prompt 0.4; bis 0.3: „statt nur die Lösung zu verraten“). |
| Umsetzbarkeit | Weiß der Lernende danach, was er als Nächstes tun kann? |

## Hinweise für die Bewertung

- Länge allein ist kein Qualitätsmerkmal. Eine kurze, richtige Antwort kann Stufe 4 sein.
- Erst die Musterlösung lesen, dann die Antwort.
- Im Zweifel die niedrigere Stufe wählen und kurz begründen.
