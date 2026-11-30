# WI-Projekt Thema 75: Agentic Process Automation (Order-to-Cash)

## Aktueller Stand und nächste Schritte (30.11.2026)

- **Phase:** Schlussabgabe (Januar 2027, genaues Datum offen). Die Zwischenpräsentation (Prozess v1, Schritte 1 bis 7) ist gehalten und abgeschlossen, ihre Artefakte bleiben unverändert.
- **Arbeit an Prozess v2 nur auf dem Branch `prozess-v2`** (`git checkout prozess-v2`). Er ist noch nicht nach `main` gemergt, auf `main` fehlen v2 und die Liste der offenen Punkte.
- **Stand v2:** `spec/spec_v2.yaml` v2.3.0 ist von Jan freigegeben, Daten v2 erzeugt und validiert (36 von 36), Review umgesetzt. Ausgewertet werden E2, E3, E6, E8 bis E12.
- **Offene Punkte mit Priorität und Status:** `docs/offene_punkte.md`. Dort zuerst lesen.

**Nächste Schritte in dieser Reihenfolge:**

| # | Wer | Was |
|---|---|---|
| 1 | Jan | Entscheiden, ob `prozess-v2` vor der Weiterarbeit nach `main` gemergt wird |
| 2 | Claude, Freigabe Jan | Prompt mit Plan für C4 bis C1 schreiben (wie `docs/prompt_schritt3_erkennung_baseline.md`). Darin zwei Entscheide für Jan: bestehende Skripte (`baseline.py`, `metrics.py`, `run_agent.py`) erweitern oder als `*_v2` anlegen; Bewertung von Fällen mit Ursache und E6 (z. B. E11 und E6) |
| 3 | Claude, Kontrolle Jan | C4 Metriken, C3 Agent-Prompt und Schema, C2 Baseline, C1 Pilot (`docs/offene_punkte.md`, Abschnitt C) |
| 4 | Gruppe | Quellen B2 (APQC) und B5 (Seitenzahlen Kääriä und Shamsuzzoha) vor dem Schreiben prüfen |
| 5 | Gruppe | Aufgaben für die Schlussabgabe verteilen und Abgabedatum klären (Kontextdokument Abschnitt 15) |

## Zwischenpräsentation (Prozess v1)

Abgeschlossen: Schritte 1 bis 7 erledigt (K1 bis K7), Präsentation gehalten. Gruppe: Jan Tkac, Minh Sang Vu, Andrin Rüedi. Betreuung: Michael Winter.
Berichte: `out/step3_report.md`, `out/step4_report.md`, `out/step5_report.md`, `out/step6_report.md`. Lokale Läufe: `docs/ANLEITUNG_lokal.md`. Demo: `docs/demo_drehbuch.md`.
Kontext, Entscheide und Plan: `docs/WI-Projekt_Zwischenpraesentation_Kontext_und_Plan.md` (v0.7). Parameter: `spec/spec.yaml` (v0.5.0).

## Struktur

| Ordner | Inhalt |
|---|---|
| `docs/` | Kontextdokument v0.7, Prompts für Schritt 3, 4 und 6, `ANLEITUNG_lokal.md`, `ANLEITUNG_apromore.md`, `demo_drehbuch.md`, `briefing_folien_geruest.md` |
| `spec/` | `spec.yaml` (Single Source of Truth für Parameter) |
| `src/` | Generator, Validierung, K2-Paket, Keyword-Labeler, Werkzeuge für externe Modelle, Erkennung, Baseline, Metriken, Agent (Fallobjekt, LLM-Client, Guardrails, Freigabe, Pipeline, Audit-Ansicht), Demo (`demo.py`) |
| `tests/` | 139 Tests: Agent-Kern und Demo (44), Erkennung v2 (95) (`python -m unittest discover -s tests`) |
| `data/` | Event Log, Fallattribute, Ground Truth, Freitext-Vorlagen, Pilot, Labeling |
| `out/` | Berichte (Generierung, Labeling, K2-Befunde, Schritte 3 bis 6), Erkennung, Baseline-Aktionen, Metriken, Audit-Log der Auswertung. `out/demo/`: Audit-Log und Aufzeichnungen der Demo |
| `prompts/` | `agent_prompt.md` (Systemprompt Agent); `extern/`: Prompts und Anleitung für externe Modelle (Iteration 2, optional) |

