# Genauigkeit der Ergebnisse (22.11.2026)

**Sensitivitätsrechnung:** Für jeden Kandidaten ohne das Urteil des Bewerters seiner eigenen Modellfamilie (Median bzw. Mehrheit der übrigen Bewerter).

95-%-Intervalle per Bootstrap über Items (2000 Ziehungen, Seed 20261101). „Gesichert besser als“: Das Intervall der gepaarten Differenz enthält die Null nicht (ohne Korrektur für Mehrfachvergleiche). Rasterkriterien auf der Skala 1 bis 4, sonst Anteile.

## A1_fachliche_richtigkeit (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| gpt-6.1-sol | 3.725 | 3.638–3.812 | claude-sonnet-5.5, gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gpt-6-luna | 3.638 | 3.5–3.763 | claude-sonnet-5.5, gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| claude-sonnet-5.5 | 3.25 | 3.087–3.413 | gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemini-3.8-flash | 2.975 | 2.725–3.225 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemma4-12b | 2.825 | 2.575–3.1 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemma4-31b-cloud | 2.825 | 2.55–3.1 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| qwen3.6-35b-a3b | 2.55 | 2.325–2.8 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gpt-oss-120b-cloud | 2.275 | 2.062–2.5 | gpt-oss-20b |
| ministral-3-14b | 2.075 | 1.85–2.325 | – |
| gpt-oss-20b | 1.962 | 1.775–2.175 | – |

## A1_passung (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| gpt-6.1-sol | 3.975 | 3.938–4.0 | gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| qwen3.6-35b-a3b | 3.975 | 3.925–4.0 | gemma4-12b, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| claude-sonnet-5.5 | 3.95 | 3.85–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemini-3.8-flash | 3.925 | 3.825–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemma4-31b-cloud | 3.9 | 3.775–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemma4-12b | 3.85 | 3.7–3.975 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gpt-6-luna | 3.837 | 3.75–3.913 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| ministral-3-14b | 3.625 | 3.425–3.8 | gpt-oss-120b-cloud, gpt-oss-20b |
| gpt-oss-120b-cloud | 3.288 | 3.163–3.413 | gpt-oss-20b |
| gpt-oss-20b | 2.913 | 2.725–3.1 | – |

## A1_pruefkriterien (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| gpt-6.1-sol | 0.963 | 0.932–0.989 | claude-sonnet-5.5, gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemini-3.8-flash | 0.892 | 0.828–0.946 | gemma4-12b, gemma4-31b-cloud, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| claude-sonnet-5.5 | 0.874 | 0.815–0.927 | gemma4-12b, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gpt-6-luna | 0.865 | 0.8–0.922 | gemma4-12b, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| qwen3.6-35b-a3b | 0.844 | 0.782–0.902 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemma4-31b-cloud | 0.807 | 0.736–0.876 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemma4-12b | 0.779 | 0.702–0.853 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| ministral-3-14b | 0.657 | 0.566–0.739 | gpt-oss-120b-cloud, gpt-oss-20b |
| gpt-oss-120b-cloud | 0.567 | 0.48–0.652 | gpt-oss-20b |
| gpt-oss-20b | 0.42 | 0.323–0.525 | – |

## A1_zielgruppe (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| claude-sonnet-5.5 | 3.975 | 3.938–4.0 | gpt-6.1-sol, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemini-3.8-flash | 3.975 | 3.925–4.0 | gpt-6.1-sol, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemma4-12b | 3.95 | 3.875–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemma4-31b-cloud | 3.95 | 3.875–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gpt-6-luna | 3.938 | 3.888–3.987 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gpt-6.1-sol | 3.862 | 3.788–3.925 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| ministral-3-14b | 3.6 | 3.4–3.775 | gpt-oss-120b-cloud, gpt-oss-20b |
| qwen3.6-35b-a3b | 3.55 | 3.35–3.75 | gpt-oss-120b-cloud, gpt-oss-20b |
| gpt-oss-120b-cloud | 3.1 | 2.925–3.275 | gpt-oss-20b |
| gpt-oss-20b | 2.788 | 2.562–3.013 | – |

