# Generation Report v2 (erweiterter Prozess, Entwurf)

Spec: `spec_v2.yaml` v2.2.0, Seed 42. Faelle: 2000, Events: 16393, Aktivitaeten: 21.

**Ergebnis: 36 von 36 Pruefungen bestanden.**

Triggerlogik aus `src/detect_v2.py` (unabhaengig vom Generator).

## Pruefungen

| # | Pruefung | Ergebnis | Detail |
|---|---|---|---|
| 1 | event_log.csv Spalten | OK | case_id, activity, timestamp, resource, role |
| 2 | cases.csv Spalten = case_id + spec.case_attributes | OK | case_id, order_value, customer_segment, credit_limit, open_items, payment_history, payment_terms_days, promised_delivery_date, restock_date, invoice_amount, credit_note_amount, paid_amount, free_text, snapshot_time |
| 3 | ground_truth.csv Spalten | OK | case_id, exception_type, free_text_category, allowed_action_sets, expected_target_role, generator_tag |
| 4 | case_id eindeutig und identisch in allen Dateien | OK |  |
| 5 | Timestamp-Format YYYY-MM-DD HH:MM:SS | OK |  |
| 6 | event_log ohne leere Felder | OK |  |
| 7 | Daten rein ASCII | OK | alle ASCII |
| 8 | Anzahl pro Typ exakt | OK | none: 1630/1630; E2: 40/40; E3: 40/40; E5: 20/20; E6: 80/80; E7: 30/30; E8: 20/20; E9: 40/40; E10: 40/40; E11: 30/30; E12: 30/30 |
| 9 | Timestamps pro Fall streng monoton | OK | 0 Verstoesse |
| 10 | Keine Events nach dem Stichtag | OK | 0 Verstoesse |
| 11 | Events nur Mo bis Fr, 08:00 bis 17:00 | OK | 0 Faelle betroffen |
| 12 | Erstes Event = Auftrag erfassen | OK | 0 Verstoesse |
| 13 | Fallstart zwischen 2026-01-05 und 2026-06-30 | OK | 2026-01-05 bis 2026-06-30 |
| 14 | Kein Stichtag nach dem Datenabzug 2026-10-31 | OK | spaetester Stichtag 2026-10-12 |
| 15 | Rolle je Aktivitaet = spec.process.role_by_activity | OK | 0 Verstoesse |
| 16 | 3 bis 4 Ressourcen pro Rolle | OK | Buchhaltung: 3; Credit Management: 3; Kundendienst: 3; Lager/Logistik: 4; Vertrieb: 4 |
| 17 | Nur Aktivitaeten aus spec.process | OK | ok |
| 18 | Alle neuen Aktivitaeten kommen im Log vor | OK | alle 10 |
| 19 | Betraege > 0 genau dann, wenn das zugehoerige Event im Log steht | OK | 0 Verstoesse |
| 20 | restock_date gesetzt genau dann, wenn 'Ware nachbestellen' im Log steht | OK | 0 Verstoesse |
| 21 | Nach 'Auftrag stornieren' hoechstens 'Fall abschliessen' | OK | 0 Verstoesse |
| 22 | Regeln aus v2.1.0 und Annahme Teillieferung entscheiden ueber Faelle (je mindestens 5) | OK | E8 Storno nach Teillieferung ohne Versand: 6; Retoure ohne vorherige Rechnung > 10 Tage: 12; Nachbestellung mit Wareneingang, Restock >= Termin: 9; Nachbestellung storniert, Restock >= Termin: 12; Teillieferung ohne Versand und Storno (E3 oder E12): 16 |
| 23 | Trigger je Fall = Ground Truth (inkl. Ketten mit E6) | OK | 0 Abweichungen |
| 24 | Erkannter Typ nach Prioritaet = exception_type | OK | 0 Abweichungen |
| 25 | Kausale Ketten vorhanden (E8, E9, E11 jeweils mit E6) | OK | E11+E6: 14; E8+E6: 4; E9+E6: 7 |
| 26 | allowed_action_sets entsprechen spec_v2 | OK | 0 Abweichungen |
| 27 | expected_target_role entspricht spec_v2 | OK | 0 Abweichungen; (leer): 1840; Buchhaltung: 60; Credit Management: 60; Kundendienst: 20; Vertrieb: 20 |
| 28 | Freitext-Kategorie = Vorlagen-Kategorie (Regex-Abgleich) | OK | 0 Abweichungen |
| 29 | E6: 20 Faelle je Kategorie | OK | complaint: 20; irrelevant: 20; payment_announced: 20; payment_difficulty: 20 |
| 30 | Happy Path: alle 8 Varianten vorhanden | OK | aendern: 183; teillieferung: 65; nachbestellung: 65; storno: 52; erinnerung: 47; mahnung2: 33; reklamation: 29; rechnungskorrektur: 23 |
| 31 | Happy Path: Grenzfaelle fuer E2, E3, E6, E9, E10, E11, E12 | OK | e10: 12; e11: 11; e12: 11; e2: 12; e3: 12; e6: 12; e9: 12 |
| 32 | Happy Path: Negativfaelle (Retoure vor Rechnung, Storno bei Nachbestellung) | OK | e11_pre_invoice: 12; e12_storno: 12 |
| 33 | Jede Variante auch in Ausnahmefaellen | OK | Auftrag aendern: 44; Teillieferung: 35; Zahlungserinnerung: 44; Mahnung Stufe 2: 15; Ware nachbestellen: 84; Wareneingang Lager: 54; Reklamation erfassen: 37; Retoure erfassen: 37; Gutschrift erstellen: 7; Rechnung korrigieren: 17; Auftrag stornieren: 20 |
| 34 | Spuren je Ausnahmetyp: mindestens 3, haeufigste hoechstens 70 % | OK | E2: 4 (60%); E3: 15 (22%); E5: 6 (35%); E6: 15 (36%); E7: 4 (57%); E8: 8 (30%); E9: 12 (48%); E10: 11 (32%); E11: 9 (40%); E12: 7 (53%) |
| 35 | Info: Happy Path abgeschlossen | OK | 990 von 1630 (60.7%) |
| 36 | Wiederholbarkeit: weiterer Lauf byte-identisch (SHA-256) | OK | event_log.csv: 70d8d87d1e73; cases.csv: 6e5cb98d9d6d; ground_truth.csv: d00dc4ee48d5 |

