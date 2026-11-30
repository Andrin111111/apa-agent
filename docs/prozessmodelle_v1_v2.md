# Prozessmodelle O2C: v1 und v2

Quelle: `spec/spec.yaml` (v0.5.0, v1) und `spec/spec_v2.yaml` (v2.3.0, freigegeben 30.11.2026). Reihenfolge der Varianten nach `src/generate_log.py` und `src/generate_log_v2.py`. Die Diagramme sind Mermaid und werden auf GitHub und in den meisten Markdown-Editoren gerendert.

**Legende**

- Durchgezogener Kasten: Happy-Path-Schritt. Gestrichelter Kasten: zulässige Variante.
- Farbe = Rolle: Vertrieb (blau), Credit Management (orange), Lager/Logistik (grün), Buchhaltung (violett), Kundendienst (rot).
- Pfeil mit Text: Verzweigung oder optionaler Pfad.

---

## 1. Prozess v1 (8 Schritte, 3 Varianten, 5 Rollen)

```mermaid
flowchart LR
    classDef vertrieb fill:#dbeafe,stroke:#2563eb,color:#111
    classDef credit fill:#ffedd5,stroke:#ea580c,color:#111
    classDef lager fill:#dcfce7,stroke:#16a34a,color:#111
    classDef buch fill:#ede9fe,stroke:#7c3aed,color:#111
    classDef variant stroke-dasharray: 5 4

    S([Start]) --> A1["1 Auftrag erfassen"]:::vertrieb
    A1 --> A2["2 Kreditprüfung"]:::credit
    A2 --> A3["3 Auftrag bestätigen"]:::vertrieb
    A3 --> A4["4 Kommissionieren"]:::lager
    A4 --> A5["5 Versenden"]:::lager
    A5 --> A6["6 Rechnung stellen"]:::buch
    A6 --> A7["7 Zahlungseingang"]:::buch
    A7 --> A8["8 Fall abschliessen"]:::buch
    A8 --> E([Ende])

    V1["Auftrag ändern<br/>(1 bis 2 mal)"]:::vertrieb
    V2["Teillieferung"]:::lager
    V3["Zahlungserinnerung<br/>(Mahnstufe 1)"]:::buch
    class V1,V2,V3 variant

    A1 -. "früh: vor Kreditprüfung" .-> V1 -.-> A2
    A3 -. "spät: nach Bestätigung" .-> V1 -.-> A4
    A4 -. optional .-> V2 -.-> A5
    A6 -. "nach Fälligkeit" .-> V3 -.-> A7
```

### Rollen und Aktivitäten v1 (11 Aktivitäten)

| Rolle | Aktivitäten |
|---|---|
| Vertrieb | Auftrag erfassen, Auftrag bestätigen, Auftrag ändern |
| Credit Management | Kreditprüfung |
| Lager/Logistik | Kommissionieren, Versenden, Teillieferung |
| Buchhaltung | Rechnung stellen, Zahlungseingang, Zahlungserinnerung, Fall abschliessen |
| Kundendienst | (keine Aktivität im Prozess, nur Zielrolle für A5 bei E6 complaint) |

### Ausnahmen v1

| Typ | Name | Art | Trigger | Erlaubte Aktionen |
|---|---|---|---|---|
| E2 | Kreditlimit überschritten | deterministisch | `order_value + open_items > credit_limit` | A6 (Credit Management) |
| E3 | Lieferverzögerung | deterministisch | Liefertermin in weniger als 2 Tagen und kein `Versenden` | A4, A2 oder A4+A2 |
| E5 | Rechnung vor Versand | deterministisch | `Rechnung stellen` ohne oder vor `Versenden` | A6 (Buchhaltung) + A7 |
| E6 | Zahlungsverzug mit Kundenkommunikation | Ermessen | Rechnungsdatum + Zahlungsziel < Stichtag, kein `Zahlungseingang`; Freitext als Kontext | je Freitext-Kategorie: A5 (Kundendienst), A0, A6 (Credit Management), A3 |
| E7 | Zielkonflikt | Ermessen | E2 und E3 gleichzeitig | offen (Labeling), Freigabe nötig |

