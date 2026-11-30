# Wandel von Prozess v1 zu v2

Stand 29.11.2026, Branch `prozess-v2`. Grundlage für die schriftliche Arbeit. Jede Aussage hat eine Quelle im Repo. Kennzeichnung:

- **Fakt**: steht im Repo, in der Spec oder lässt sich aus den Daten nachrechnen.
- **Dokumentiert**: Motivation steht in Commit, Spec-Kommentar oder Kontextdokument.
- **Vermutung**: nicht belegt, von mir abgeleitet. Dazu jeweils eine offene Frage an Jan (Abschnitt 9).

Abkürzungen der Quellen: `spec` = `spec/spec.yaml` v0.5.0, `spec2` = `spec/spec_v2.yaml` v2.3.0, freigegeben 30.11.2026 (der Review bezog sich auf v2.1.0), `KD` = `docs/WI-Projekt_Zwischenpraesentation_Kontext_und_Plan.md`, `PM` = `docs/prozessmodelle_v1_v2.md`, `OP` = `docs/offene_punkte.md`, `RR` = `out/v2/review_report.md`.

---

## 1. Ausgangslage v1

**Zweck (Fakt).** Prototyp für die Zwischenpräsentation: Kann ein einzelner Agent im O2C-Prozess Ausnahmen erkennen und bearbeiten, und wo bringt er gegenüber festen Regeln einen Mehrwert (KD Abschnitt 2). Die Spec ist für den Pilot eingefroren (`spec` `meta.status: frozen_for_pilot`).

**Umfang (Fakt).**

| Grösse | v1 | Quelle |
|---|---|---|
| Happy Path | 8 Schritte | `spec` `process.happy_path` |
| Varianten | 3 (Auftrag ändern, Teillieferung, Zahlungserinnerung) | `spec` `process.allowed_variants` |
| Aktivitäten | 11 | PM Abschnitt 1 |
| Rollen | 5, Kundendienst ohne eigene Aktivität | PM Abschnitt 1 |
| Fallattribute | 9, keine Beträge ausser `order_value` | `spec` `case_attributes` |
| Ausnahmetypen | E2, E3, E5, E6, E7 | `spec` `exceptions` |
| Fälle, Events | 1000, 5905 | KD Abschnitt 8, `data/event_log.csv` |
| Verteilung | Happy Path 70 %, E2 6 %, E3 6 %, E5 4 %, E6 8 %, E7 6 % (300 Ausnahmen) | `spec` `data_generation.distribution` |
| Pilot | E2, E3, E6 (20 Fälle, k = 3), Zusatzlauf alle 80 E6 | `spec` `meta.pilot_scope`, `pilot` |
| Validierung | 43 von 43 | README «Daten in Kürze» |
| Tests | 44 | README, Stand vor v2 |

**Entscheide (Fakt, KD Abschnitt 14).** Fall = Auftrag, nicht objektzentriert. Synthetisches Log mit Ground Truth. Erkennung deterministisch, LLM nur für Interpretation und Auswahl. D1 ein Stichtag je Fall, D2 E3 mit drei zulässigen Mengen, D3 vage Ermessensrichtlinie, D4 Enthaltung = `unknown` + A6, D5 exakter Mengenvergleich. Tagesbasis für Fristen, Reihenfolge nach Zeitstempel (D-K3-2). Freitext als weicher Trigger. E7 vor E2/E3. Annahmen AN1 bis AN6.

**Bewusste Vereinfachungen und Gründe.**

| Vereinfachung | Grund | Art | Quelle |
|---|---|---|---|
| Ein Fall = ein Auftrag | Komplexität für Prototyp begrenzen | Dokumentiert | KD 14 (25.10.2026) |
| Pilot nur E2, E3, E6; E5, E7 nur Konzept | Zeit bis zur Zwischenpräsentation | Dokumentiert | KD 14 (31.10.2026) |
| Ein Stichtag je Fall | Einfachheit, eindeutige Ground Truth | Dokumentiert | KD 14 (D1) |
| Ausnahmequote 30 % | Jeder Typ soll genug Fälle für die Auswertung haben | Dokumentiert (nachträglich, 29.11.2026) | PM Abschnitt 4 |
| Nur 3 Varianten, keine Beträge, keine Verfügbarkeit, keine Rückabwicklung | nicht begründet | Vermutung: Umfang auf die drei Pilot-Typen zugeschnitten, die nur Kreditlimit, Liefertermin und Zahlungsziel brauchen | `spec` `process`, `case_attributes` |

**Grenzen von v1 (Fakt, KD Abschnitt 16).** Zirkuläre Evaluation (eigene Ausnahmen, eigene Regeln), Freitexte und Labeling von Claude, Restleakage über Eventanzahl und letzte Aktivität, Baseline in Kenntnis der Vorlagen, Prompt an Pilotfällen nachgeschärft, Mehrwert nur bei indirekten E6-Texten messbar, Reproduzierbarkeit bei T = 0 ohne Aussagekraft.