## Typen

| Typ | n | Events Mittel | Freitext |
|---|---|---|---|
| none | 1630 | 8.5 | 10% |
| E2 | 40 | 1.8 | 12% |
| E3 | 40 | 5.1 | 8% |
| E5 | 20 | 9.6 | 10% |
| E6 | 80 | 8.2 | 100% |
| E7 | 30 | 1.8 | 10% |
| E8 | 20 | 7.9 | 20% |
| E9 | 40 | 8.7 | 5% |
| E10 | 40 | 10.5 | 12% |
| E11 | 30 | 10.1 | 3% |
| E12 | 30 | 5.5 | 7% |

## Letzte Aktivitaet zum Stichtag je Typ

| Letzte Aktivitaet | none | E2 | E3 | E5 | E6 | E7 | E8 | E9 | E10 | E11 | E12 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Auftrag aendern | 27 | 0 | 1 | 0 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| Auftrag bestaetigen | 57 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19 |
| Auftrag erfassen | 38 | 13 | 0 | 0 | 0 | 9 | 0 | 0 | 0 | 0 | 0 |
| Auftrag stornieren | 29 | 0 | 0 | 0 | 0 | 0 | 20 | 0 | 0 | 0 | 0 |
| Fall abschliessen | 990 | 0 | 0 | 12 | 0 | 0 | 0 | 14 | 0 | 0 | 0 |
| Kommissionieren | 57 | 0 | 7 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Kreditpruefung | 66 | 27 | 6 | 0 | 0 | 20 | 0 | 0 | 0 | 0 | 0 |
| Mahnung Stufe 2 | 0 | 0 | 0 | 0 | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| Rechnung korrigieren | 1 | 0 | 0 | 0 | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| Rechnung stellen | 71 | 0 | 0 | 0 | 46 | 0 | 0 | 26 | 0 | 0 | 0 |
| Retoure erfassen | 23 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 30 | 0 |
| Teillieferung | 0 | 0 | 11 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| Verfuegbarkeitspruefung | 55 | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Versenden | 75 | 0 | 0 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Ware nachbestellen | 1 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| Wareneingang Lager | 11 | 0 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Zahlung zuordnen | 66 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 40 | 0 | 0 |
| Zahlungseingang | 63 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Zahlungserinnerung | 0 | 0 | 0 | 0 | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
