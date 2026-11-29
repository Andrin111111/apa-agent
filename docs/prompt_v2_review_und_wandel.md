# Prompt: Review von Prozess v2, Tests und Dokumentation des Wandels v1 zu v2 (WI-Projekt Thema 75)

Du arbeitest als ausführender Agent im WI-Projekt "Agentic Process Automation" (ZHAW, Thema 75). Ich (Jan) kontrolliere deine Ergebnisse. Deine Aufgabe in diesem Chat hat drei Teile: (A) v2 gründlich kontrollieren, (B) die Tests kontrollieren und ergänzen, (C) den Wandel von v1 zu v2 so dokumentieren, dass er in der schriftlichen Arbeit kommentiert werden kann. Am Ende hältst du an und wartest auf meine Freigabe.

## 1. Zuerst lesen

- Branch `prozess-v2`. Lies `README.md` (Abschnitt "Prozess v2"), `spec/spec.yaml` (v0.5.0, v1), `spec/spec_v2.yaml` (v2.1.0, Entwurf), `docs/prozessmodelle_v1_v2.md`, `docs/offene_punkte.md`, `out/v2/generation_report.md` und `docs/WI-Projekt_Zwischenpraesentation_Kontext_und_Plan.md` (Abschnitte zu Entscheiden und Zielen).
- Lies `git log main..prozess-v2` und `git diff main...prozess-v2 --stat`, um zu sehen, was sich geändert hat und in welcher Reihenfolge.
- Code: `src/generate_log_v2.py`, `src/detect_v2.py`, `src/validate_log_v2.py`, `tests/test_detect_v2.py`. v1 zum Vergleich: `src/generate_log.py`, `src/detect.py`, `src/validate_log.py`.
- Prüfe zuerst die Reproduzierbarkeit: `python src/generate_log_v2.py && python src/validate_log_v2.py` muss 32 von 32 ergeben, und die Tests müssen laufen (zuletzt 57 von 57). Danach `git status`: erzeugte Daten dürfen sich nicht ändern. Weichen die Zahlen ab, stoppe und melde es.
- v1-Dateien (`spec/spec.yaml`, `data/`, `out/` ohne `v2`, Folien, Demo) dürfen sich durch diese Aufgabe nicht ändern. Prüfe das am Ende per `git diff main --stat`.

## 2. Teil A: Review von v2

Prüfe unabhängig und kritisch, nicht nur die vorhandenen 32 Prüfungen wiederholen.

1. **Spec gegen Code:** Setzt jede Regel in `spec_v2.yaml` (Trigger, Parameter, erlaubte Aktionen, Zielrollen, Priorität, Verteilung) der Generator und die Erkennung genau so um? Liste jede Abweichung mit Datei und Zeile.
2. **Spec gegen Doku:** Stimmen README, `docs/prozessmodelle_v1_v2.md` und `docs/offene_punkte.md` mit der Spec überein (Zahlen, Typen, Triggertexte, Aktivitätenzahl)? Rechne Zahlen nach (Fälle, Events, Quote je Typ, Ketten).
3. **Zirkularität:** Generator und Erkennung setzen dieselben Regeln um. Prüfe, ob `detect_v2.py` wirklich unabhängig vom Generator ist (keine Imports, keine geteilten Konstanten ausser der Spec). Prüfe zusätzlich mit handgebauten Fällen, die nicht aus dem Generator stammen. Benenne die Zirkularität als Limitation.
4. **Randfälle der Trigger:** Grenzen (z. B. genau 2 Tage bei E3, genau 10 Tage bei E11, Toleranz 1 CHF bei E9 und E10, `restock_date` gleich `promised_delivery_date` bei E12), mehrere Retouren, Teillieferung ohne Versand, Storno vor und nach Versand, Reihenfolge am selben Tag, Events nach dem Stichtag, leere Felder.
5. **Prioritäten und Ketten:** Greift `multi_trigger_priority` (E8 > E5 > E11 > E9 > E10 > E6 > E2 > E3 > E12) in jeder Kombination sinnvoll? Gibt es Kombinationen, die im Log vorkommen, aber nicht in der Spec geregelt sind (z. B. E2 mit E9, E3 mit E12, E10 mit E6)? Zähle sie.
6. **Prozesslogik:** Sind Verläufe fachlich plausibel (Reihenfolge, Zeitabstände, Wochenenden, Rollen)? Gibt es Verläufe, die in der Spec als Variante nicht vorgesehen sind? Prüfe Leakage (verrät ein Merkmal im Log den Typ, ohne dass der Trigger es braucht, z. B. nur bei Ausnahmefällen vorkommende Aktivitäten oder Attribute).
7. **Daten:** Stichprobe von mindestens 10 Fällen je neuem Typ (E8 bis E12) und 10 Happy-Path-Fällen mit Variante von Hand durchgehen: Event-Folge, Beträge, Daten, Ground Truth.
8. **Referenzmodell:** Prüfe den Abgleich in `docs/prozessmodelle_v1_v2.md` (UiPath, Version 2021.10) auf Richtigkeit. Behaupte nichts, was die Quelle nicht zeigt.