E5 und E7 werden im Log erzeugt, aber nicht im Pilot bewertet.

---

## 2. Prozess v2 (10 Schritte, 11 Varianten, 5 Rollen)

```mermaid
flowchart LR
    classDef vertrieb fill:#dbeafe,stroke:#2563eb,color:#111
    classDef credit fill:#ffedd5,stroke:#ea580c,color:#111
    classDef lager fill:#dcfce7,stroke:#16a34a,color:#111
    classDef buch fill:#ede9fe,stroke:#7c3aed,color:#111
    classDef kunde fill:#fee2e2,stroke:#dc2626,color:#111
    classDef variant stroke-dasharray: 5 4
    classDef neu stroke-width:3px

    S([Start]) --> A1["1 Auftrag erfassen"]:::vertrieb
    A1 --> A2["2 Kreditprüfung"]:::credit
    A2 --> A3["3 Verfügbarkeitsprüfung"]:::lager
    A3 --> A4["4 Auftrag bestätigen"]:::vertrieb
    A4 --> A5["5 Kommissionieren"]:::lager
    A5 --> A6["6 Versenden"]:::lager
    A6 --> A7["7 Rechnung stellen"]:::buch
    A7 --> A8["8 Zahlungseingang"]:::buch
    A8 --> A9["9 Zahlung zuordnen"]:::buch
    A9 --> A10["10 Fall abschliessen"]:::buch
    A10 --> E([Ende])
    class A3,A9 neu

    AEND["Auftrag ändern"]:::vertrieb
    NACH["Ware nachbestellen<br/>(setzt restock_date)"]:::lager
    WE["Wareneingang Lager"]:::lager
    TEIL["Teillieferung"]:::lager
    RKORR["Rechnung korrigieren"]:::buch
    REKL["Reklamation erfassen"]:::kunde
    RET["Retoure erfassen"]:::lager
    GUTS["Gutschrift erstellen<br/>(setzt credit_note_amount)"]:::buch
    ERIN["Zahlungserinnerung<br/>(Mahnstufe 1)"]:::buch
    MAHN["Mahnung Stufe 2"]:::buch
    STORNO["Auftrag stornieren"]:::vertrieb
    class AEND,NACH,WE,TEIL,RKORR,REKL,RET,GUTS,ERIN,MAHN,STORNO variant

    A1 -. "früh" .-> AEND -.-> A2
    A3 -. "Bestand fehlt" .-> NACH -.-> A4
    A4 -. "spät" .-> AEND -.-> A5
    NACH -. "Ware eingetroffen" .-> WE -.-> A5
    A5 -. optional .-> TEIL -.-> A6
    A7 -. "falscher Betrag" .-> RKORR -.-> A8
    A7 -. "Mangel" .-> REKL -.-> RET -.-> GUTS -.-> A8
    A6 -. "Mangel vor Rechnung" .-> REKL
    A7 -. "nach Fälligkeit" .-> ERIN -.-> A8
    ERIN -. "weiter überfällig" .-> MAHN -.-> A8

    A4 -. "vor Versand" .-> STORNO
    A6 -. "nach Versand" .-> STORNO
    TEIL -. "nach Teillieferung" .-> STORNO
    A7 -. "nach Rechnung" .-> STORNO
    STORNO -. "höchstens" .-> A10
```

Fett umrandet: neue Happy-Path-Schritte gegenüber v1 (Verfügbarkeitsprüfung, Zahlung zuordnen).

Hinweise zum Ablauf:

- **Auftrag ändern** kommt vor der Kreditprüfung (früh) oder nach der Bestätigung (spät) vor, jeweils ein- bis zweimal.
- **Ware nachbestellen** folgt direkt auf die Verfügbarkeitsprüfung. **Wareneingang Lager** liegt am `restock_date`, vor dem Kommissionieren. Bei E12 kann der vorhandene Bestand vorher als Teillieferung hinausgehen, der Rest ist noch nachbestellt.
- **Reklamation, Retoure, Gutschrift** folgen auf die Rechnung. Ohne Gutschrift bleibt die Retoure offen (Basis von E11). Seit Daten v2.2.0 gibt es auch Reklamation und Retoure nach dem Versand vor der Rechnung (12 Negativfälle, kein E11, die Rechnung ist noch anzupassen).
- **Auftrag stornieren** ist ein Endpfad. Danach folgt höchstens noch `Fall abschliessen`. Bei Storno vor Versand folgt der Abschluss in 35 von 64 Fällen, nach Versand, Teillieferung oder Rechnung (E8) endet der Fall im Log immer ohne Abschluss (20 von 20). Daten v2.2.0.
- **E5-Verlauf:** `Rechnung stellen` vor `Versenden` ist keine Variante, sondern die Ausnahme E5 (Reihenfolge vertauscht).

