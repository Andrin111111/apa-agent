# Offene Punkte

Stand: 01.12.2026 (Zwischenpräsentation gehalten, Review v2 umgesetzt, Spec v2.3.0 freigegeben, Fragen Q1 bis Q5 beantwortet), Branch `prozess-v2`. Nächster Schritt: Prompt mit Plan für C4 bis C1 (siehe `README.md`, «Aktueller Stand und nächste Schritte»). Die Liste wird bei jedem Schritt nachgeführt. Erledigte Punkte bleiben mit Datum stehen.

Priorität: **P1** blockiert die Schlussabgabe, **P2** wichtig für die Qualität, **P3** nice-to-have.

## A. Freigaben und Entscheide

| # | Punkt | Prio | Status |
|---|---|---|---|
| A1 | Freigabe von `spec_v2.yaml` (v2.2.0) durch Jan. Die Spec ist Entwurf. | P1 | erledigt 30.11.2026 (v2.3.0, E8 deterministisch) |
| A2 | Aktionsmengen E8 bis E12 sind Vorschläge und brauchen eine Freigabe | P1 | erledigt 30.11.2026 (E11 neu A5 an Buchhaltung, A4 und A2 nur zusätzlich) |
| A3 | Auswertungsumfang v2: Vorschlag E2, E3, E6, E8 bis E12. E5 und E7 bleiben Konzept | P1 | erledigt 30.11.2026 (E2, E3, E6, E8 bis E12) |
| A4 | E5 und E7: Entscheid, ob sie in v2 evaluiert werden (v1: nein, E7 ohne Ground Truth) | P2 | erledigt 30.11.2026 (beide nicht ausgewertet, bleiben Konzept) |

## B. Quellen und Belege (Dokumentation)

| # | Punkt | Prio | Status |
|---|---|---|---|
| B1 | Ausnahmequote 18,5 % ist ein Designentscheid ohne Studie. In der Doku als Annahme ausweisen (steht in `docs/prozessmodelle_v1_v2.md`, Abschnitt 4) | P1 | erledigt 29.11.2026 |
| B2 | APQC-Median 88 % Perfect Order Rate im Original prüfen. Bisher nur über Umbrex belegt, APQC-Seite war nicht abrufbar (HTTP 403) | P2 | offen, vor dem Schreiben erledigen (Entscheid 30.11.2026) |
| B3 | McKinsey-Artikel «Finding hidden value with order-to-cash optimization» lesen, bevor Zahlen zitiert werden (Abruf scheiterte) | P3 | optional (Entscheid 30.11.2026) |
| B4 | KIT-Dokument (Fleig, Augenstein, Maedche): Titel, Jahr, Venue ergänzen. Das PDF mit 8 Seiten war nicht lesbar | P3 | optional (Entscheid 30.11.2026) |
| B5 | Kääriä und Shamsuzzoha (2024), IJPPM 73(11), S. 161–189: exakte Seitenzahl je Wert in der PDF-Fassung nachtragen (46 %, 12 manuelle Änderungen, 97 %, 2,8). Bisher nur Abschnittsnummern | P2 | offen, vor dem Schreiben erledigen (Entscheid 30.11.2026) |
| B6 | Branchenwerte zu Auftragsänderungen, Retouren, Rechnungsstreit, Unterzahlung: keine Quelle gefunden. Suche in BPM- und CAiSE-Proceedings oder APQC-Daten | P3 | optional (Entscheid 30.11.2026) |
| B7 | Abgleich mit SAP Best Practices («Sales from Stock»): keine prüfbare Schrittliste gefunden. Als Ergänzung zum UiPath-Abgleich | P3 | optional (Entscheid 30.11.2026) |
| B8 | Wissenschaftliche Absicherung des Prozessmodells (UiPath ist Anbieterdokumentation). Mögliche Quelle: Standardwerk zur Prozessmodellierung, nicht recherchiert | P3 | optional (Entscheid 30.11.2026) |
| B9 | Ausnahmetypen E8 bis E12 haben keine Quelle, sie sind aus Fachwissen entworfen. In der Doku offengelegt, optional belegen | P3 | optional (Entscheid 30.11.2026), Herkunft in der Doku offengelegt |
| B10 | Abgleich v2 mit UiPath-Referenzmodell | P1 | erledigt 29.11.2026 |

## C. Prozess v2: fehlende Bausteine

Laut `README.md` noch nicht vorhanden:

| # | Punkt | Prio | Status |
|---|---|---|---|
| C1 | Pilot-Stichprobe für v2 | P1 | offen |
| C2 | Baseline für v2 (neue Typen E8 bis E12) | P1 | offen |
| C3 | Agent-Prompt und Output-Schema für die neuen Typen (`exception_type`-Enum, Zuordnung Typ zu Aktionen) | P1 | offen |
| C4 | Metriken und Auswertungsregeln für v2 (`metrics`, Bewertungsumfang). Vorgaben: Umfang E2, E3, E6, E8 bis E12 (A3), E8 deterministisch (J4), Ketten mit E6 regeln (wandel Abschnitt 6). Reihenfolge: C4, C3, C2, C1 | P1 | offen |
| C5 | Die Lücke Down payment (Anzahlung) ist in v2 nicht abgebildet. Entscheid: bewusst weglassen und in der Doku erwähnen, oder aufnehmen | P3 | entschieden 30.11.2026: bewusst weggelassen, begründet in `docs/prozessmodelle_v1_v2.md` Abschnitt 4 |
| C6 | `Zahlung zuordnen` entspricht nur teilweise dem Referenzmodell (Buchhaltungsbeleg bei Fakturierung). Dokumentiert, ggf. Name oder Beschreibung schärfen | P3 | entschieden 30.11.2026: so lassen, dokumentiert |