Ergebnis von Teil A: `out/v2/review_report.md` mit einer Tabelle `Nr | Befund | Schwere (hoch, mittel, niedrig) | Beleg (Datei:Zeile) | Vorschlag | Status`. Behebe offensichtliche Fehler in Code und Doku selbst, aber nur kleine, klar begründete. Ändere nie die Spec-Semantik still. Alles, was die Fachlogik betrifft, gehört in die Liste "Entscheid durch Jan".

## 3. Teil B: Tests

- Bestandsaufnahme von `tests/test_detect_v2.py`: Was wird getestet, was nicht? Erstelle eine Matrix `Regel in spec_v2 | Test vorhanden | Randfall getestet`.
- Ergänze Tests für Lücken, mindestens: jede Triggerbedingung einzeln, jede Grenze, die Negativfälle (Trigger darf nicht feuern), die Prioritätsregeln, die Ausschlüsse (E3 bei Storno, E12 nach Wareneingang, E11 ohne Rechnung), die Gleichzeitigkeit am selben Tag, Events nach dem Stichtag, Gleichheit von Erkennung und Ground Truth auf den erzeugten Daten, Reproduzierbarkeit (zwei Läufe, gleiche Dateien).
- Eigenständige Testfälle mit handgebauten Events, nicht aus dem Generator. Nutze `tests/_util.py`, wenn passend.
- Schreibe Tests nach den Regeln der Spec, nicht nach dem Verhalten des Codes. Findet ein Test einen Fehler, melde ihn im Review-Bericht und behebe ihn nur, wenn die Lösung eindeutig ist. Passe nie einen Test an, damit er grün wird.
- Bestehende v1-Tests müssen unverändert grün bleiben. Gib am Ende die Gesamtzahl der Tests vorher und nachher an.
- Optional (nur wenn es die Tests klarer macht): Property-basierte Tests mit festem Seed.

## 4. Teil C: Dokumentation des Wandels v1 zu v2

Lege `docs/wandel_v1_v2.md` an. Das Dokument dient als Grundlage für die schriftliche Arbeit. Belege jede Aussage mit Quelle im Repo (Datei, Commit, Abschnitt). Trenne klar:

- **Fakt** (steht im Repo oder in der Spec),
- **Motivation, die dokumentiert ist** (steht in Commits, Spec-Kommentaren, Kontextdokument),
- **Motivation, die du nur vermutest** (als "Vermutung" kennzeichnen) und offene Fragen an mich.

Gliederung:

1. **Ausgangslage v1:** Zweck, Umfang (Zahlen), Entscheide, Grenzen. Was hat v1 bewusst vereinfacht, und warum?
2. **Anlass und Motivation für v2:** Warum reichte v1 nicht (z. B. wenige Typen, nur 3 Varianten, Quote 30 %, kein Bezug zu Beträgen)? Belege aus dem Repo. Offene Fragen an Jan, wo die Motivation nicht dokumentiert ist.
3. **Änderungen im Überblick:** Tabelle `Bereich | v1 | v2 | Grund | Quelle` für Prozess, Varianten, Rollen, Aktivitäten, Attribute, Ausnahmetypen, Verteilung und Quote, Fallzahl, Erkennung, Ground Truth, Validierung, Tests.
4. **Änderungen je Ausnahmetyp:** E2, E3 (Ausschluss Storno), E5, E6, E7 unverändert oder geändert, E8 bis E12 neu. Je Typ: Definition, Trigger, Aktionen, Begründung, Abgrenzung zu anderen Typen.
5. **Verlauf innerhalb von v2:** Von v2.0.0 zu v2.1.0 (Präzisierung E8, E11, E12), mit Grund und Wirkung auf die Daten. Lies dazu die beiden Commits.
6. **Methodische Folgen:** Was bedeutet der Wandel für Vergleichbarkeit mit dem Pilot (v1), für die Auswertung, für die Zirkularität, für die Aussagekraft? Welche Ergebnisse aus v1 bleiben gültig, welche nicht?
7. **Entscheide und Annahmen:** Tabelle `Nr | Entscheid oder Annahme | Status (entschieden, Vorschlag, offen) | Quelle`. Übernimm die Punkte aus `docs/offene_punkte.md`, ohne sie zu verändern.
8. **Hinweise für die schriftliche Arbeit:** 5 bis 8 Stichworte, was sich kommentieren lässt (z. B. Designentscheid Quote, Referenzabgleich, Leakage-Vorsorge, kausale Ketten, Zirkularität) und welche Abbildungen oder Tabellen aus dem Repo dafür taugen.

Aktualisiere `docs/offene_punkte.md`: Neue Befunde aus Teil A und offene Fragen aus Teil C als Punkte mit Priorität ergänzen, erledigte Punkte mit Datum markieren (F3 ist erledigt: Commit ohne Attribution).

## 5. Vorgaben

- Kritisch bewerten statt validieren. Findest du nichts, sage das mit Begründung, was du geprüft hast.
- Erfinde keine Quellen, Seitenzahlen oder Motivationen. Fehlt ein Beleg, schreibe "nicht belegt".
- `spec/spec_v2.yaml` nur ändern, wenn ein Fehler eindeutig ist (z. B. Tippfehler, Zahlendreher). Jede Änderung mit Begründung im Bericht, Versionsnummer anpassen. Fachliche Änderungen nur als Vorschlag.
- Technik: Python 3, Standardbibliothek plus pandas, numpy, PyYAML. Kein LLM in dieser Aufgabe.
- Nicht Teil dieses Auftrags: Agent, Agent-Prompt, Pilot, Baseline für v2, Metriken, Folien, Quotenvergleich.
- Stil: Deutsch (Schweizer Schreibweise, ss), knapp und strukturiert, keine Gedankenstriche. ASCII in Code und Daten. In den Dokumenten dürfen Umlaute stehen, wie in den bestehenden Docs.
- Commits: kein `Co-Authored-By` und keine "Generated with Claude Code"-Zeile. Committe in getrennten Schritten (Fixes, Tests, Doku) und nur auf dem Branch `prozess-v2`. Kein Push, kein Merge.

## 6. Arbeitsweise

- Du bist ausführender Agent. Entscheide trifft Jan. Fehlt etwas, triff eine begründete Annahme und kennzeichne sie als "Annahme". Höchstens eine Rückfrage, nur wenn sie blockiert.
- Reihenfolge: Teil A, dann B, dann C. Befunde aus A und B fliessen in C ein (z. B. Fehler, die zu v2.1.1 führen).

## 7. Abschluss

Schreibe einen Bericht von **höchstens einer Seite**:

1. Was ich entscheiden muss (mit deiner Empfehlung, "ok" muss reichen)
2. Was ich prüfen muss (die 3 bis 5 wichtigsten Befunde)
3. Ergebnis in 3 bis 5 Zahlen (Befunde nach Schwere, Tests vorher und nachher, neu abgedeckte Regeln)
4. Annahmen und Limitationen in Stichworten

Details gehören in `out/v2/review_report.md` und `docs/wandel_v1_v2.md`, nicht in den Chat. Danach stoppst du und wartest auf meine Freigabe. Starte nicht selbst mit weiteren Schritten.