### Rollen und Aktivitäten v2 (21 Aktivitäten)

| Rolle | Aktivitäten |
|---|---|
| Vertrieb | Auftrag erfassen, Auftrag bestätigen, Auftrag ändern, Auftrag stornieren |
| Credit Management | Kreditprüfung |
| Lager/Logistik | Verfügbarkeitsprüfung, Ware nachbestellen, Wareneingang Lager, Kommissionieren, Versenden, Teillieferung, Retoure erfassen |
| Kundendienst | Reklamation erfassen |
| Buchhaltung | Rechnung stellen, Rechnung korrigieren, Gutschrift erstellen, Zahlungseingang, Zahlung zuordnen, Zahlungserinnerung, Mahnung Stufe 2, Fall abschliessen |

### Ausnahmen v2

Unverändert aus v1: E2, E5, E6, E7. Geändert: E3. Neu: E8 bis E12.

| Typ | Name | Art | Trigger | Erlaubte Aktionen | Status |
|---|---|---|---|---|---|
| E2 | Kreditlimit überschritten | deterministisch | `order_value + open_items > credit_limit` | A6 (Credit Management) | wie v1 |
| E3 | Lieferverzögerung | deterministisch | Liefertermin in weniger als 2 Tagen, kein `Versenden`, **kein `Auftrag stornieren`** | A4, A2 oder A4+A2 | geändert |
| E5 | Rechnung vor Versand | deterministisch | `Rechnung stellen` ohne oder vor `Versenden` | A6 (Buchhaltung) + A7 | wie v1, nicht evaluiert |
| E6 | Zahlungsverzug mit Kundenkommunikation | Ermessen | Rechnungsdatum + Zahlungsziel < Stichtag, kein `Zahlungseingang` | je Freitext-Kategorie: A5 (Kundendienst), A0, A6 (Credit Management), A3 | wie v1 |
| E7 | Zielkonflikt | Ermessen | E2 und E3 gleichzeitig | offen (Labeling) | wie v1, nicht evaluiert |
| E8 | Stornierung nach Versand | deterministisch (seit v2.3.0, J4) | `Auftrag stornieren` nach `Versenden` oder `Teillieferung` | A6 (Vertrieb) | neu |
| E9 | Preisabweichung Rechnung vs. Auftrag | deterministisch | `Rechnung stellen` erfasst, `invoice_amount > 0` und `abs(invoice_amount - order_value) > 1 CHF` | A5 (Buchhaltung) oder A5+A2 | neu |
| E10 | Unterzahlung | deterministisch | `invoice_amount - credit_note_amount - paid_amount > 1 CHF` nach `Zahlungseingang` | A1 | neu |
| E11 | Retoure ohne Gutschrift | deterministisch | Retoure nach Rechnung, keine Gutschrift danach, mehr als 10 Tage | A5 (Buchhaltung), A5+A2, A5+A4 oder A5+A4+A2 | neu |
| E12 | Verfügbarkeitsengpass | deterministisch | `Ware nachbestellen`, kein Wareneingang, kein Versand, kein Storno, `restock_date >= promised_delivery_date` | A2 oder A2+A4 | neu |

Neue Fallattribute: `restock_date`, `invoice_amount`, `credit_note_amount`, `paid_amount`.

**Kausale Ketten:** E8, E9 und E11 treten teils zusammen mit E6 auf (Zahlungsverzug als Folge). Priorität bei mehreren Treffern: E8 > E5 > E11 > E9 > E10 > E6 > E2 > E3 > E12 (Ursache vor Symptom). E7 (E2 und E3) geht allen vor. Teillieferung zählt nur bei E8 als Versand (Annahme, v2.1.1).