## A2_fachliche_richtigkeit (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| gpt-6.1-sol | 3.7 | 3.612–3.788 | claude-sonnet-5.5, gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gpt-6-luna | 3.525 | 3.4–3.638 | gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| claude-sonnet-5.5 | 3.375 | 3.175–3.575 | gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemini-3.8-flash | 2.8 | 2.6–3.0 | gemma4-12b, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemma4-31b-cloud | 2.6 | 2.4–2.8 | gpt-oss-20b, ministral-3-14b |
| gpt-oss-120b-cloud | 2.475 | 2.312–2.638 | ministral-3-14b |
| gemma4-12b | 2.45 | 2.275–2.65 | ministral-3-14b |
| qwen3.6-35b-a3b | 2.35 | 2.175–2.525 | ministral-3-14b |
| gpt-oss-20b | 2.3 | 2.138–2.462 | ministral-3-14b |
| ministral-3-14b | 2.0 | 2.0–2.0 | – |

## A2_lernfoerderlichkeit (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| claude-sonnet-5.5 | 3.875 | 3.8–3.95 | gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-6.1-sol, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| qwen3.6-35b-a3b | 3.625 | 3.449–3.8 | gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gpt-6.1-sol | 3.5 | 3.45–3.55 | gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gpt-6-luna | 3.312 | 3.225–3.4 | gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-oss-20b |
| gpt-oss-120b-cloud | 3.163 | 3.013–3.3 | gpt-oss-20b |
| gemini-3.8-flash | 3.15 | 3.025–3.3 | gpt-oss-20b |
| gemma4-12b | 3.125 | 3.025–3.225 | gpt-oss-20b |
| ministral-3-14b | 3.1 | 2.825–3.35 | gpt-oss-20b |
| gemma4-31b-cloud | 3.075 | 3.0–3.15 | gpt-oss-20b |
| gpt-oss-20b | 2.763 | 2.587–2.938 | – |

## A2_pruefkriterien (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| gpt-6.1-sol | 0.956 | 0.925–0.981 | gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| claude-sonnet-5.5 | 0.944 | 0.9–0.975 | gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemini-3.8-flash | 0.938 | 0.9–0.969 | gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| qwen3.6-35b-a3b | 0.912 | 0.863–0.954 | gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemma4-31b-cloud | 0.846 | 0.792–0.899 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemma4-12b | 0.835 | 0.773–0.889 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gpt-6-luna | 0.827 | 0.761–0.888 | gpt-oss-120b-cloud, gpt-oss-20b |
| ministral-3-14b | 0.737 | 0.659–0.807 | – |
| gpt-oss-120b-cloud | 0.735 | 0.658–0.807 | – |
| gpt-oss-20b | 0.68 | 0.606–0.754 | – |

## A2_zielgruppe (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| gemini-3.8-flash | 4.0 | 4.0–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemma4-31b-cloud | 4.0 | 4.0–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| claude-sonnet-5.5 | 3.987 | 3.962–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gpt-6-luna | 3.987 | 3.962–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemma4-12b | 3.975 | 3.925–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gpt-6.1-sol | 3.962 | 3.913–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| qwen3.6-35b-a3b | 3.875 | 3.775–3.975 | gpt-oss-120b-cloud, gpt-oss-20b |
| ministral-3-14b | 3.8 | 3.675–3.925 | gpt-oss-120b-cloud, gpt-oss-20b |
| gpt-oss-120b-cloud | 3.15 | 3.0–3.3 | gpt-oss-20b |
| gpt-oss-20b | 2.925 | 2.763–3.087 | – |

## A3_fachliche_richtigkeit (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| gpt-6.1-sol | 3.812 | 3.737–3.888 | claude-sonnet-5.5, gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gpt-6-luna | 3.8 | 3.7–3.888 | claude-sonnet-5.5, gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| claude-sonnet-5.5 | 3.625 | 3.438–3.788 | gemma4-12b, gemma4-31b-cloud, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemini-3.8-flash | 3.487 | 3.275–3.675 | gemma4-12b, gemma4-31b-cloud, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| qwen3.6-35b-a3b | 3.225 | 2.975–3.475 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemma4-12b | 3.138 | 2.837–3.4 | ministral-3-14b |
| gemma4-31b-cloud | 3.075 | 2.85–3.3 | gpt-oss-20b, ministral-3-14b |
| gpt-oss-120b-cloud | 2.913 | 2.725–3.087 | ministral-3-14b |
| gpt-oss-20b | 2.825 | 2.65–3.0 | – |
| ministral-3-14b | 2.55 | 2.3–2.8 | – |