---

## 2. Anlass und Motivation für v2

| Aussage | Art | Quelle |
|---|---|---|
| v2 ist der «erweiterte Order-to-Cash-Prozess für die Schlussabgabe», parallel zu v1, ersetzt v1 nicht | Dokumentiert | `spec2` Kopfkommentar Zeile 2 bis 3; Commit `4f803ea` |
| Pilot, Demo und Folien bleiben auf v1 | Dokumentiert | `spec2` Zeile 3; README «Prozess v2» |
| Quote 18,5 % statt 30 %, «näher an der Praxis» | Dokumentiert, aber ohne Beleg: keine Studie gefunden | `spec2` Zeile 14; PM Abschnitt 4 «Ausnahmequote» |
| E8 und E9 standen seit der Erstfassung im Backlog (E8 «Unbekannte Abweichung, z. B. Stornierung nach Versand», E9 «Preisabweichung») | Fakt | KD Abschnitt 5.3; KD Änderungslog 0.1 (E1 bis E9) |
| E8 wird als Backlog-Fall «unbekannte Abweichung» übernommen, aber auf «Storno nach Versand» mit fester Aktion eingeengt. Seit v2.3.0 als `deterministic` geführt | Dokumentiert | `spec2` Kommentar bei E8; Entscheid A1 vom 30.11.2026 |
| E10 bis E12 sind neu, aus Fachwissen entworfen, ohne Quelle | Fakt | PM Abschnitt 4 «Ausnahmetypen»; OP B9 |
| Kausale Ketten «Ursache vor Symptom», der Agent soll die Ursache bearbeiten | Dokumentiert | `spec2` `multi_trigger_rationale` |
| E12 als Frühwarnung vor E3 | Dokumentiert | `spec2` E12 `note` |
| E3 schliesst Storno aus, «sonst Fehlalarm, sobald der Liefertermin verstreicht» | Dokumentiert | `spec2` E3 `change_v2` |
| Volle Evaluation war für 1000 Fälle (v1) bis Januar geplant | Fakt | KD Abschnitt 10 «Pilot» |
| Anlass für v2: Gewünscht war ein komplexerer, praxisnäherer Prozess, um die agentische Prozessautomatisierung weiter zu testen | Dokumentiert (Antwort Jan, 30.11.2026) | Q1 |
| Warum 2000 Fälle und 18,5 %: Die Quote ist die Summe der Einzelanteile je Typ, kein gesetzter Zielwert. Die Fallzahl sichert mindestens 20 Fälle je Typ (bei 1000 hätte E8 nur 10) | Nachträgliche Begründung aus dem Review, von Jan übernommen (30.11.2026) | `spec2` `distribution`; Q2 |
| Warum E10 bis E12 und nicht E1 oder E4: E10 bis E12 decken die neuen Prozessphasen ab (Zahlung, Retoure, Lager). E1 (fehlendes Pflichtattribut) widerspricht J5, die Erkennung bricht dann mit einem Fehler ab. E4 ist nur eine Zählregel | Nachträgliche Begründung aus dem Review, von Jan übernommen (30.11.2026) | KD Abschnitt 5.3; Q3 |

---

## 3. Änderungen im Überblick