---

## 3. Vergleich v1 und v2

| | v1 | v2 |
|---|---|---|
| Happy-Path-Schritte | 8 | 10 (+ Verfügbarkeitsprüfung, Zahlung zuordnen) |
| Zulässige Varianten | 3 | 11 |
| Aktivitäten gesamt | 11 | 21 |
| Rollen | 5 | 5 |
| Ausnahmetypen | E2, E3, E5, E6, E7 | + E8, E9, E10, E11, E12 |
| Im Pilot / in der Auswertung | E2, E3, E6 | Vorschlag: E2, E3, E6, E8 bis E12 |
| Fallattribute | 9 | 13 |
| Fälle | 1000 | 2000 |
| Events | 5905 | 16'393 (Daten v2.2.0) |
| Ausnahmequote | 30 % (300 Fälle) | 18,5 % (370 Fälle) |

---

## 4. Annahmen und Grenzen

**Zielbild.** Beide Modelle bilden einen prototypischen Order-to-Cash-Prozess ab. Sie beschreiben keinen realen Prozess einer bestimmten Firma. Die Ausnahmequote ist von der Praxis inspiriert, aber nicht daraus abgeleitet.

**Ausnahmequote (v1: 30 %, v2: 18,5 %).**

- Beide Werte sind Designentscheide und nicht durch eine Studie belegt. Eine Studie, die eine allgemeine Ausnahmequote für O2C-Prozesse angibt, wurde nicht gefunden (Recherche November 2026).
- v1 setzt 30 %, damit jeder Typ genug Fälle für die Auswertung hat. v2 senkt auf 18,5 %, weil das näher an der Praxis liegt, verteilt die Ausnahmen aber auf mehr Typen.
- Die Fallstudien streuen stark (siehe Tabelle unten). Ein einzelner Praxiswert lässt sich daraus nicht ableiten.
- Die Ergebnisse gelten für die gesetzte Quote. Die Sensitivität prüft Abschnitt 5.

**Ausnahmetypen.** E2, E3, E5, E6 und E7 stammen aus dem Projektentwurf (v1). E8 bis E12 sind aus Fachwissen entworfen. Für keinen Typ gibt es eine Quelle, die Definition oder Trigger vorgibt. Die Aktionsmengen von E8 bis E12 hat Jan am 30.11.2026 freigegeben (E11 mit A5 an die Buchhaltung, weil sie die Gutschrift erstellt). Ausgewertet werden E2, E3, E6 und E8 bis E12. E5 und E7 bleiben Konzept.

**Prozessablauf.** v2 wurde aus Fachwissen entworfen, nicht aus einem Referenzmodell abgeleitet. Der nachträgliche Abgleich mit dem UiPath-Referenzmodell (SAP O2C, Variante «Sales from Stock») steht unten. Der Kern stimmt überein. Die Schritte davor und danach sowie die meisten Varianten sind eine Ergänzung aus Fachwissen.

**Vereinfachungen in den Triggern v2 (Limitation, Entscheid J3 vom 29.11.2026).** Zahlen aus den Daten v2.2.0.

- **E12 ohne Durchlaufzeit.** E12 vergleicht nur `restock_date >= promised_delivery_date`. Ware, die kurz vor dem Liefertermin eintrifft, gilt als rechtzeitig, obwohl danach noch Kommissionieren (Median 14 Arbeitsstunden) und Transport (im Generator 1 bis 5 Tage nach Versand) folgen. Das betrifft die 11 Grenzfälle E12 im Happy Path (`restock_date` 1 Tag vor dem Termin, bei 3 über ein Wochenende): Fachlich wären sie wahrscheinlich verspätet, nach Spec sind sie kein E12. Spätestens wenn der Termin in die E3-Schwelle fällt, löst E3 aus. Abhilfe wäre ein Parameter `lead_days` (`restock_date + lead_days >= promised_delivery_date`). Er wird nur umgesetzt, wenn Zeit bleibt.
- **E9 auch auf abgeschlossenen Fällen.** E9 hat keine Stadiumsbedingung. 14 von 40 E9-Fällen sind abgeschlossen, der Kunde hat den falschen Betrag bezahlt. Fachlich ist das eine Nachkontrolle (Rückerstattung oder Nachforderung), keine laufende Ausnahme. Dasselbe gilt für E5 (12 von 20 abgeschlossen, wie v1). Die Auswertung bewertet diese Fälle wie alle anderen. Eine Einschränkung auf laufende Fälle wäre eine Spec-Änderung.