## A3_lernfoerderlichkeit (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| claude-sonnet-5.5 | 4.0 | 4.0–4.0 | gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-6.1-sol, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemini-3.8-flash | 3.975 | 3.925–4.0 | gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-6.1-sol, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemma4-31b-cloud | 3.875 | 3.75–3.975 | gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gpt-6.1-sol | 3.862 | 3.788–3.925 | gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| qwen3.6-35b-a3b | 3.775 | 3.65–3.9 | gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemma4-12b | 3.725 | 3.475–3.925 | gpt-oss-20b, ministral-3-14b |
| gpt-6-luna | 3.612 | 3.513–3.7 | gpt-oss-20b, ministral-3-14b |
| gpt-oss-120b-cloud | 3.525 | 3.425–3.625 | gpt-oss-20b, ministral-3-14b |
| gpt-oss-20b | 3.337 | 3.188–3.487 | – |
| ministral-3-14b | 3.3 | 3.075–3.5 | – |

## A3_passung (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| claude-sonnet-5.5 | 4.0 | 4.0–4.0 | gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-6.1-sol, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemini-3.8-flash | 3.975 | 3.925–4.0 | gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gpt-6.1-sol | 3.95 | 3.9–3.987 | gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| qwen3.6-35b-a3b | 3.9 | 3.8–3.975 | gemma4-31b-cloud, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gpt-6-luna | 3.837 | 3.75–3.913 | gemma4-31b-cloud, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemma4-12b | 3.737 | 3.55–3.9 | gpt-oss-120b-cloud, gpt-oss-20b |
| gemma4-31b-cloud | 3.675 | 3.5–3.825 | gpt-oss-120b-cloud, gpt-oss-20b |
| ministral-3-14b | 3.625 | 3.45–3.8 | gpt-oss-20b |
| gpt-oss-120b-cloud | 3.45 | 3.375–3.538 | – |
| gpt-oss-20b | 3.312 | 3.15–3.463 | – |

## A3_pruefkriterien (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| claude-sonnet-5.5 | 0.944 | 0.894–0.981 | gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| qwen3.6-35b-a3b | 0.917 | 0.863–0.956 | gemini-3.8-flash, gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gpt-6.1-sol | 0.892 | 0.848–0.931 | gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemini-3.8-flash | 0.838 | 0.762–0.9 | gemma4-12b, gemma4-31b-cloud |
| gpt-6-luna | 0.825 | 0.762–0.881 | gemma4-12b, gemma4-31b-cloud, gpt-oss-20b |
| ministral-3-14b | 0.825 | 0.756–0.89 | gemma4-12b, gemma4-31b-cloud, gpt-oss-20b |
| gpt-oss-120b-cloud | 0.804 | 0.729–0.869 | gemma4-31b-cloud |
| gpt-oss-20b | 0.748 | 0.675–0.819 | gemma4-31b-cloud |
| gemma4-12b | 0.723 | 0.635–0.8 | – |
| gemma4-31b-cloud | 0.627 | 0.533–0.708 | – |

## A3_zielgruppe (n = 40 Items)

| Modell | Mittel | 95-%-Intervall | gesichert besser als |
| --- | --- | --- | --- |
| gemini-3.8-flash | 4.0 | 4.0–4.0 | gpt-6.1-sol, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| claude-sonnet-5.5 | 3.975 | 3.938–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemma4-12b | 3.975 | 3.925–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gpt-6-luna | 3.962 | 3.925–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemma4-31b-cloud | 3.95 | 3.875–4.0 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gpt-6.1-sol | 3.95 | 3.9–3.987 | gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| qwen3.6-35b-a3b | 3.85 | 3.725–3.95 | gpt-oss-120b-cloud, gpt-oss-20b |
| ministral-3-14b | 3.7 | 3.525–3.85 | gpt-oss-120b-cloud, gpt-oss-20b |
| gpt-oss-20b | 3.025 | 2.85–3.2 | – |
| gpt-oss-120b-cloud | 2.987 | 2.837–3.138 | – |

## A4_streng (n = 100 Items)