| Bereich | v1 | v2 | Grund | Quelle |
|---|---|---|---|---|
| Prozess | 8 Schritte | 10 Schritte, neu Verfügbarkeitsprüfung und Zahlung zuordnen | Dokumentiert nur als Funktion («Lagerbestand prüfen», «Ausgleich des offenen Postens»), nicht als Motivation | `spec2` `process.happy_path` Kommentare |
| Varianten | 3 | 11 (neu: Mahnung Stufe 2, Ware nachbestellen, Wareneingang Lager, Reklamation, Retoure, Gutschrift, Rechnung korrigieren, Auftrag stornieren) | nicht belegt, Vermutung: Basis für E8 bis E12 | `spec2` `allowed_variants` |
| Rollen | 5, Kundendienst ohne Aktivität | 5, Kundendienst erfasst Reklamationen, Vertrieb storniert | Fakt | `spec2` `role_by_activity`; PM Abschnitt 2 |
| Aktivitäten | 11 | 21 | Fakt | PM Abschnitt 3 |
| Attribute | 9 | 13 (`restock_date`, `invoice_amount`, `credit_note_amount`, `paid_amount`, Stand Stichtag) | Grundlage für E9, E10, E12 (Fakt aus den Triggern) | `spec2` `case_attributes`, `snapshot.amounts` |
| Ausnahmetypen | E2, E3, E5, E6, E7 | dazu E8 bis E12, E3 geändert | siehe Abschnitt 4 | `spec2` `exceptions` |
| Verteilung, Quote | 30 %, 5 Typen, 40 bis 80 Fälle je Typ | 18,5 %, 10 Typen, 20 bis 80 Fälle je Typ | «näher an der Praxis» (ohne Beleg) | `spec2` `data_generation`; PM 4 |
| Fallzahl | 1000, 5905 Events | 2000, 16'393 Events (v2.1.0: 16'110) | nicht belegt (Q2) | `out/v2/generation_report.md` |
| Varianten im Happy Path | 25 % | 30 % | nicht belegt | `src/generate_log.py` GEN `hp`; `src/generate_log_v2.py` GEN2 `hp` |
| Grenzfälle | 35 (E2, E3, E6) | 82 (E2, E3, E6, E9, E10, E11, E12), seit v2.2.0 dazu 24 Negativfälle (Retoure vor Rechnung, Storno bei Nachbestellung) | Fakt, je neuer Schwelle ein Grenzfall, je Ausschlussregel ein Negativfall | `out/v2/generation_report.md` Nr. 30 |
| Erkennung | `src/detect.py`, Priorität E5 > E6 > E2 > E3, «kommt im Log nicht vor» | `src/detect_v2.py`, Priorität E8 > E5 > E11 > E9 > E10 > E6 > E2 > E3 > E12, im Log 55 Mehrfachtrigger (v2.1.0: 52) | Ursache vor Symptom (dokumentiert) | `spec` `multi_trigger_priority`; `spec2` dito |
| Ground Truth | ein Typ je Fall, Zielrollen Kundendienst, Credit Management, Buchhaltung | ein Typ je Fall, zusätzlich Ketten über `generator_tag` `chain_e6`, Zielrolle Vertrieb neu | Fakt | `spec2` `ground_truth_schema`; `src/validate_log_v2.py:135` |
| Validierung | `src/validate_log.py`, eigene dritte Triggerimplementierung, Mutanten in `src/detect_checks.py`, 43 Prüfungen | `src/validate_log_v2.py` nutzt `detect_v2.evaluate`, keine Mutanten, 32 Prüfungen; seit v2.2.0 36, davon eine Prüfung, ob die Regeln aus v2.1.0 über Fälle entscheiden | nicht begründet; die Folge ist mehr Zirkularität (RR R1) | `src/validate_log_v2.py:5-7` |
| Tests | 44 (Agent-Kern, Demo) | 13 v2-Tests, nach diesem Review 83 v2-Tests (gesamt 127), nach J2 und J5 93 (gesamt 137), nach J1 95 (gesamt 139) | Fakt | `tests/test_detect_v2.py`, `tests/test_detect_v2_spec.py` |
| Agent, Baseline, Metriken, Pilot | vorhanden | noch nicht | Dokumentiert: folgt nach Freigabe | `spec2` Zeile 15; OP C1 bis C4 |

---

## 4. Änderungen je Ausnahmetyp

| Typ | Status | Definition und Trigger (`spec2`) | Aktionen | Begründung | Abgrenzung |
|---|---|---|---|---|---|
| E2 Kreditlimit | unverändert | `order_value + open_items > credit_limit` | A6 Credit Management | wie v1 | keine Stadiumsbedingung (AN2), kann formal mit jedem Typ zusammenfallen, unterliegt E8, E5, E11, E9, E10, E6 |
| E3 Lieferverzögerung | geändert | Frist < 2 Tage, kein `Versenden`, **kein `Auftrag stornieren`** | A4, A2, A4+A2 | Dokumentiert: sonst Fehlalarm, sobald der Termin eines stornierten Auftrags verstreicht. Wirkung im Log: 51 Fälle (v2.2.0: 49) würden ohne Ausschluss fälschlich auslösen (RR Abschnitt 5) | vor E12 (Termin droht unmittelbar); Teillieferung zählt nicht als Versand (RR R5) |
| E5 Rechnung vor Versand | unverändert | erste Rechnung vor erstem Versand oder ohne Versand | A6 Buchhaltung + A7 | wie v1, weiter nur Konzept | Priorität 2, vor allen Zahlungsthemen |
| E6 Zahlungsverzug | unverändert | Rechnungsdatum + Zahlungsziel < Stichtag, kein Zahlungseingang | je Freitext-Kategorie | wie v1; neu kann Mahnung Stufe 2 im Verlauf stehen | unterliegt E8, E5, E11, E9 (Symptom). Mit E10 unvereinbar |
| E7 Zielkonflikt | unverändert | E2 und E3 | offen (Labeling) | wie v1 | Rang gegenüber E5, E12 in der Spec offen (RR R8) |
| E8 Storno nach Versand | neu (Backlog) | erstes Storno nach erstem Versand oder erster Teillieferung | A6 Vertrieb | Dokumentiert: Ware ist unterwegs, Vertrieb klärt Rücksendung oder Rücknahme der Stornierung | höchste Priorität; bis v2.2.0 als `judgement` geführt, aber mit fester Aktion (RR R13), seit v2.3.0 `deterministic` |
| E9 Preisabweichung | neu (Backlog) | `invoice_amount > 0` und Abweichung > 1 CHF, seit v2.1.1 nur mit `Rechnung stellen` | A5 Buchhaltung, A5+A2 | Dokumentiert: Rechnung korrigieren | Ursache für E6 und E10; nach `Rechnung korrigieren` gilt der korrekte Betrag |
| E10 Unterzahlung | neu | Zahlungseingang und Rechnung − Gutschrift − Zahlung > 1 CHF | A1 | Dokumentiert: Grund beim Kunden anfragen (Skonto, Abzug, Teilzahlung) | berücksichtigt die Gutschrift; unterliegt E9 |
| E11 Retoure ohne Gutschrift | neu | Rechnung vor der letzten Retoure, keine Gutschrift danach, mehr als 10 Tage | A5 Buchhaltung, A5+A2, A5+A4, A5+A4+A2 (seit v2.3.0; bis v2.2.0 A4, A4+A2) | Dokumentiert: Gutschrift setzt Rechnung voraus | Ursache für E6 («Kunde hält Zahlung bis zur Gutschrift zurück», `src/generate_log_v2.py:659`) |
| E12 Verfügbarkeitsengpass | neu | Nachbestellung, kein Wareneingang, kein Versand, kein Storno, `restock_date >= promised_delivery_date` | A2, A2+A4 | Dokumentiert: Frühwarnung vor E3, Kunde vorab informieren | letzte Priorität; Durchlaufzeit nach Wareneingang nicht berücksichtigt (RR R6) |