**E8 in der Auswertung (Entscheid J4 vom 29.11.2026).** E8 ist in der Spec als `judgement` geführt, hat aber genau eine zulässige Aktion (A6 an Vertrieb) und keinen Kontext, der die Wahl beeinflusst (kein Freitext-Bezug, keine Kategorie). In der Auswertung zählt E8 deshalb zu den deterministischen Typen: Die Baseline liegt per Konstruktion richtig, ein Mehrwert des Agenten ist bei E8 nicht messbar. Seit v2.3.0 führt die Spec E8 als `deterministic` (Freigabe A1 vom 30.11.2026).

### Abgleich mit einem Referenzmodell

Verglichen wird das **Main process**-Modell des SAP-O2C-Connectors von UiPath Process Mining (Version 2021.10, laut URL; die Seiten zeigen weder Version noch Datum). Die Seite nennt zwei Referenzmodelle, beide für den Happy Path: *Main process* und *Down payment request*. Sie zeigen nur Abläufe mit einem Beleg je Typ. Main process: *Create SO item, Create delivery item, Post goods issue, Create invoice item, Create accounting document, Receive payment*. Die Beschreibungsseite nennt vier Phasen (Sales Order, Delivery, Invoicing, Accounting) und als Beispiele («for example») die Teilprozesse Credit memo, Return und Down payment. Der Connector beruht auf der Variante «Sales from Stock», die Abläufe ausschliesst, in denen Ware erst bestellt oder produziert werden muss.

| Referenzmodell (UiPath) | v2 | Bewertung |
|---|---|---|
| Create SO item | Auftrag erfassen | entspricht |
| Create delivery item | Kommissionieren | entspricht sinngemäss (Lieferbeleg und Kommissionierung sind in SAP getrennte Schritte, hier zusammengefasst) |
| Post goods issue | Versenden | entspricht sinngemäss |
| Create invoice item | Rechnung stellen | entspricht |
| Create accounting document | Zahlung zuordnen | nur teilweise: In SAP entsteht der Buchhaltungsbeleg bei der Fakturierung, die Zahlung wird danach verbucht. v2 bildet das Ausbuchen des offenen Postens nach dem Zahlungseingang ab |
| Receive payment | Zahlungseingang | entspricht |
| Teilprozess Credit memo | Gutschrift erstellen | entspricht |
| Teilprozess Return | Retoure erfassen | entspricht |
| Teilprozess Down payment (Modell «Down payment request») | nicht abgebildet | Lücke, kein Anzahlungsprozess in v2 |
| (ausgeschlossen durch «Sales from Stock») | Ware nachbestellen, Wareneingang Lager | Ergänzung ausserhalb der Referenzvariante: Die Quelle schliesst Abläufe mit Nachbestellung ausdrücklich aus. E12 stützt sich daher nicht auf diese Quelle |
| (nicht im Modell) | Kreditprüfung, Verfügbarkeitsprüfung, Auftrag bestätigen, Fall abschliessen | Ergänzung aus Fachwissen. Das Modell beginnt beim Auftrag und endet bei der Zahlung |
| (nicht im Modell) | Auftrag ändern, Teillieferung, Reklamation, Rechnung korrigieren, Zahlungserinnerung, Mahnung Stufe 2, Auftrag stornieren | Ergänzung aus Fachwissen. Die UiPath-Seiten nennen diese Varianten nicht |