## D. Geerbte offene Punkte aus v1 (`spec.yaml`)

| # | Punkt | Prio | Status |
|---|---|---|---|
| D1 | E5: Rechnung wenige Stunden vor Versand am selben Tag (20 von 40 E5-Fällen) ist fachlich ein schwacher Verstoss. Vor einer Umsetzung klären | P3 | erledigt 30.11.2026: E5 wird nicht ausgewertet (A4) |
| D2 | E5: Soll A7 (Fall sperren) auch nach Versand fragwürdig | P3 | erledigt 30.11.2026: E5 wird nicht ausgewertet (A4) |
| D3 | E7: Labeling durch mindestens eine menschliche Person, sonst zirkulär (LLM gegen LLM). `allowed_action_sets` ist TBD | P2 | erledigt 30.11.2026: E7 bleibt Konzept (A4), kein Labeling |
| D4 | E6-Labeling: Stand «simuliert», Claude und Keyword-Klassifikator, nicht unabhängig. Nächste Iteration mit zwei externen Modellen (`prompts/extern/`) | P3 | Iteration 2, nur wenn nach C1 bis C4 Zeit bleibt (Entscheid 30.11.2026) |
| D5 | Freitext-Vorlagen: externe Revision der 40 Vorlagen steht aus (20 von 40 mit `claude-rev1` überarbeitet) | P3 | Iteration 2, nur wenn nach C1 bis C4 Zeit bleibt (Entscheid 30.11.2026) |

## E. Nice-to-have: Sensitivität der Ausnahmequote

Detailplan in `docs/prozessmodelle_v1_v2.md`, Abschnitt 5. Entscheid 30.11.2026: erst nach C1 bis C4.

| # | Punkt | Prio | Status |
|---|---|---|---|
| E1 | Daten v2 mit zweiter und dritter Quote erzeugen (rund 12 % und 30 %), in eigenen Ordnern, `data/v2/` bleibt unverändert | P3 | geplant |
| E2 | Metriken von Baseline und Agent je Quote vergleichen, je Typ | P3 | geplant, setzt C1 bis C4 voraus |
| E3 | Bei 12 % sind kleine Typen sehr klein (E8 etwa 11 Fälle bei 2000). `n_cases` auf 4000 erhöhen oder Konfidenzintervalle ausweisen | P3 | zu entscheiden |
| E4 | Validierung «Anzahl pro Typ exakt» muss je Lauf gegen die jeweilige Spec laufen | P3 | zu prüfen |
| E5 | Umfang der Agentenläufe festlegen (feste Stichprobe je Typ statt aller Fälle), da das lokale Modell langsam ist | P3 | zu entscheiden |

## F. Technik und Organisation

| # | Punkt | Prio | Status |
|---|---|---|---|
| F1 | `docs/prozessmodelle_v1_v2.md` und diese Datei committen | P2 | erledigt 29.11.2026 (b2a6a2d) |
| F2 | Mermaid-Diagramme als SVG oder PNG rendern für Word und Folien (Mermaid-CLI per `npx`, braucht Chromium) | P3 | entschieden 30.11.2026: rendern, sobald das Schreiben beginnt |
| F3 | Commit-Konvention: keine Claude-Attribution in Commits und PRs (siehe Memory). Commit `b2a6a2d` ohne Attribution | P2 | erledigt 29.11.2026 (Review-Commits ebenfalls ohne Attribution; `4f803ea` und `7e41d45` enthalten sie, siehe G15) |
| F4 | Review von v2, Tests und Dokumentation des Wandels v1 zu v2: Prompt in `docs/prompt_v2_review_und_wandel.md`, Ausführung steht aus | P1 | erledigt 29.11.2026 (`out/v2/review_report.md`, `docs/wandel_v1_v2.md`, 70 neue Tests), freigegeben durch Jan 29.11.2026 |

## G. Befunde aus dem Review v2 (29.11.2026)

Details, Belege und Empfehlungen: `out/v2/review_report.md` (Nr. R1 bis R20, Entscheide J1 bis J6). Jan hat den Review am 29.11.2026 freigegeben und J1 bis J6 gemäss Empfehlung entschieden. Die Freigabe der Spec (A1) und der Aktionsmengen (A2) bleibt davon getrennt offen.