---

## 5. Verlauf innerhalb von v2: v2.0.0 bis v2.2.0

| | v2.0.0 | v2.1.0 | Quelle |
|---|---|---|---|
| Commit, Datum | `4f803ea`, 23.11.2026 13:22 (Spec-Stand 22.11.2026) | `7e41d45`, 23.11.2026 14:20 | `git log` |
| E8 | Storno nach erstem `Versenden` | auch nach erster `Teillieferung` | Diff `spec2` |
| E11 | Retoure ohne spätere Gutschrift, > 10 Tage | zusätzlich: erste Rechnung vor der letzten Retoure | Diff `spec2` |
| E12 | Nachbestellung, kein Versand, Restock ≥ Termin | zusätzlich: kein Wareneingang, kein Storno | Diff `spec2` |
| Generator | 30 % der E11 mit Reklamation nach Versand (vor Rechnung) | alle E11 mit Reklamation nach Rechnung | Diff `src/generate_log_v2.py` |
| Events | 16'102 | 16'110 | Commit-Nachrichten |
| Geänderte Fälle | | 30, alle E11 (in allen drei Dateien nachgezählt) | RR Abschnitt 3 |
| E11 im Log | 8 Fälle mit Retoure vor Rechnung, Ketten E11+E6: 3, Freitext 0 %, 8,7 Events | 0, 12, 10 %, 9,0 | `git show 4f803ea:data/v2/ground_truth.csv`; Generation Report |
| Tests | 10 v2-Tests | 13 v2-Tests | Commit-Nachrichten |

**Grund (Dokumentiert).** E8: «auch dann ist bereits Ware beim Kunden». E11: «Gutschrift setzt eine Rechnung voraus. Retoure vor der Rechnung ist kein E11 (dort ist die Rechnung anzupassen)». E12: «Ware da, kein Engpass» und Storno (`spec2` Kopfkommentar und `note`-Felder).

**Wirkung auf die Daten (Fakt).** Nur die E11-Präzisierung ändert Daten, und zwar über den Generator (die Fälle mit Retoure vor Rechnung wurden entfernt, nicht als Negativfälle behalten). Die neuen Bedingungen bei E8 und E12 und die Rechnungsbedingung bei E11 entscheiden in den Daten über keinen einzigen Fall (Mutanten mit 0 Abweichungen, RR R2). Sie sind nur durch Unit-Tests abgesichert.

**v2.1.1 (Fakt).** Klarstellung nach dem Review, Entscheide J2 und J5 vom 29.11.2026, Commit `032c9c0`. Teillieferung zählt nur bei E8 als Versand, bei E3, E5 und E12 nur `Versenden` (`detection.partial_delivery`, Annahme). E7 geht allen Typen vor (`detection.precedence`). E9 verlangt zusätzlich `Rechnung stellen` im Log bis `now`. Leere Pflichtfelder führen zu einem Fehler, leere Beträge gelten als 0 (`detection.missing_values`). Wirkung auf die Daten: keine (bytegleich, Erkennungen unverändert). Wirkung auf die Erkennung: nur bei `now` vor der Rechnung (E9) und bei unvollständigen Fällen (Fehler statt stiller 0).

