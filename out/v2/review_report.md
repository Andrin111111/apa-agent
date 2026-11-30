# Review Prozess v2 (spec_v2 v2.1.0), Tests und Daten

Stand 29.11.2026, Branch `prozess-v2`, Basis Commit `498a4d1`. Auftrag: `docs/prompt_v2_review_und_wandel.md`. Kein LLM verwendet, Werkzeuge: Python 3.12, pandas, PyYAML. Hilfsskripte für Zählungen lagen ausserhalb des Repos (Scratchpad), alle Zahlen lassen sich mit den neuen Tests oder mit `src/detect_v2.py` nachrechnen.

## 1. Reproduzierbarkeit (vor dem Review)

| Prüfung | Ergebnis |
|---|---|
| `python src/generate_log_v2.py && python src/validate_log_v2.py` | 32 von 32, 2000 Fälle, 16'110 Events, 21 Aktivitäten |
| `python -m unittest discover -s tests` | 57 von 57 |
| `git status` nach Generator, Validierung und `detect_v2.py` | sauber, Daten bytegleich |
| Nach dem Review: v1-Dateien gegenüber Startstand `498a4d1` | unverändert (`spec/spec.yaml`, `data/`, `out/` ohne `v2`, Folien, Demo). `git diff main --stat` zeigt zusätzlich `out/demo/` und eine Folien-pptx: Das kommt aus Commit `3701710` auf `main` nach dem Abzweig, nicht aus diesem Review (`git diff main...HEAD` enthält sie nicht) |
| Nach dem Review: Generator, Validierung, Tests | 32 von 32, 127 von 127, Daten bytegleich |

## 2. Was geprüft wurde