## Befehle (aus dem Repo-Root, Python 3 mit pandas, numpy, PyYAML)

| Zweck | Befehl |
|---|---|
| Daten erzeugen (deterministisch, Seed 42) | `python src/generate_log.py` |
| Daten prüfen, Bericht schreiben | `python src/validate_log.py` |
| K2-Paket erzeugen | `python src/make_k2.py` |
| Keyword-Labeler auf Labeling-Items | `python src/keyword_labeler.py --items data/labeling/label_items.csv --out out/labels_keyword.txt` |
| Erkennung (alle Fälle) | `python src/detect.py` |
| Sensitivität der Erkennung (Mutanten) | `python src/detect_checks.py` |
| Baseline | `python src/baseline.py` |
| Metriken für eine Aktionsdatei | `python src/metrics.py --actions out/baseline_actions.jsonl --label baseline` |
| Apromore-Import vorbereiten (AP7) | `python src/export_apromore.py` (Anleitung: `docs/ANLEITUNG_apromore.md`) |
| Externe Modelle (Iteration 2) | siehe `prompts/extern/ANLEITUNG.md` und `src/extern_tasks.py` |
| Tests Agent-Kern | `python -m unittest discover -s tests` |
| Ollama prüfen | `python src/llm_client.py check --model qwen3.5:9b-q4_K_M --think off` (nicht `qwen3.5:9b`: MLX-Build ohne Schema-Erzwingung) |
| Agent mit Mock (Sandbox) | `python src/run_agent.py --cases pilot --k 3 --client mock --mock-faults mixed --label mock` |
| Agent lokal (Ollama) | `python src/run_agent.py --cases pilot --k 3 --client ollama --model <modell> --think off --label <label>` |
| Replay eines Laufs | `python src/run_agent.py --cases pilot --k 3 --client replay --replay-label <label> --label <neu>` |
| Audit-Log lesen | `python src/audit_view.py --label <label> [--case C0317] [--run 1]` |
| Metriken Agent | `python src/metrics.py --actions out/agent_actions_<label>.jsonl --label <label> --scopes pilot` (E6: `--scopes e6_full`, end-to-end: `--strict-guardrails`) |
| Zusatzauswertung Schritt 5 (E6 nach Stil, Reproduzierbarkeit, Laufzeit, K5-Stichprobe) | `python src/step5_eval.py` |
| Demo: Vorabprüfung und Aufwärmen | `python src/demo.py --check` (letzte Zeile `BEREIT`) |
| Demo live (Folie 6) | `python src/demo.py --client ollama --approver Jan --baseline --truth --clear` |
| Demo Fallback ohne LLM | `python src/demo.py --client replay --approver Jan --baseline --truth --clear` |
| Demo-Lauf nachlesen | `python src/audit_view.py --audit out/demo/audit_log_demo.jsonl --label <label>` |

Nach jeder Änderung an `data/freitext_vorlagen.yaml` oder `spec/spec.yaml`: Generator und Validierung neu laufen lassen.

## Prozess v2 (Schlussabgabe)

Erweiterter O2C-Prozess parallel zu v1. v1 (`spec/spec.yaml`, `data/`) bleibt unverändert, Pilot, Demo und Folien bleiben gültig. `spec_v2.yaml` v2.3.0 ist von Jan freigegeben (30.11.2026). Ausgewertet werden E2, E3, E6, E8 bis E12, E5 und E7 bleiben Konzept.