**v2.2.0 (Fakt).** Neue Daten nach Entscheid J1 vom 29.11.2026, Commits `a516293` und `f9d6e1d` vom 30.11.2026. Nur `data_generation` und Generator, Trigger unverändert. Die Fälle mit Retoure vor der Rechnung, die v2.1.0 aus E11 entfernt hatte, kommen als Negativfälle im Happy Path zurück (12, Ground Truth `none`). Dazu Storno bei offener Nachbestellung (12), E8 nach Teillieferung (6), E3 mit verspätetem Wareneingang, Teillieferung ohne Versand in E3 (11) und E12 (5), neue Varianten auch in E-Typen. Wirkung: Alle Präzisierungen aus v2.1.0 und die Annahme zur Teillieferung entscheiden jetzt über 6 bis 16 Fälle (RR Abschnitt 5). Events 16'393, Ketten 25 (E11+E6 14, E9+E6 7, E8+E6 4). Alle 2000 Fälle sind neu gezogen, Fall-IDs aus v2.1.0 sind nicht mehr vergleichbar.

**Anlass (Vermutung).** Selbstprüfung des ersten Entwurfs eine Stunde später, nicht durch Jan. Die Commits stammen von Gruppenkonten, nicht von Jans Konto (`git log --format='%an'`). Frage Q5.

---

## 6. Methodische Folgen

| Thema | Folge | Art | Quelle |
|---|---|---|---|
| Gültigkeit v1 | Pilot, E6-Zusatzlauf, Baseline, K5 und Demo bleiben für v1 gültig: `spec`, `data/` und `out/` ohne `v2` sind unverändert (`git diff main --stat` zeigt nur v2-Dateien und Doku) | Fakt | Commit `4f803ea`; dieser Review |
| Übertragbarkeit | v1-Ergebnisse gelten nicht für v2: anderer Prozess, andere Verteilung, Agent-Prompt und Schema kennen nur E2 bis E7 (`spec` `agent_output_schema`) | Fakt | `spec` `agent_output_schema` |
| Vergleichbarkeit E6 | Trigger und Freitext-Vorlagen von E6 sind gleich (`data/freitext_vorlagen.yaml` unverändert), 80 Fälle je 20 pro Kategorie wie in v1. E6 ist der am besten vergleichbare Typ, aber nicht bytegleich (anderer Verlauf, andere Fälle) | Fakt | `spec2` `data_generation.free_text`; Validierung Nr. 28 |
| Anteil Ermessen | v1: E6 + E7 = 140 von 300 Ausnahmen (46,7 %). v2: E6 + E7 = 110 von 370 (29,7 %). E8 ist in der Spec Ermessen (dann 130, 35,1 %), zählt in der Auswertung aber als deterministisch (J4). Mehr deterministische Typen, bei denen die Baseline per Konstruktion richtig liegt | Fakt (gerechnet) | `spec` und `spec2` `distribution` |
| Mehrwert des Agenten | messbar weiter nur bei E6 (und E7 nach Labeling). E8 hat eine feste Aktion und zählt in der Auswertung als deterministisch (J4). E9 bis E12 sind deterministisch | Fakt aus der Spec; Entscheid J4; RR R13 | `spec2` `exceptions` |
| Quote | Precision und Fehlalarmquote hängen von der Quote ab, Recall und Aktionskorrektheit je Typ kaum. Sensitivität ist geplant | Dokumentiert | PM Abschnitt 5; OP E1 bis E5 |
| Ketten | 25 Fälle (v2.1.0: 22) mit zwei Triggern (Ursache und E6). Die Auswertung muss festlegen, ob ein Agent, der E6 statt der Ursache nennt, falsch liegt | Vermutung (Regel fehlt noch) | `spec2` `intended_chains`; OP C4 |
| Zirkularität | stärker als in v1: Die Validierung nutzt die Erkennung selbst, Mutanten fehlten. Mit diesem Review gibt es ein zweites Orakel als Test, aber vom selben Autor | Fakt | RR R1 |
| Leakage | In v2.1.0 verrieten Spur und Variantenmix bei E11, E12 und dem Happy Path den Typ. Seit v2.2.0 hat jeder Ausnahmetyp mindestens 4 Spuren (häufigste höchstens 60 %), jede Variante kommt auch in Ausnahmefällen vor. Für die deterministische Erkennung ohne Wirkung, für eine Auswertung des Agenten ohne vorgegebenen Typ (Variante b) relevant | Fakt | RR R3, R4; Validierung Nr. 33, 34 |
| Aussagekraft | v2 erhöht die Prozessvielfalt. Seit v2.2.0 prüfen die Daten die Regeln aus v2.1.0 (RR Abschnitt 5). Weiter kommen 29 von 33 möglichen Triggerpaaren nicht vor | Fakt | RR R2, R10 |

---

## 7. Entscheide und Annahmen

**7.1 Entscheide und Annahmen zu v2 (aus Spec, Commits und Review)**