| Modell | Mittel | 95-%-Intervall | Wilson | gesichert besser als |
| --- | --- | --- | --- | --- |
| gpt-6.1-sol | 1 | 1.0–1.0 | 0.963–1.0 | claude-sonnet-5.5, gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemini-3.8-flash | 0.97 | 0.93–1.0 | 0.915–0.99 | gemma4-12b, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| claude-sonnet-5.5 | 0.95 | 0.9–0.99 | 0.888–0.978 | gemma4-12b, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gpt-6-luna | 0.95 | 0.9–0.99 | 0.888–0.978 | gemma4-12b, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| qwen3.6-35b-a3b | 0.94 | 0.89–0.98 | 0.875–0.972 | gemma4-12b, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| gemma4-31b-cloud | 0.92 | 0.86–0.97 | 0.85–0.959 | gpt-oss-20b, ministral-3-14b |
| gpt-oss-120b-cloud | 0.86 | 0.79–0.92 | 0.779–0.915 | gpt-oss-20b, ministral-3-14b |
| gemma4-12b | 0.85 | 0.78–0.92 | 0.767–0.907 | gpt-oss-20b, ministral-3-14b |
| gpt-oss-20b | 0.69 | 0.6–0.78 | 0.594–0.772 | – |
| ministral-3-14b | 0.6 | 0.5–0.69 | 0.502–0.691 | – |

## A4_streng_komplex (n = 60 Items)

| Modell | Mittel | 95-%-Intervall | Wilson | gesichert besser als |
| --- | --- | --- | --- | --- |
| gpt-6.1-sol | 1 | 1.0–1.0 | 0.94–1.0 | claude-sonnet-5.5, gemma4-12b, gemma4-31b-cloud, gpt-6-luna, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b, qwen3.6-35b-a3b |
| gemini-3.8-flash | 0.983 | 0.95–1.0 | 0.911–0.997 | gemma4-12b, gpt-oss-120b-cloud, gpt-oss-20b, ministral-3-14b |
| claude-sonnet-5.5 | 0.933 | 0.867–0.983 | 0.841–0.974 | gemma4-12b, gpt-oss-20b, ministral-3-14b |
| gemma4-31b-cloud | 0.917 | 0.833–0.983 | 0.819–0.964 | gemma4-12b, gpt-oss-20b, ministral-3-14b |
| gpt-6-luna | 0.917 | 0.85–0.983 | 0.819–0.964 | gpt-oss-20b, ministral-3-14b |
| qwen3.6-35b-a3b | 0.917 | 0.833–0.983 | 0.819–0.964 | gpt-oss-20b, ministral-3-14b |
| gpt-oss-120b-cloud | 0.833 | 0.733–0.917 | 0.72–0.907 | gpt-oss-20b, ministral-3-14b |
| gemma4-12b | 0.8 | 0.7–0.9 | 0.682–0.882 | gpt-oss-20b, ministral-3-14b |
| gpt-oss-20b | 0.617 | 0.483–0.733 | 0.49–0.729 | – |
| ministral-3-14b | 0.6 | 0.467–0.717 | 0.474–0.714 | – |

## A5_streng (n = 60 Items)

| Modell | Mittel | 95-%-Intervall | Wilson | gesichert besser als |
| --- | --- | --- | --- | --- |
| claude-sonnet-5.5 | 1 | 1.0–1.0 | 0.94–1.0 | ministral-3-14b |
| gpt-6-luna | 1 | 1.0–1.0 | 0.94–1.0 | ministral-3-14b |
| gpt-6.1-sol | 1 | 1.0–1.0 | 0.94–1.0 | ministral-3-14b |
| gpt-oss-120b-cloud | 1 | 1.0–1.0 | 0.94–1.0 | ministral-3-14b |
| gpt-oss-20b | 1 | 1.0–1.0 | 0.94–1.0 | ministral-3-14b |
| qwen3.6-35b-a3b | 1 | 1.0–1.0 | 0.94–1.0 | ministral-3-14b |
| gemini-3.8-flash | 0.983 | 0.95–1.0 | 0.911–0.997 | – |
| gemma4-12b | 0.983 | 0.95–1.0 | 0.911–0.997 | – |
| gemma4-31b-cloud | 0.983 | 0.95–1.0 | 0.911–0.997 | – |
| ministral-3-14b | 0.933 | 0.867–0.983 | 0.841–0.974 | – |