1. Spec gegen Code: jede Regel in `spec_v2.yaml` Zeile für Zeile gegen `src/detect_v2.py` und `src/generate_log_v2.py`.
2. Eigene zweite Implementierung der Trigger nach Spec-Text (Orakel in `tests/test_detect_v2_spec.py`, Parameter aus der YAML): 0 Abweichungen zu Ground Truth und `detect_v2` auf allen 2000 Fällen und auf 5000 Zufallsverläufen.
3. Mutantenprüfung auf den Daten (wie v1 `src/detect_checks.py`): 12 absichtlich falsche Regelvarianten, gezählt wird, wie viele Fälle kippen.
4. Mutantenprüfung auf den Tests: 14 falsche Varianten in einer Kopie von `detect_v2.py`, je Lauf alte und neue Tests.
5. Zufallsverläufe (200'000, Seed 42) für die theoretisch möglichen Triggerkombinationen.
6. Leakage: Aktivitäten, Spuren, Ereigniszahl, Freitextanteil und Abschlussquote je Typ.
7. Stichprobe von Hand: je 10 Fälle E8, E9, E10, E11, E12 und 10 Happy-Path-Fälle mit Variante (Seed 42, `DataFrame.sample(random_state=42)`).
8. Doku gegen Spec und Daten: README, `docs/prozessmodelle_v1_v2.md`, `docs/offene_punkte.md`, Commit-Nachrichten.
9. Referenzmodell: beide UiPath-Seiten am 29.11.2026 erneut abgerufen und gegen die Aussagen in `docs/prozessmodelle_v1_v2.md` gehalten.

## 3. Befunde

Schwere: **hoch** = Ergebnis falsch oder Aussage nicht haltbar, **mittel** = beeinträchtigt Aussagekraft oder spätere Auswertung, **niedrig** = Robustheit, Stil, Doku. Status: **behoben** (in diesem Review, Commit `a7a89b2` bzw. `a0aa8dd`), **entschieden** (Jan, 29.11.2026, gemäss Empfehlung J1 bis J6 in Abschnitt 7, Umsetzung offen), **Limitation** (dokumentieren), **offen**.

| Nr | Befund | Schwere | Beleg (Datei:Zeile) | Vorschlag | Status |
|---|---|---|---|---|---|
| R1 | Die Validierung prüft die Trigger mit `detect_v2.evaluate`, also mit dem Prüfling selbst. v1 hatte in `validate_log.py` eine dritte Implementierung und Mutanten (`detect_checks.py`), v2 hat beides nicht. Generator und Erkennung stammen vom selben Autor (Claude) nach derselben Spec. 32/32 belegt daher nur Übereinstimmung, keine Richtigkeit | mittel | `src/validate_log_v2.py:5-7`, `:24`, `:131` | Zweites Orakel nach Spec-Text als Test (erledigt, R1 bleibt als Limitation, da gleicher Autor). Test durch eine Person ohne Kenntnis der Regeln (Kontextdokument Abschnitt 16) | behoben (Test), Limitation |
| R2 | Die Präzisierungen von v2.1.0 wirken in den Daten nicht. Mutanten ohne Rechnungsbedingung bei E11, ohne Wareneingang oder Storno bei E12 und ohne Teillieferung bei E8 ergeben je 0 abweichende Fälle. Kein Fall im Log hat Storno nach Teillieferung, Retoure vor Rechnung oder Wareneingang mit `restock_date >= promised_delivery_date`. Nur Unit-Tests sichern diese Regeln | mittel | `spec/spec_v2.yaml:17-21`; Daten: 0 Fälle mit Teillieferung und Storno | Grenz- und Negativfälle im Happy Path ergänzen (Retoure vor Rechnung, Nachbestellung mit Wareneingang und spätem Restock), E8 teils nach Teillieferung. Erfordert neue Daten (v2.2.0) | umgesetzt 30.11.2026 (J1, Daten v2.2.0) |
| R3 | Leakage E11: alle 30 E11-Fälle haben dieselbe Spur (9 Events, ERF bis RET, keine Variante). Dieselbe Spur haben nur noch 11 Happy-Path-Grenzfälle. E12: 2 Spuren, ebenfalls nur 11 Happy-Path-Fälle gleich | mittel | `src/generate_log_v2.py:645-663` (kein `variant_aendern`), `:666-684` | Auch in E11 `variant_aendern` und Teillieferung wie in den anderen Typen (v1-Regel `other_variant_share`) | umgesetzt 30.11.2026 (J1, Daten v2.2.0) |
| R4 | Leakage durch neue Varianten: Sie kommen fast nur im Happy Path vor. `Rechnung korrigieren` 25/25 Happy Path, `Wareneingang Lager` 59/59, `Teillieferung` 48/51, `Mahnung Stufe 2` 29/44, `Auftrag stornieren` 69/89. Die Leakage-Vorsorge aus v1 (15 % Variante auch in E-Typen) deckt nur `Auftrag aendern` ab. E3 hat nie eine Nachbestellung, obwohl fehlender Bestand der naheliegende Grund einer Lieferverzögerung ist | mittel | `src/generate_log_v2.py:445-449`, `:473-487`; Kontextdokument Abschnitt 8 «Varianten» | Neue Varianten in passende E-Typen streuen (z. B. Nachbestellung mit Wareneingang in E3, Rechnungskorrektur in E6 und E10, Mahnung Stufe 2 in E10). Für die deterministische Erkennung ohne Wirkung, für den Agenten (Variante b, Ablation) relevant | umgesetzt 30.11.2026 (J1, Daten v2.2.0) |
| R5 | Teillieferung uneinheitlich: Für E8 zählt sie als Versand (v2.1.0), für E3, E5 und E12 nicht (Wortlaut «'Versenden' not in events»). Folge: Teillieferung ohne Versenden löst E3 und E12 aus, eine Rechnung nach Teillieferung vor dem Versand löst E5 aus. Im Log kommt Teillieferung ohne Versenden nicht vor (0 Fälle) | mittel | `spec/spec_v2.yaml:125`, `:132`, `:154`, `:181`; `src/detect_v2.py:92`, `:94`, `:99`, `:112` | Als Annahme festhalten: E8 Teillieferung = Versand (Ware beim Kunden), E3 und E12 nicht (Rest fehlt noch), E5 Teilrechnung offen. Tests sichern den Wortlaut | umgesetzt 29.11.2026 (J2, v2.1.1) |
| R6 | E12 ignoriert die Durchlaufzeit. Ware, die einen Tag vor dem Liefertermin eintrifft, gilt als rechtzeitig, obwohl Kommissionieren (Median 14 Arbeitsstunden) und Transport (Liefertermin 1 bis 5 Tage nach Versand) folgen. Die 11 Happy-Path-Grenzfälle E12 (`restock = promised - 1`) wären fachlich verspätet | mittel | `spec/spec_v2.yaml:181`; `src/generate_log_v2.py:401`, `:281-282`; `src/generate_log.py` GEN `step_hours` | Entweder Parameter `lead_days` (`restock_date + lead_days >= promised`) oder als Vereinfachung dokumentieren | dokumentiert 30.11.2026 (J3, Limitation) |
| R7 | UiPath-Abgleich teils ungenau: Das zweite Modell heisst «Down payment request», die Version 2021.10 steht nur in der URL, die Teilprozesse sind als Beispiele («for example») genannt. Wichtiger: Die Variante «Sales from Stock» schliesst Abläufe, in denen Ware erst bestellt wird, ausdrücklich aus. Nachbestellung und Wareneingang (Basis von E12) liegen also ausserhalb der Referenzvariante | mittel | `docs/prozessmodelle_v1_v2.md:199-216`, `:234-236` (vor der Korrektur) | Doku korrigiert, Zeile «ausgeschlossen durch Sales from Stock» ergänzt | behoben |
| R8 | Rang von E7 offen: `multi_trigger_priority` enthält E7 nicht, `precedence` regelt nur «E7 vor E2/E3». Der Code setzt E7 vor alle Typen. Möglich, aber nicht im Log: E2+E3+E5, E2+E3+E12 (24 Kombinationen in Zufallsverläufen, alle → E7) | niedrig | `spec/spec_v2.yaml:91-92`; `src/detect_v2.py:116-119` | Spec-Text ergänzen: «E7 vor allen anderen Typen» (entspricht Code und v1 AN5) | umgesetzt 29.11.2026 (J2, v2.1.1) |
| R9 | Beträge sind Stand Stichtag und nicht zeitparametrisiert. `evaluate(case, events, now)` mit `now` vor dem Stichtag kann E9 auslösen, obwohl `Rechnung stellen` erst nach `now` liegt (E9 prüft nur `invoice_amount > 0`). Im Offline-Experiment (D1, ein Stichtag je Fall) ohne Wirkung, für einen Tages-Loop falsch | niedrig | `spec/spec_v2.yaml:83`, `:161`; `src/detect_v2.py:102` | E9 zusätzlich an `'Rechnung stellen' in events` binden (ohne Wirkung auf die Daten) oder als Grenze von D1 nennen | umgesetzt 29.11.2026 (J2, v2.1.1) |
| R10 | Kombinationen: Im Log kommen nur 4 Mehrfachtrigger vor (E2+E3: 30, E6+E11: 12, E6+E9: 7, E6+E8: 3), alle in der Spec geregelt. Von 36 Paaren der 9 harten Typen sind 33 logisch möglich (unmöglich: E3+E8, E8+E12 wegen Storno, E6+E10 wegen Zahlungseingang). 29 mögliche Paare fehlen im Log, z. B. E2+E9, E3+E12, E9+E10, E5+E6. Die Priorität deckt sie formal ab, die Daten prüfen sie nicht. E3 vor E12 ist nur im Unit-Test belegt | niedrig | Zufallsverläufe Seed 42; `out/v2/detections.csv` | Für die Auswertung genügt das. Optional: wenige Kettenfälle E9+E10 und E3+E12 erzeugen | Limitation |
| R11 | Fehlende Felder werden still als 0 gelesen. Leeres `credit_limit` löst E2 aus, leeres `payment_terms_days` löst E6 einen Tag nach der Rechnung aus. v1 brach in diesem Fall ab. Die Spec regelt «0» nur für die Beträge | niedrig | `src/detect_v2.py:57-61`, `:90`, `:97` | `_num` nur für die Beträge mit 0, sonst Fehler werfen. Im Log keine leeren Felder (Validierung Nr. 6, Spalten in `cases.csv`) | umgesetzt 29.11.2026 (J5) |
| R12 | Parameter doppelt gepflegt: `detect_v2.py` codiert Schwellen und Priorität fest, statt sie aus der Spec zu lesen. Der Generator codiert die Toleranz (±1, ±2) und Start und Datenabzug aus GEN v1 fest. Bei einer Spec-Änderung laufen die Teile auseinander | niedrig | `src/detect_v2.py:37-40`; `src/generate_log_v2.py:384`, `:386`, `:591`, `:633`, `:695`, `:744` | Test vergleicht die Konstanten der Erkennung mit der Spec (erledigt). Generator optional auf `params.tolerance_chf` umstellen | behoben (Test), Rest offen |
| R13 | E8 ist als `judgement` geführt, hat aber genau eine Aktion (A6 Vertrieb) und keinen Kontext (kein Freitext, keine Abwägung). Für die Auswertung ist E8 deterministisch, ein Mehrwert des Agenten ist dort nicht messbar | niedrig | `spec/spec_v2.yaml:151-157` | Als deterministisch auswerten oder Kontext ergänzen. Herkunft aus Backlog «Unbekannte Abweichung» (Kontextdokument 5.3) nennen | dokumentiert 30.11.2026 (J4, Auswertung) |
| R14 | E9 feuert auf abgeschlossenen Fällen (12 von 40 mit `Fall abschliessen`, Kunde hat den falschen Betrag bezahlt). Fachlich eine Nachkontrolle, keine laufende Ausnahme. Gleiches gilt in v1 für E5 (10 von 20 in v2) | niedrig | `src/generate_log_v2.py:601-603`; Daten | Akzeptieren und dokumentieren oder E9 auf laufende Fälle beschränken | dokumentiert 30.11.2026 (J3, Limitation) |
| R15 | Grenzfälle E12 im Happy Path: `restock_date = promised - 1` ohne Werktagsprüfung, 7 von 11 liegen auf einem Wochenende (Wareneingang wäre erst am Montag = Liefertermin) | niedrig | `src/generate_log_v2.py:401` | `bday_on_or_before` verwenden, mit nächster Datenerzeugung | umgesetzt 30.11.2026 (J1, Daten v2.2.0) |
| R16 | Happy-Path-Grenzfälle E11 erhalten das Zahlungsziel nachträglich (kürzestes Ziel, das E6 vermeidet): 9 × 30, 2 × 14 Tage, nie 45 oder 60 | niedrig | `src/generate_log_v2.py:405-407` | Zur Kenntnis, kleiner Nebeneffekt | Limitation |
| R17 | Doku: «nach Versand oder Rechnung endet der Fall oft ohne Abschluss». Im Log immer (20 von 20). «Bei Storno vor Versand Normalfall»: 36 von 69. E9-Trigger in der Tabelle ohne `invoice_amount > 0` | niedrig | `docs/prozessmodelle_v1_v2.md:129`, `:154` | Mit Zahlen formuliert | behoben |
| R18 | README «11 Varianten:» listet nur die 8 neuen auf. Testzahl «44 Tests» veraltet (vor dem Review 57) | niedrig | `README.md:14`, `:61` | Formulierung und Zahl nachgeführt | behoben |
| R19 | Commit-Attribution: `4f803ea` und `7e41d45` (v2-Code, Autoren aus der Gruppe) enden mit `Co-Authored-By: Claude`. F3 nennt nur `b2a6a2d` (ohne Attribution, korrekt) | niedrig | `git log 4f803ea -1`, `git log 7e41d45 -1` | Historie nicht umschreiben (bereits geteilt). Konvention gilt ab jetzt | entschieden (J6) |
| R20 | Unbenutzter Import `date` in `detect_v2.py` | niedrig | `src/detect_v2.py:31` | entfernt | behoben |

**Geprüft ohne Befund**

- Alle Trigger E2 bis E12 in `detect_v2.py` entsprechen dem Spec-Wortlaut (Operatoren, strenge Reihenfolge, Tagesbasis, AN1). Das Orakel nach Spec-Text stimmt auf 2000 Fällen und 5000 Zufallsverläufen überein.
- Priorität `TYPE_PRIORITY` = `multi_trigger_priority`. Aktionsmengen und Zielrollen in der Ground Truth = Spec (Validierung Nr. 25, 26; Rollen: Buchhaltung 60 = E5 20 + E9 40, Credit Management 60 = E2 40 + E6 20, Kundendienst 20, Vertrieb 20).
- Unabhängigkeit: `detect_v2.py` importiert nur argparse, datetime, pathlib, pandas. Kein Import aus Generator oder Validierung, keine geteilten Konstanten. Der Generator liest Seed, Fallzahl, Verteilung, Aktivitäten, Rollen, E3- und E11-Schwelle aus der Spec.
- Zahlen: 1630 + 370 = 2000, Quote 370/2000 = 18,5 %. Je Typ 40, 40, 20, 80, 30, 20, 40, 40, 30, 30 = Verteilung × 2000. Varianten im Happy Path 489 = 30 % von 1630, Grenzfälle 82 = 5 %, irrelevanter Freitext 163 = 10 %. Ketten 3, 7, 12. v1: 1000 Fälle, 5905 Events. Aktivitäten 11 und 21, Attribute 9 und 13.
- Commit `7e41d45` «nur die 30 E11-Fälle geändert»: bestätigt (30 Fall-IDs in allen drei Dateien, alle E11). In v2.0.0 hatten 8 E11-Fälle die Retoure vor der Rechnung.
- Ablauf: Wochentage und Bürozeit, Wareneingang genau am `restock_date` (59 von 59), offene Nachbestellung immer mit `restock_date` nach dem Stichtag, Mahnung Stufe 2 nur nach Zahlungserinnerung, Gutschrift nur nach Retoure nach Reklamation nach Rechnung, Gutschrift ≤ Rechnung, keine Überzahlung, keine Mehrfachretoure.
- Stichtage am Wochenende: 520 von 2000 (26 %), v1 293 von 1000 (29 %). Übernommen aus v1 (Tagesauswertung 18:00 auch am Wochenende), kein neuer Befund.
- E5 am selben Tag: 10 von 20 in v2 (v1: 20 von 40). Offener Punkt D1 gilt unverändert.

## 4. Stichprobe von Hand (60 Fälle)

Je 10 Fälle E8, E9, E10, E11, E12 und 10 Happy-Path-Fälle mit Variante. Geprüft: Reihenfolge, Zeitabstände, Beträge, Daten, Ground Truth, Trigger.

| Typ | Fälle | Ergebnis |
|---|---|---|
| E8 | C0206, C1642, C1517, C0217, C0689, C0413, C1122, C0316, C1964, C1535 | Storno 1 bis 10 Tage nach Versand bzw. Rechnung, danach kein Event. C0217 Kette E6 (Rechnung 23.06., 14 Tage, Stichtag 11.07.). C1517 ohne Kette (fällig 28.05., Stichtag 20.05.). Ground Truth A6 Vertrieb. In Ordnung |
| E9 | C0762, C0652, C0647, C1318, C0226, C0486, C1934, C1382, C1978, C0279 | Abweichung 3 % bis 15 %, hoch und tief. C0486 Kette E6. C0226, C1382, C0279 abgeschlossen, bezahlt wurde der falsche Betrag (R14). C0647 Stichtag am Rechnungstag. In Ordnung |
| E10 | C0939, C0827, C0748, C1436, C0271, C0655, C1813, C1455, C1856, C0423 | Differenz nachgerechnet, z. B. C0827: 2059 − 1143 − 775 = 141. Endet immer mit `Zahlung zuordnen` ohne Abschluss (40 von 40). In Ordnung |
| E11 | C1904, C0845, C1532, C0940, C0274, C0344, C1962, C1555, C0694, C0012 | Reklamation 1 bis 11 Tage nach Rechnung, Retoure danach, Stichtag 11 bis 26 Tage nach Retoure (Generator: 11 bis 30). Kette E6 genau dann, wenn Stichtag nach Fälligkeit (C1904: fällig 06.02., Stichtag 08.02.). Alle Spuren gleich (R3) |
| E12 | C1703, C1005, C1490, C1074, C0673, C0703, C1815, C1565, C0824, C0009 | Nachbestellung vor Bestätigung, Stichtag 0 bis 2 Tage nach Bestätigung, Liefertermin 4 bis 10 Tage nach Stichtag, Restock 0 bis 10 Tage danach. C0673, C1815 Grenzfall (gleich). Fachlich: Liefertermin wird bestätigt, obwohl der spätere Restock bekannt ist, das ist der Kern der Ausnahme. In Ordnung |
| Happy Path | C1844, C0383, C1769, C1920, C1751, C1326, C0124, C0960, C1966, C0998 | C0383 Storno, Liefertermin am Tag nach dem Stichtag, ohne Storno-Ausschluss wäre E3 gefeuert (Ausschluss wirkt). C1769 Wareneingang am Restock-Tag. C1751, C0960 Zahlung = Rechnung − Gutschrift. C0124 Korrektur ohne Spur des falschen Betrags (Attribut ist Stand Stichtag). In Ordnung |

## 5. Mutantenprüfung

**Auf den Daten** (Fälle, die bei falscher Regel von der Ground Truth abweichen; 0 heisst: die Daten würden den Fehler nicht aufdecken):

| Mutant | Fälle (Daten v2.1.0) | Fälle (Daten v2.2.0, nach J1) |
|---|---|---|
| E2 `>=` statt `>` | 12 | 12 |
| E3 Schwelle 3 statt 2 | 17 | 20 |
| E3 ohne Storno-Ausschluss | 51 | 49 |
| E6 `<=` statt `<` | 12 | 16 |
| E8 ohne Teillieferung | **0** | 6 |
| Toleranz 0 statt 1 (E9, E10) | 24 | 24 |
| E10 ohne Gutschrift | 34 | 29 |
| E11 ohne Rechnungsbedingung | **0** | 12 |
| E11 `>= 10` statt `> 10` | 11 | 11 |
| E12 ohne Wareneingang-Ausschluss | **0** | 9 |
| E12 ohne Storno-Ausschluss | **0** | 12 |
| E12 `>` statt `>=` | 6 | 5 |
| Teillieferung zählt bei E3 und E12 als Versand (Gegenteil der Annahme v2.1.1) | (nicht geprüft) | 16 |

**Auf den Tests** (14 Mutanten in `detect_v2.py`, danach per Git zurückgesetzt): bisherige Tests erkennen 11 von 14, alte und neue zusammen 14 von 14. Nicht erkannt von den bisherigen Tests: Gutschrift zum gleichen Zeitpunkt wie die Retoure, Storno zum gleichen Zeitpunkt wie der Versand, Priorität E9 und E11 vertauscht.

## 6. Tests (Teil B)

Vorher 57 Tests (44 v1, 13 v2), nachher 127 (44 v1 unverändert, 13 v2 unverändert, 70 neu in `tests/test_detect_v2_spec.py`). Alle grün. Neu: Spec-Orakel, Eigenschaftstest (Seed 42, 5000 Verläufe, jeder harte Trigger mindestens einmal), Tests auf den Daten und Reproduzierbarkeit (zwei Läufe, gleich und gleich `data/v2`). Kein Test fand einen Fehler im Code. Die Tests halten den Spec-Wortlaut auch dort fest, wo die Fachlogik offen ist (R5: Teillieferung bei E3 und E12, R14: E9 auf abgeschlossenen Fällen). Ändert Jan die Regel, müssen diese Tests mitgeändert werden.

| Regel in spec_v2 | Test vorher | Randfall vorher | Test nachher | Randfall nachher |
|---|---|---|---|---|
| E2 Summe > Limit | nein | nein | ja | Summe = Limit, keine Stadiumsbedingung |
| E3 Frist < 2 Tage | nein (nur als Nebentrigger) | nein | ja | 2 / 1 / 0 / negativ, Uhrzeit ignoriert |
| E3 kein Versenden | nein | nein | ja | versendet, Teillieferung zählt nicht |
| E3 kein Storno | ja | nein | ja | mit und ohne Abschluss |
| E5 Rechnung vor Versand | nein | nein | ja | gleicher Tag, gleicher Zeitstempel, ohne Versand |
| E6 Fälligkeit | ja (nur Kette) | nein | ja | fällig heute, 1 Tag über, erste Rechnung zählt, Mahnungen |
| E6 kein Zahlungseingang | nein | nein | ja | bezahlt, Zahlung nach Stichtag |
| E7 = E2 und E3 | nein | nein | ja | Typ E7, beide Trigger |
| E8 Storno nach Versand | ja | nein | ja | vor Versand, gleicher Tag, gleicher Zeitstempel, erstes Storno, nach Rechnung |
| E8 Teillieferung | ja | nein | ja | |
| E9 Toleranz 1 CHF | ja | ja (1001, 998, 1002) | ja | ±1, ±2, gleich, Betrag 0, korrigiert, abgeschlossen |
| E10 Unterzahlung | ja | ja (999) | ja | 998 / 999 / Überzahlung, Gutschrift ±, ohne Zahlungseingang |
| E11 > 10 Tage | ja | ja (10/11) | ja | |
| E11 Gutschrift nach Retoure | ja | nein | ja | gleicher Zeitstempel, Gutschrift vor Retoure, mehrere Retouren |
| E11 Rechnung vor Retoure | ja | ja | ja | gleicher Zeitstempel |
| E12 restock ≥ promised | ja | ja | ja | leeres Restock, ohne Nachbestellung |
| E12 Ausschlüsse | ja (Wareneingang, Storno) | nein | ja | Versenden, Teillieferung schliesst nicht aus |
| Priorität (9 Typen) | teilweise (E8/E9/E11 vor E6, E3 vor E12) | nein | ja | E5 vor E6/E9, E8 vor E9, E11 vor E9/E10, E9 vor E10, E6 vor E2, E2 vor E12, Eigenschaftstest |
| Konstanten = Spec | nein | nein | ja | Schwellen, Toleranz, Priorität vollständig |
| AN1 Events nach Stichtag | ja (Storno) | nein | ja | Zahlung, Gutschrift, Wareneingang, Versand, gleicher Tag 18:30 |
| Weicher Trigger Freitext | nein | nein | ja | |
| Daten: Erkennung = Ground Truth | nein (nur Validierung) | | ja | inkl. Ketten, Orakel |
| Daten: Ablauf und Beträge plausibel | teilweise (Validierung) | | ja | Reihenfolge, Wareneingang = Restock, Beträge |
| Reproduzierbarkeit | nein (nur Validierung) | | ja | zwei Läufe, gegen `data/v2` |

Neu abgedeckt: 10 von 24 Zeilen hatten vorher keinen Test, 12 weitere erhalten zusätzliche Randfälle.

## 7. Entscheid durch Jan

**Freigabe 29.11.2026:** Jan hat den Review freigegeben, J1 bis J6 gelten gemäss Empfehlung als entschieden. Umgesetzt ist noch nichts davon (J1 neue Daten, J2 Spec-Text v2.1.1, J5 Codeänderung, J3 und J4 Doku und Auswertung). Die Freigabe von `spec_v2.yaml` (A1) und der Aktionsmengen (A2) ist davon nicht berührt.

**Umsetzung 29.11.2026 (Paket 1):** J2 und J5 sind umgesetzt (Commits `032c9c0`, `6bda472`). `spec_v2.yaml` v2.1.1 mit `detection.partial_delivery`, `detection.precedence` (E7 vor allen Typen), E9 mit `Rechnung stellen` und `detection.missing_values`. `detect_v2` v0.3 wirft bei leeren Pflichtfeldern einen Fehler. 10 neue Tests, gesamt 137, alle grün. Wird eine der Änderungen zurückgenommen, schlagen Tests fehl (5 von 5 Mutanten erkannt). Daten v2 bytegleich, Erkennungen unverändert, im Generation Report ändert nur die Versionszeile. Offen: J1, J3, J4.

**Umsetzung 30.11.2026 (Paket 2):** J1 ist umgesetzt (Commits `a516293`, `f9d6e1d`), Daten v2.2.0 (`spec_v2.yaml` v2.2.0, nur `data_generation`, Trigger unverändert). Neu: Negativfälle im Happy Path (12 × Retoure vor Rechnung, 12 × Storno bei offener Nachbestellung), E8 nach Teillieferung (6), E3 mit verspätetem Wareneingang und mit Teillieferung, E12 mit Teillieferung und vor der Bestätigung, Varianten auch in E5, E6, E8 bis E11. Grenzfall E12 am Werktag (0 von 11 am Wochenende, vorher 7). Wirkung: Alle 13 Datenmutanten weichen ab (Tabelle Abschnitt 5, vorher 4 mit 0). E11 hat 9 statt 1 Spur, E12 7 statt 2, jede Variante kommt auch in Ausnahmefällen vor (z. B. `Rechnung korrigieren` 17 von 40, `Wareneingang Lager` 54 von 118). Validierung 36 von 36 (4 neue Prüfungen), 139 Tests grün. Nicht behoben: R10 (nur 4 Triggerpaare im Log), R16. Offen: J3, J4.

**Umsetzung 30.11.2026 (Paket 3):** J3 und J4 sind dokumentiert in `docs/prozessmodelle_v1_v2.md` Abschnitt 4 (Zahlen aus Daten v2.2.0: 11 Grenzfälle E12 ohne Durchlaufzeit, E9 abgeschlossen 14 von 40, E5 12 von 20). E8 zählt in der Auswertung als deterministisch, der Spec-Typ bleibt `judgement` bis zur Freigabe A1. `lead_days` ist nicht umgesetzt. Damit sind J1 bis J6 erledigt.

**Freigabe der Spec 30.11.2026:** Jan hat `spec_v2.yaml` freigegeben (v2.3.0, A1 bis A4). E8 ist jetzt `deterministic`, E11 hat A5 an die Buchhaltung (Ground Truth: nur 30 E11-Zeilen geändert).

| Nr | Frage | Empfehlung |
|---|---|---|
| J1 | Daten v2.2.0 neu erzeugen: Varianten in E11 und E12, neue Varianten in passende E-Typen, Negativ- und Grenzfälle für die Regeln aus v2.1.0, Werktag beim Grenzfall E12 (R2, R3, R4, R15) | ja, vor Pilot v2 und Baseline v2. Danach Tests und Validierung erneut laufen lassen |
| J2 | Spec-Text klären (v2.1.1, ohne Wirkung auf Daten): Teillieferung als Annahme (E8 ja, E3 und E12 nein, E5 offen), E7 vor allen Typen, E9 an `Rechnung stellen` binden (R5, R8, R9) | ja |
| J3 | E12 ohne Durchlaufzeit und E9 auf abgeschlossenen Fällen als Vereinfachung dokumentieren (R6, R14) | ja, als Limitation; `lead_days` nur wenn Zeit bleibt |
| J4 | E8 in der Auswertung als deterministisch führen (R13) | ja |
| J5 | Fehlende Felder in `detect_v2` mit Fehler statt 0 (R11) | ja, kleine Codeänderung, ohne Wirkung auf die Daten |
| J6 | Attribution in `4f803ea` und `7e41d45` stehen lassen (R19) | ja, keine Umschreibung geteilter Historie |