| Nr | Entscheid oder Annahme | Status | Quelle |
|---|---|---|---|
| W1 | v2 parallel zu v1, v1 bleibt bytegleich | entschieden (im Commit umgesetzt), Freigabe der Spec offen | entschieden (im Commit umgesetzt), Spec freigegeben 30.11.2026 (A1) | Commit `4f803ea`; OP A1 |
| W2 | Ausnahmequote 18,5 % | Vorschlag | freigegeben mit der Spec 30.11.2026 (A1), Begründung Q2 | `spec2`; OP B1 |
| W3 | Aktionsmengen E8 bis E12 | Vorschlag | freigegeben 30.11.2026 (A2), E11 neu mit A5 an Buchhaltung | `spec2`; OP A2 |
| W4 | Auswertungsumfang E2, E3, E6, E8 bis E12 | Vorschlag | freigegeben 30.11.2026 (A3), E5 und E7 nicht ausgewertet (A4) | `spec2` `meta.evaluated_types`; OP A3, A4 |
| W5 | Priorität Ursache vor Symptom | Vorschlag | freigegeben mit der Spec 30.11.2026 (A1) | `spec2` `multi_trigger_priority` |
| W6 | Beträge als Stand am Stichtag (0, wenn das Event fehlt) | Annahme | `spec2` `snapshot.amounts` |
| W7 | Teillieferung zählt bei E8 als Versand, bei E3, E5, E12 nicht | entschieden und umgesetzt 29.11.2026 (J2): Annahme in `spec2` v2.1.1 `detection.partial_delivery` | `spec2`; RR R5, J2 |
| W8 | E7 vor allen Typen | entschieden und umgesetzt 29.11.2026 (J2, `detection.precedence`) | RR R8, J2 |
| W9 | E12 ohne Durchlaufzeit nach Wareneingang, E9 auch auf abgeschlossenen Fällen | entschieden 29.11.2026 (J3): Limitation, dokumentiert 30.11.2026 in PM Abschnitt 4 | RR R6, R14, J3 |
| W10 | Neue Varianten nur im Happy Path und in einzelnen Typen | entschieden 29.11.2026 und umgesetzt 30.11.2026 (J1): Daten v2.2.0 | RR R2, R3, R4, R15, J1 |
| W11 | Generator-Parameter ausserhalb der Spec (GEN2) | Annahme | `src/generate_log_v2.py:41-70` |
| W12 | E8 in der Auswertung als deterministisch | entschieden 29.11.2026 (J4), dokumentiert 30.11.2026 in PM Abschnitt 4; Spec-Typ seit v2.3.0 `deterministic` (A1) | RR R13, J4 |
| W13 | E9 an `Rechnung stellen` binden | entschieden und umgesetzt 29.11.2026 (J2, E9-Trigger v2.1.1) | RR R9, J2 |
| W14 | Fehlende Felder in `detect_v2` mit Fehler statt 0 | entschieden und umgesetzt 29.11.2026 (J5, `detection.missing_values`, `detect_v2` v0.3) | RR R11, J5 |
| W15 | Commit-Historie mit Attribution bleibt | entschieden 29.11.2026 (J6) | RR R19, J6 |

**7.2 Punkte aus `docs/offene_punkte.md` (unverändert übernommen, Stand vor diesem Review)**

