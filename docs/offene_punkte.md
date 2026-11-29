# Offene Punkte

Stand: 29.11.2026, Branch `prozess-v2`. Die Liste wird bei jedem Schritt nachgeführt. Erledigte Punkte bleiben mit Datum stehen.

Priorität: **P1** blockiert die Schlussabgabe, **P2** wichtig für die Qualität, **P3** nice-to-have.

## A. Freigaben und Entscheide

| # | Punkt | Prio | Status |
|---|---|---|---|
| A1 | Freigabe von `spec_v2.yaml` (v2.1.0) durch Jan. Die Spec ist Entwurf. | P1 | offen |
| A2 | Aktionsmengen E8 bis E12 sind Vorschläge und brauchen eine Freigabe | P1 | offen |
| A3 | Auswertungsumfang v2: Vorschlag E2, E3, E6, E8 bis E12. E5 und E7 bleiben Konzept | P1 | offen |
| A4 | E5 und E7: Entscheid, ob sie in v2 evaluiert werden (v1: nein, E7 ohne Ground Truth) | P2 | offen |

## B. Quellen und Belege (Dokumentation)

| # | Punkt | Prio | Status |
|---|---|---|---|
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

## C. Prozess v2: fehlende Bausteine

Laut `README.md` noch nicht vorhanden:

| # | Punkt | Prio | Status |
|---|---|---|---|
| C1 | Pilot-Stichprobe für v2 | P1 | offen |
| C2 | Baseline für v2 (neue Typen E8 bis E12) | P1 | offen |
| C3 | Agent-Prompt und Output-Schema für die neuen Typen (`exception_type`-Enum, Zuordnung Typ zu Aktionen) | P1 | offen |
| C4 | Metriken und Auswertungsregeln für v2 (`metrics`, Bewertungsumfang) | P1 | offen |
| C5 | Die Lücke Down payment (Anzahlung) ist in v2 nicht abgebildet. Entscheid: bewusst weglassen und in der Doku erwähnen, oder aufnehmen | P3 | offen |
| C6 | `Zahlung zuordnen` entspricht nur teilweise dem Referenzmodell (Buchhaltungsbeleg bei Fakturierung). Dokumentiert, ggf. Name oder Beschreibung schärfen | P3 | offen |

## D. Geerbte offene Punkte aus v1 (`spec.yaml`)

| # | Punkt | Prio | Status |
|---|---|---|---|
| D1 | E5: Rechnung wenige Stunden vor Versand am selben Tag (20 von 40 E5-Fällen) ist fachlich ein schwacher Verstoss. Vor einer Umsetzung klären | P3 | offen |
| D2 | E5: Soll A7 (Fall sperren) auch nach Versand fragwürdig | P3 | offen |
| D3 | E7: Labeling durch mindestens eine menschliche Person, sonst zirkulär (LLM gegen LLM). `allowed_action_sets` ist TBD | P2 | offen |
| D4 | E6-Labeling: Stand «simuliert», Claude und Keyword-Klassifikator, nicht unabhängig. Nächste Iteration mit zwei externen Modellen (`prompts/extern/`) | P3 | offen |
| D5 | Freitext-Vorlagen: externe Revision der 40 Vorlagen steht aus (20 von 40 mit `claude-rev1` überarbeitet) | P3 | offen |

## E. Nice-to-have: Sensitivität der Ausnahmequote

Detailplan in `docs/prozessmodelle_v1_v2.md`, Abschnitt 5.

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
| F2 | Mermaid-Diagramme als SVG oder PNG rendern für Word und Folien (Mermaid-CLI per `npx`, braucht Chromium) | P3 | offen, wartet auf Entscheid |
| F3 | Commit-Konvention: keine Claude-Attribution in Commits und PRs (siehe Memory). Commit `b2a6a2d` ohne Attribution | P2 | erledigt 29.11.2026 |
| F4 | Review von v2, Tests und Dokumentation des Wandels v1 zu v2: Prompt in `docs/prompt_v2_review_und_wandel.md`, Ausführung steht aus | P1 | Prompt bereit |