| Zweck | Befehl |
|---|---|
| Daten v2 erzeugen (`data/v2/`) | `python src/generate_log_v2.py` |
| Daten v2 prüfen (`out/v2/generation_report.md`) | `python src/validate_log_v2.py` |
| Erkennung v2 (`out/v2/detections.csv`) | `python src/detect_v2.py` |

Neu in `spec/spec_v2.yaml`:

- **Happy Path mit 10 Schritten:** neu sind Verfügbarkeitsprüfung und Zahlung zuordnen.
- **11 Varianten** (v1: 3). Neu: Mahnung Stufe 2, Ware nachbestellen, Wareneingang Lager, Reklamation, Retoure, Gutschrift, Rechnung korrigieren, Auftrag stornieren.
- **Neue Attribute:** `restock_date`, `invoice_amount`, `credit_note_amount`, `paid_amount`.
- **Neue Ausnahmen:** E8 Stornierung nach Versand, E9 Preisabweichung, E10 Unterzahlung, E11 Retoure ohne Gutschrift, E12 Verfügbarkeitsengpass. E3 schliesst stornierte Aufträge aus. Seit v2.1.0 genauer: E8 zählt auch eine Teillieferung als Versand, E11 nur nach einer Rechnung, E12 nicht nach dem Wareneingang und nicht bei Stornierung. Seit v2.1.1 klargestellt: Teillieferung zählt nur bei E8 als Versand, E7 geht allen Typen vor, E9 nur nach `Rechnung stellen`, leere Pflichtfelder führen zu einem Fehler. Daten v2.2.0: Negativfälle für die Ausschlussregeln, neue Varianten auch in den Ausnahmetypen.
- **Kausale Ketten:** E8, E9 und E11 kommen teils zusammen mit E6 vor. Die Erkennung wählt die Ursache (Priorität E8 > E5 > E11 > E9 > E10 > E6 > E2 > E3 > E12).
- **Umfang:** 2000 Fälle, 16'393 Events, Ausnahmequote 18,5 %. Validierung: 36 von 36 Prüfungen bestanden. Review: `out/v2/review_report.md`, Wandel v1 zu v2: `docs/wandel_v1_v2.md`.
- **Noch offen für v2:** Metriken (C4), Agent-Prompt und Schema für die neuen Typen (C3), Baseline (C2), Pilot-Stichprobe (C1). Details und Vorgaben: `docs/offene_punkte.md`, Abschnitt C.

## Daten in Kürze

1000 Fälle, 5905 Events. Happy Path 700, E2 60, E3 60, E5 40, E6 80 (je 20 pro Freitext-Kategorie), E7 60.
Pilot: 20 Fälle in `data/pilot_sample.csv` (17 erreichen den Agenten). Zusatzlauf E6: alle 80 E6-Fälle. Validierung: 43 von 43 Prüfungen bestanden.
Baseline (Schritt 3): E2/E3 120/120, E6 59/80, Happy Path mit Freitext 70/70, Pilot 17/17.
Agent (Schritt 5, `qwen3.5:9b-q4_K_M`): Pilot 51/51 (T = 0, k = 3), 50/51 (T = 0,7), E6 79/80 (indirekt 31/32 vs. Baseline 11/32, Obergrenze wegen gleichem Autor). Einordnung: `out/step5_report.md`.
Demo (Schritt 6): C0902 (E2), C0537 (E3), C0244 (E6), Reserve C0776. Live rund 7 s pro Fall, bytegleich mit der Evaluation. Ablauf und Notfallplan: `docs/demo_drehbuch.md`.
Trigger auf Tagesbasis. Stichtag immer 18:00. Kein Stichtag nach dem Datenabzug 31.10.2026.

## Konventionen

Deutsch, Schweizer Schreibweise (ss), keine Gedankenstriche. ASCII in Code, Daten und Spec, Umlaute nur in Markdown-Dokumenten.
Entscheide trifft Jan. Annahmen werden im Kontextdokument (Abschnitt 14) als "Annahme" geführt.