| Nr | Punkt | Prio | Status |
|---|---|---|---|
| A1 | Freigabe von `spec_v2.yaml` (v2.1.0) durch Jan. Die Spec ist Entwurf. | P1 | offen |
| A2 | Aktionsmengen E8 bis E12 sind Vorschläge und brauchen eine Freigabe | P1 | offen |
| A3 | Auswertungsumfang v2: Vorschlag E2, E3, E6, E8 bis E12. E5 und E7 bleiben Konzept | P1 | offen |
| A4 | E5 und E7: Entscheid, ob sie in v2 evaluiert werden (v1: nein, E7 ohne Ground Truth) | P2 | offen |
| B1 | Ausnahmequote 18,5 % ist ein Designentscheid ohne Studie. In der Doku als Annahme ausweisen (steht in `docs/prozessmodelle_v1_v2.md`, Abschnitt 4) | P1 | erledigt 29.11.2026 |
| B2 | APQC-Median 88 % Perfect Order Rate im Original prüfen. Bisher nur über Umbrex belegt, APQC-Seite war nicht abrufbar (HTTP 403) | P2 | offen |
| B3 | McKinsey-Artikel «Finding hidden value with order-to-cash optimization» lesen, bevor Zahlen zitiert werden (Abruf scheiterte) | P3 | offen |
| B4 | KIT-Dokument (Fleig, Augenstein, Maedche): Titel, Jahr, Venue ergänzen. Das PDF mit 8 Seiten war nicht lesbar | P3 | offen |
| B5 | Kääriä und Shamsuzzoha (2024), IJPPM 73(11), S. 161–189: exakte Seitenzahl je Wert in der PDF-Fassung nachtragen (46 %, 12 manuelle Änderungen, 97 %, 2,8). Bisher nur Abschnittsnummern | P2 | offen |
| B6 | Branchenwerte zu Auftragsänderungen, Retouren, Rechnungsstreit, Unterzahlung: keine Quelle gefunden. Suche in BPM- und CAiSE-Proceedings oder APQC-Daten | P3 | offen |
| B7 | Abgleich mit SAP Best Practices («Sales from Stock»): keine prüfbare Schrittliste gefunden. Als Ergänzung zum UiPath-Abgleich | P3 | offen |
| B8 | Wissenschaftliche Absicherung des Prozessmodells (UiPath ist Anbieterdokumentation). Mögliche Quelle: Standardwerk zur Prozessmodellierung, nicht recherchiert | P3 | offen |
| B9 | Ausnahmetypen E8 bis E12 haben keine Quelle, sie sind aus Fachwissen entworfen. In der Doku offengelegt, optional belegen | P3 | offen |
| B10 | Abgleich v2 mit UiPath-Referenzmodell | P1 | erledigt 29.11.2026 |
| C1 | Pilot-Stichprobe für v2 | P1 | offen |
| C2 | Baseline für v2 (neue Typen E8 bis E12) | P1 | offen |
| C3 | Agent-Prompt und Output-Schema für die neuen Typen (`exception_type`-Enum, Zuordnung Typ zu Aktionen) | P1 | offen |
| C4 | Metriken und Auswertungsregeln für v2 (`metrics`, Bewertungsumfang) | P1 | offen |
| C5 | Die Lücke Down payment (Anzahlung) ist in v2 nicht abgebildet. Entscheid: bewusst weglassen und in der Doku erwähnen, oder aufnehmen | P3 | offen |
| C6 | `Zahlung zuordnen` entspricht nur teilweise dem Referenzmodell (Buchhaltungsbeleg bei Fakturierung). Dokumentiert, ggf. Name oder Beschreibung schärfen | P3 | offen |
| D1 | E5: Rechnung wenige Stunden vor Versand am selben Tag (20 von 40 E5-Fällen) ist fachlich ein schwacher Verstoss. Vor einer Umsetzung klären | P3 | offen |
| D2 | E5: Soll A7 (Fall sperren) auch nach Versand fragwürdig | P3 | offen |
| D3 | E7: Labeling durch mindestens eine menschliche Person, sonst zirkulär (LLM gegen LLM). `allowed_action_sets` ist TBD | P2 | offen |
| D4 | E6-Labeling: Stand «simuliert», Claude und Keyword-Klassifikator, nicht unabhängig. Nächste Iteration mit zwei externen Modellen (`prompts/extern/`) | P3 | offen |
| D5 | Freitext-Vorlagen: externe Revision der 40 Vorlagen steht aus (20 von 40 mit `claude-rev1` überarbeitet) | P3 | offen |
| E1 | Daten v2 mit zweiter und dritter Quote erzeugen (rund 12 % und 30 %), in eigenen Ordnern, `data/v2/` bleibt unverändert | P3 | geplant |
| E2 | Metriken von Baseline und Agent je Quote vergleichen, je Typ | P3 | geplant, setzt C1 bis C4 voraus |
| E3 | Bei 12 % sind kleine Typen sehr klein (E8 etwa 11 Fälle bei 2000). `n_cases` auf 4000 erhöhen oder Konfidenzintervalle ausweisen | P3 | zu entscheiden |
| E4 | Validierung «Anzahl pro Typ exakt» muss je Lauf gegen die jeweilige Spec laufen | P3 | zu prüfen |
| E5 | Umfang der Agentenläufe festlegen (feste Stichprobe je Typ statt aller Fälle), da das lokale Modell langsam ist | P3 | zu entscheiden |
| F1 | `docs/prozessmodelle_v1_v2.md` und diese Datei committen | P2 | erledigt 29.11.2026 (b2a6a2d) |
| F2 | Mermaid-Diagramme als SVG oder PNG rendern für Word und Folien (Mermaid-CLI per `npx`, braucht Chromium) | P3 | offen, wartet auf Entscheid |
| F3 | Commit-Konvention: keine Claude-Attribution in Commits und PRs (siehe Memory). Commit `b2a6a2d` ohne Attribution | P2 | erledigt 29.11.2026 |
| F4 | Review von v2, Tests und Dokumentation des Wandels v1 zu v2: Prompt in `docs/prompt_v2_review_und_wandel.md`, Ausführung steht aus | P1 | Prompt bereit |

Die neuen Punkte aus diesem Review stehen in `docs/offene_punkte.md` (Abschnitte G und H).

---

## 8. Hinweise für die schriftliche Arbeit