**Ergebnis.** Der Kern (Auftrag, Lieferung, Warenausgang, Rechnung, Zahlung) stimmt mit dem Referenzmodell überein. Zwei der drei als Beispiel genannten Teilprozesse (Gutschrift, Retoure) sind abgedeckt, der Anzahlungsprozess nicht. Er wird bewusst weggelassen (Entscheid 30.11.2026): Er bringt keinen neuen Ausnahmetyp, den die Fragestellung braucht. Nachbestellung und Wareneingang liegen ausserhalb der Referenzvariante «Sales from Stock». Die übrigen Schritte und Varianten sind eine bewusste Erweiterung, die sich nicht auf diese Quelle stützen lässt.

**Grenzen des Abgleichs.**

- Die Quelle ist Anbieterdokumentation, keine wissenschaftliche Arbeit.
- Das Referenzmodell zeigt nur Fälle mit einem Beleg je Typ. Varianten wie Storno, Mahnung oder Rechnungskorrektur nennt die Seite nicht.
- Ein Abgleich mit den SAP Best Practices (Scenario «Sales from Stock») steht aus. Die Suche lieferte dazu keine prüfbare Schrittliste.

### Quellen

Seitenangaben stehen nur dort, wo ich sie prüfen konnte. «Abschn.» bedeutet: Der Artikel wurde online gelesen und zeigt keine gedruckten Seitenzahlen. Nutze für die Zitation die Seiten in der PDF-Fassung und prüfe sie.

| Quelle | Was sie belegt | Fundstelle | Geprüft |
|---|---|---|---|
| Kääriä, E. und Shamsuzzoha, A. (2024): Improvement of an order-to-cash business process by deploying lean six sigma tools: a case study. *International Journal of Productivity and Performance Management*, 73(11), S. 161–189. https://doi.org/10.1108/IJPPM-01-2022-0050 | Fallstudie einer Firma (249 Verkaufsfälle, April 2018 bis September 2019). Gutschriftenquote 46 %, durchschnittlich 12 manuelle Änderungen je Auftrag, Billing-Block-Quote 97 %, 2,8 Billing-Block-Updates je Auftrag. Keine allgemeine Quote und kein externer Benchmark. | S. 161–189; Abschn. 1 (46 %), Abschn. 5.2.1 (12 Änderungen), Abschn. 5.2.2 (97 %, 2,8). Exakte Seitenzahl je Wert noch zu ergänzen. | Ja, online gelesen |
| APQC: Perfect order performance (Benchmark-Kennzahl). https://www.apqc.org/what-we-do/benchmarking/open-standards-benchmarking/measures/perfect-order-performance | Definition der Kennzahl. Ein Median von 88 % über 13'790 Organisationen stammt aus einer Sekundärquelle (Umbrex), nicht aus dem APQC-Original. | Webseite ohne Seitenzahl, Abrufdatum eintragen | Nein, APQC-Seite war nicht abrufbar (HTTP 403). Wert unbestätigt |
| APQC: Touchless order performance, via SDCExec. https://www.sdcexec.com/sourcing-procurement/article/21137951/apqc-touchless-order-performance | Definition: Anteil Aufträge ohne manuellen Eingriff. Es wurde keine Prozentzahl gefunden. | Webartikel ohne Seitenzahl | Nur Suchergebnis |
| McKinsey: Finding hidden value with order-to-cash optimization. https://www.mckinsey.com/business-functions/operations/our-insights/finding-hidden-value-with-order-to-cash-optimization | Allgemeine Beschreibung von O2C-Optimierung. Zahlen nicht geprüft, nicht zitieren, bevor sie gelesen sind. | PDF-Seite offen | Nein, Abruf scheiterte (Zeitüberschreitung) |
| Fleig, Augenstein und Maedche (KIT): Process Mining für SAP O2C und P2P, Standard vs. individuelles To-be. https://publikationen.bibliothek.kit.edu/1000084169/15242322 | Quelle für die Verwendung von SAP-O2C-Referenzmodellen. Dokument hat 8 Seiten. Titel, Jahr und Venue noch zu ergänzen. | Seite offen | Nein, Text nicht lesbar |
| UiPath: Order-to-Cash Reference models, UiPath Process Mining (standalone), Version 2021.10, User Guide. https://docs.uipath.com/process-mining/standalone/2021.10/user-guide/order-to-cash-reference-models (Abruf November 2026, erneut geprüft 29.11.2026) | Anbieterdokumentation: Modell «Main process» mit 6 Aktivitäten und Modell «Down payment request» mit 10 Aktivitäten (Create invoice item zweimal), beide Happy Path, ein Beleg je Typ. Grundlage des Abgleichs in Abschnitt 4. Kein wissenschaftlicher Beleg. | Webseite ohne Seitenzahl, Tabelle «Reference model / Activities» | Ja, online gelesen |
| UiPath: Order-to-Cash Process in UiPath Process Mining (gleiche Version). https://docs.uipath.com/process-mining/standalone/2021.10/user-guide/order-to-cash-process-in-uipath-process-mining (Abruf November 2026) | Vier Phasen (Sales Order, Delivery, Invoicing, Accounting), Variante «Sales from Stock» (ohne Abläufe, in denen Ware erst bestellt oder produziert wird), Teilprozesse als Beispiele: Credit memo, Return, Down payment. Kreditprüfung, Verfügbarkeitsprüfung, Änderung, Storno, Mahnung, Rechnungskorrektur und Teillieferung kommen auf beiden Seiten nicht vor. | Webseite ohne Seitenzahl, Abschnitte «Process» und «Subprocesses» | Ja, online gelesen |