| # | Punkt | Prio | Status |
|---|---|---|---|
| G1 | R1: Validierung v2 prüft die Trigger mit `detect_v2` selbst (zirkulär). Zweites Orakel als Test ergänzt, gleicher Autor bleibt Limitation | P2 | teilweise erledigt 29.11.2026, Limitation |
| G2 | R2: Regeln aus v2.1.0 (E8 Teillieferung, E11 Rechnung, E12 Wareneingang und Storno) wirken in den Daten nicht (0 Fälle). Negativ- und Grenzfälle ergänzen | P2 | erledigt 30.11.2026 (J1, Daten v2.2.0) |
| G3 | R3: Alle 30 E11-Fälle haben dieselbe Spur, E12 nur 2 Spuren (Leakage) | P2 | erledigt 30.11.2026 (J1, Daten v2.2.0) |
| G4 | R4: Neue Varianten fast nur im Happy Path (z. B. `Rechnung korrigieren` 25/25, `Wareneingang Lager` 59/59), E3 nie mit Nachbestellung | P2 | erledigt 30.11.2026 (J1, Daten v2.2.0) |
| G5 | R5: Teillieferung zählt bei E8 als Versand, bei E3, E5, E12 nicht. Als Annahme festhalten | P2 | erledigt 29.11.2026 (J2, spec_v2 v2.1.1) |
| G6 | R6: E12 ohne Durchlaufzeit nach Wareneingang | P3 | erledigt 30.11.2026 (J3, Limitation in `docs/prozessmodelle_v1_v2.md` Abschnitt 4) |
| G7 | R7: UiPath-Abgleich präzisiert («Down payment request», «Sales from Stock» schliesst Nachbestellung aus) | P1 | erledigt 29.11.2026 |
| G8 | R8: Rang von E7 gegenüber E5 und E12 in der Spec nicht geregelt (Code: E7 vor allen) | P3 | erledigt 29.11.2026 (J2, spec_v2 v2.1.1) |
| G9 | R9: E9 nicht an `Rechnung stellen` gebunden, Beträge nicht zeitparametrisiert | P3 | erledigt 29.11.2026 (J2, spec_v2 v2.1.1) |
| G10 | R10: 29 von 33 möglichen Triggerpaaren kommen im Log nicht vor | P3 | Limitation |
| G11 | R11: Leere Felder werden in `detect_v2` als 0 gelesen (E2, E6 feuern) | P3 | erledigt 29.11.2026 (J5, detect_v2 v0.3) |
| G12 | R12: Parameter in Erkennung und Generator fest codiert. Test Erkennung gegen Spec ergänzt | P3 | teilweise erledigt 29.11.2026 |
| G13 | R13: E8 als `judgement` geführt, aber feste Aktion ohne Kontext | P3 | erledigt 30.11.2026 (J4, Regel in `docs/prozessmodelle_v1_v2.md` Abschnitt 4; umsetzen mit C4, Spec-Typ mit A1) |
| G14 | R14: E9 feuert auf abgeschlossenen Fällen (12 von 40). E5 am selben Tag in v2: 10 von 20 (vgl. D1) | P3 | erledigt 30.11.2026 (J3, Limitation in `docs/prozessmodelle_v1_v2.md` Abschnitt 4) |
| G15 | R19: Commits `4f803ea` und `7e41d45` enthalten `Co-Authored-By`. Historie nicht umschreiben | P3 | entschieden 29.11.2026 (J6), keine Umsetzung nötig |
| G16 | R15, R16: Grenzfall E12 mit Restock am Wochenende (7 von 11), Zahlungsziel der Grenzfälle E11 nachträglich gesetzt | P3 | R15 erledigt 30.11.2026 (J1, Werktag), R16 Limitation |
| G17 | R17, R18, R20: Doku-Formulierungen, README, unbenutzter Import | P3 | erledigt 29.11.2026 |

## H. Offene Fragen zum Wandel v1 zu v2

Aus `docs/wandel_v1_v2.md`, Abschnitt 9. Ohne Antwort bleibt die Motivation in der Arbeit «nicht belegt».

| # | Punkt | Prio | Status |
|---|---|---|---|
| H1 | Q1: Anlass für v2 und welche Schwäche von v1 behoben werden soll | P1 | beantwortet 30.11.2026: komplexerer, praxisnäherer Prozess, um die agentische Prozessautomatisierung weiter zu testen |
| H2 | Q2: Begründung für 2000 Fälle und genau 18,5 % | P2 | beantwortet 30.11.2026: Empfehlung übernommen (Summe der Einzelanteile, mindestens 20 Fälle je Typ) |
| H3 | Q3: Warum E10 bis E12 und nicht E1 oder E4 aus dem Backlog | P2 | beantwortet 30.11.2026: Empfehlung übernommen (Prozessphasen, E1 widerspricht J5, E4 nur Zählregel) |
| H4 | Q4: v1 als Iteration 1, v2 als Iteration 2 in der Arbeit | P2 | beantwortet 30.11.2026: ja |
| H5 | Q5: Wer hat v2 erstellt und geprüft, Anlass für v2.1.0 | P3 | beantwortet 30.11.2026: Rollen nennen; Konten aus `git log` dokumentiert. Namen seit 01.12.2026 bekannt (Jan Tkac, Minh Sang Vu, Andrin Rüedi), Zuordnung der Konten zu Personen und Aufgaben offen |