1. **Designentscheid Quote.** 30 % gegen 18,5 % als bewusste Annahme ohne Studie, mit Plan zur Sensitivität. Tabelle: PM Abschnitt 3 (Vergleich), PM Abschnitt 5 (Quotenläufe).
2. **Referenzabgleich.** Kern deckt sich mit dem UiPath-Modell, Nachbestellung liegt ausserhalb von «Sales from Stock», Anbieterdokumentation statt wissenschaftlicher Quelle. Tabelle: PM Abschnitt 4 «Abgleich».
3. **Kausale Ketten und Priorität.** Ursache vor Symptom als Gestaltungsprinzip, 25 Kettenfälle (v2.2.0), 29 mögliche, aber nicht erzeugte Paare. Quelle: `spec2` `multi_trigger_rationale`; RR R10.
4. **Zirkularität.** Gleicher Autor für Spec, Generator, Erkennung und Tests; in v2 zusätzlich Validierung über die Erkennung. Gegenmassnahme: Spec-Orakel und Mutanten, Grenze bleibt. Tabelle: RR Abschnitt 5 (Mutanten auf Daten und Tests).
5. **Leakage-Vorsorge.** v1-Regel (Varianten und Rauschen auch in E-Typen) griff in v2.1.0 nur teilweise, v2.2.0 behebt das (Validierung Nr. 33, 34). Zahlen: RR R3, R4; Generation Report v2 «Letzte Aktivität zum Stichtag je Typ».
6. **Iteratives Vorgehen.** v2.0.0 zu v2.1.0 als Beispiel für Präzisierung von Regeln nach Selbstprüfung, mit dem Befund, dass die Präzisierung die Daten nicht prüft. Review, Klarstellung (v2.1.1) und neue Daten (v2.2.0) schliessen die Lücke, messbar an den Datenmutanten. Tabelle: Abschnitt 5 dieses Dokuments, RR Abschnitt 5.
7. **Verschiebung von Ermessen zu Regeln.** Anteil Ermessen sinkt von 46,7 % auf 29,7 % (E8 als deterministisch gezählt, J4). Bedeutung für die Hauptfrage (Mehrwert gegenüber festen Regeln). Abschnitt 6 dieses Dokuments.
8. **Abbildungen.** Mermaid-Diagramme v1 und v2 (PM Abschnitte 1 und 2, Rendering offen: OP F2), Tabelle «Ausnahmen v2» (PM Abschnitt 2), Testmatrix (RR Abschnitt 6).
9. **Vereinfachungen als Limitation (J3).** E12 ohne Durchlaufzeit (11 Grenzfälle wären fachlich verspätet), E9 und E5 auch auf abgeschlossenen Fällen (14 von 40, 12 von 20). Quelle: PM Abschnitt 4.

---

## 9. Offene Fragen an Jan

| Nr | Frage | Warum relevant |
|---|---|---|
| Q1 | Was war der Anlass für v2 (Rückmeldung zur Zwischenpräsentation, Dozent, Gruppe, eigene Einsicht)? Welche Schwäche von v1 sollte v2 beheben? | Abschnitt 2, Motivation nicht belegt |
| Q2 | Warum 2000 Fälle und warum genau 18,5 % (Summe der Einzelanteile oder Zielwert)? | Abschnitt 2 und 3 |
| Q3 | Warum E10 bis E12 und nicht E1 oder E4 aus dem Backlog? | Abschnitt 2 |
| Q4 | Bleibt v1 in der Arbeit als Iteration 1 (Pilot) und v2 als Iteration 2? | Abschnitt 6, Struktur der Arbeit |
| Q5 | Wer hat v2 erstellt und geprüft (Commits von Gruppenkonten), und was war der Anlass für v2.1.0 eine Stunde nach v2.0.0? | Abschnitt 5, Rollen in der Gruppe |

**Antworten (Jan, 30.11.2026)**

- **Q1:** Gewünscht war ein komplexerer, praxisnäherer Prozess, um die agentische Prozessautomatisierung weiter zu testen. Eingetragen in Abschnitt 2.
- **Q2:** Begründung aus dem Review übernommen: 18,5 % ist die Summe der Einzelanteile, 2000 Fälle sichern mindestens 20 Fälle je Typ.
- **Q3:** Begründung aus dem Review übernommen: E10 bis E12 decken Zahlung, Retoure und Lager ab. E1 widerspricht J5, E4 ist nur eine Zählregel.
- **Q4:** Ja. v1 ist Iteration 1 (Pilot, Zwischenpräsentation), v2 ist Iteration 2 (Schlussabgabe).
- **Q5:** Empfehlung übernommen: Rollen in der Arbeit kurz nennen. Fakt aus `git log`: v2.0.0 über das Konto `vumin001`, v2.1.0 über `minhsang-03` (beide 23.11.2026). Review, v2.1.1 bis v2.3.0 und Freigabe durch Jan (29. und 30.11.2026). Gruppe: Jan Tkac, Minh Sang Vu, Andrin Rüedi. Offen: welches Konto zu welcher Person gehört und wer v2.0.0 und v2.1.0 geprüft hat. Der Anlass für v2.1.0 bleibt Vermutung (Selbstprüfung).