Nicht belegt bleibt: Gibt es einen Branchenwert für die Quote von Auftragsänderungen, Retouren, Rechnungsstreitigkeiten oder Unterzahlungen? Dafür habe ich keine Quelle gefunden. Nächster Schritt wäre eine Suche in BPM- und CAiSE-Proceedings oder ein Zugriff auf die APQC-Daten.

---

## 5. Geplant (nice-to-have): Ergebnisvergleich bei anderen Ausnahmequoten

**Ziel.** Zeigen, dass die Aussagen (Agent gegen Baseline, Fehlerarten) nicht von der gewählten Quote von 18,5 % abhängen. Das ist keine Pflicht für die Abgabe.

**Quoten.**

| Lauf | Ausnahmequote | Zweck |
|---|---|---|
| Q-niedrig | rund 12 % | nahe am APQC-Median der Perfect Order Rate, sofern bestätigt (Mangelquote 100 % minus 88 %) |
| Q-Basis | 18,5 % | v2 (freigegeben) |
| Q-hoch | 30 % | wie v1, Vergleichbarkeit mit dem Pilot |

**Vorgehen.**

1. Aus `spec_v2.yaml` je Lauf eine Kopie mit angepasster `data_generation.distribution` erzeugen. Alle Ausnahmeanteile werden proportional skaliert, der Anteil Happy Path gleicht aus. Seed, Varianten, Grenzfälle und Rollen bleiben gleich.
2. Je Lauf Daten erzeugen (`generate_log_v2.py`), prüfen (`validate_log_v2.py`) und erkennen (`detect_v2.py`) in eigenen Ordnern, zum Beispiel `data/v2_q12/`. So bleiben `data/v2/` und `out/v2/` unverändert.
3. Dieselben Metriken in allen drei Läufen berechnen: Baseline und Agent, je Ausnahmetyp, dazu Fehlalarme auf Happy-Path-Fällen und Enthaltungsquote.
4. Die Ergebnisse in einer Tabelle nebeneinanderstellen (Läufe als Spalten, Typen als Zeilen) und beschreiben, welche Aussagen gleich bleiben und welche kippen.

**Risiken und Hinweise.**

- Bei 12 % sinken die Fallzahlen kleiner Typen stark (E8 bei 2000 Fällen auf rund 11). Dann entweder `n_cases` auf 4000 erhöhen oder Konfidenzintervalle ausweisen und kleine Typen nur gemeinsam auswerten.
- Der Validierungsbericht prüft «Anzahl pro Typ exakt». Das muss je Lauf aus der jeweiligen Spec laufen und nicht gegen die 18,5 %.
- Die Agentenläufe sind teuer (lokales Modell). Möglich ist eine feste Stichprobe je Typ statt aller Fälle. Der Umfang muss festgelegt werden, bevor die Läufe starten.
- v2 hat noch keinen Agent-Prompt, kein Schema für die neuen Typen und keine Metriken (siehe README). Der Vergleich setzt diese Schritte voraus.
