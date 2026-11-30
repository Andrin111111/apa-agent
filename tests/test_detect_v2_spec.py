"""Erkennung v2 gegen die Regeln aus spec/spec_v2.yaml (v2.2.0, Trigger seit v2.1.1 unveraendert).

Geschrieben nach dem Wortlaut der Spec, nicht nach dem Verhalten von src/detect_v2.py.
Alle Faelle sind von Hand gebaut, keiner stammt aus dem Generator. Dazu:
  - ein eigenes Orakel (spec_oracle), das die Trigger direkt aus dem Spec-Text umsetzt und
    die Parameter aus der YAML liest, als zweite Implementierung neben detect_v2
  - Eigenschaftstest mit festem Seed (zufaellige Verlaeufe, Orakel = detect_v2, Prioritaet)
  - Tests auf den erzeugten Daten (Erkennung = Ground Truth, Plausibilitaet, Reproduzierbarkeit)

Begriffe aus der Spec: "vor" und "nach" sind streng (voller Zeitstempel, detection.order_check),
Fristen auf Tagesbasis (detection.granularity), nur Events mit timestamp <= now (AN1).
"""
import hashlib
import random
import subprocess
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta
from pathlib import Path

import _util  # noqa: F401
import pandas as pd
import yaml

import detect_v2
from detect_v2 import evaluate

ROOT = Path(__file__).resolve().parent.parent
SPEC = yaml.safe_load((ROOT / "spec" / "spec_v2.yaml").read_text(encoding="utf-8"))
EX = SPEC["exceptions"]
PRIORITY = SPEC["detection"]["multi_trigger_priority"]
DATA = ROOT / "data" / "v2"

NOW = datetime(2026, 5, 20, 18, 0)          # Mittwoch, Stichtag 18:00 wie im Log
BASE = {"order_value": "1000", "open_items": "0", "credit_limit": "50000", "payment_terms_days": "30",
        "promised_delivery_date": "2026-06-30", "restock_date": "", "invoice_amount": "0",
        "credit_note_amount": "0", "paid_amount": "0", "free_text": ""}


def case(**kw):
    return dict(BASE, **{k: str(v) for k, v in kw.items()})


def evs(*pairs):
    return [{"activity": a, "timestamp": datetime.fromisoformat(t)} for a, t in pairs]


# Bausteine (Daten relativ zu NOW = 20.05.2026)
ORDER = [("Auftrag erfassen", "2026-05-04 09:00"), ("Kreditpruefung", "2026-05-04 11:00"),
         ("Verfuegbarkeitspruefung", "2026-05-04 12:00"), ("Auftrag bestaetigen", "2026-05-04 14:00")]
SHIP = ORDER + [("Kommissionieren", "2026-05-05 10:00"), ("Versenden", "2026-05-06 10:00")]
INV = SHIP + [("Rechnung stellen", "2026-05-07 10:00")]                # faellig 06.06. bei 30 Tagen
PAID = INV + [("Zahlungseingang", "2026-05-15 10:00"), ("Zahlung zuordnen", "2026-05-15 14:00")]
DONE = PAID + [("Fall abschliessen", "2026-05-15 16:00")]


# ---------------------------------------------------------------------------
# Orakel: Trigger direkt aus dem Spec-Text, Parameter aus der YAML
# ---------------------------------------------------------------------------
def spec_oracle(c, events, now, mut=()):
    """Trigger nach Spec-Text. mut schaltet einzelne Regelteile ab (Datenmutanten, R2):
    e8_no_partial, e11_no_invoice, e12_no_receipt, e12_no_storno, partial_is_ship (Teillieferung zaehlt
    bei E3 und E12 als Versand, Gegenteil der Annahme detection.partial_delivery)."""
    ev = [e for e in events if e["timestamp"] <= now]
    today = now.date()

    def ts(act):
        return sorted(e["timestamp"] for e in ev if e["activity"] == act)

    def num(k):
        return int(c[k]) if str(c.get(k, "")).strip() else 0

    def day(k):
        return date.fromisoformat(c[k]) if str(c.get(k, "")).strip() else None

    inv_ts, ship_ts, storno_ts = ts("Rechnung stellen"), ts("Versenden"), ts("Auftrag stornieren")
    out_ts = ship_ts + ts("Teillieferung") if "partial_is_ship" in mut else ship_ts      # nur fuer E3 und E12
    t = set()
    if num("order_value") + num("open_items") > num("credit_limit"):
        t.add("E2")
    prom = day("promised_delivery_date")
    if prom and (prom - today).days < EX["E3"]["params"]["days_threshold"] and not out_ts and not storno_ts:
        t.add("E3")
    if inv_ts and (not ship_ts or inv_ts[0] < ship_ts[0]):
        t.add("E5")
    if inv_ts and not ts("Zahlungseingang") and inv_ts[0].date() + timedelta(days=num("payment_terms_days")) < today:
        t.add("E6")
    first_out = sorted(ship_ts[:1] + ([] if "e8_no_partial" in mut else ts("Teillieferung")[:1]))
    if storno_ts and first_out and first_out[0] < storno_ts[0]:
        t.add("E8")
    tol9, tol10 = EX["E9"]["params"]["tolerance_chf"], EX["E10"]["params"]["tolerance_chf"]
    if inv_ts and num("invoice_amount") > 0 and abs(num("invoice_amount") - num("order_value")) > tol9:
        t.add("E9")
    if ts("Zahlungseingang") and num("invoice_amount") - num("credit_note_amount") - num("paid_amount") > tol10:
        t.add("E10")
    ret = ts("Retoure erfassen")
    if ret and ("e11_no_invoice" in mut or (inv_ts and inv_ts[0] < ret[-1])) and not any(g > ret[-1] for g in ts("Gutschrift erstellen")) \
            and (today - ret[-1].date()).days > EX["E11"]["params"]["days_threshold"]:
        t.add("E11")
    rs = day("restock_date")
    if ts("Ware nachbestellen") and ("e12_no_receipt" in mut or not ts("Wareneingang Lager")) and not out_ts \
            and ("e12_no_storno" in mut or not storno_ts) \
            and rs and prom and rs >= prom:
        t.add("E12")
    if {"E2", "E3"} <= t:
        return t, "E7"
    return t, next((x for x in PRIORITY if x in t), "none")


class Base(unittest.TestCase):
    def run_case(self, c, ev, now=NOW):
        r = evaluate(c, evs(*ev), now)
        o = spec_oracle(c, evs(*ev), now)
        self.assertEqual((set(r["hard_triggers"]), r["detected_type"]), o, "detect_v2 weicht vom Spec-Orakel ab")
        return r

    def assertTriggers(self, c, ev, expected, now=NOW):
        r = self.run_case(c, ev, now)
        self.assertEqual(set(r["hard_triggers"]), set(expected))
        return r


# ---------------------------------------------------------------------------
# 1. Spec-Konformitaet der Konstanten in detect_v2 (hart codiert, nicht aus der Spec gelesen)
# ---------------------------------------------------------------------------
class TestConstantsMatchSpec(unittest.TestCase):
    def test_thresholds(self):
        self.assertEqual(detect_v2.E3_DAYS_THRESHOLD, EX["E3"]["params"]["days_threshold"])
        self.assertEqual(detect_v2.E11_DAYS_THRESHOLD, EX["E11"]["params"]["days_threshold"])
        self.assertEqual(detect_v2.TOLERANCE_CHF, EX["E9"]["params"]["tolerance_chf"])
        self.assertEqual(detect_v2.TOLERANCE_CHF, EX["E10"]["params"]["tolerance_chf"])

    def test_priority(self):
        self.assertEqual(detect_v2.TYPE_PRIORITY, PRIORITY)

    def test_priority_covers_all_hard_types(self):
        hard = {k for k in EX if k != "E7"}
        self.assertEqual(set(PRIORITY), hard)

    def test_required_and_amount_fields(self):          # detection.missing_values, snapshot.amounts
        self.assertEqual(detect_v2.REQUIRED, SPEC["detection"]["missing_values"]["required"])
        self.assertEqual(detect_v2.AMOUNTS, [a.strip() for a in SPEC["snapshot"]["amounts"].split("gelten")[0].split(",")])
        self.assertTrue(set(detect_v2.REQUIRED) | set(detect_v2.AMOUNTS) <= set(SPEC["case_attributes"]))


# ---------------------------------------------------------------------------
# 2. Jede Triggerbedingung einzeln, Grenzen und Negativfaelle
# ---------------------------------------------------------------------------
class TestHappyPath(Base):
    def test_complete_case_no_trigger(self):
        r = self.assertTriggers(case(invoice_amount=1000, paid_amount=1000), DONE, [])
        self.assertEqual(r["detected_type"], "none")
        self.assertFalse(r["routed_to_agent"])

    def test_free_text_only_soft_trigger(self):
        r = self.assertTriggers(case(free_text="Bitte Lieferadresse beachten"), ORDER, [])
        self.assertEqual(r["detected_type"], "none")
        self.assertTrue(r["soft_trigger"])
        self.assertTrue(r["routed_to_agent"])


class TestE2(Base):
    def test_sum_above_limit_fires(self):
        self.assertTriggers(case(open_items=49001), ORDER, ["E2"])

    def test_sum_equal_limit_does_not_fire(self):
        self.assertTriggers(case(open_items=49000), ORDER, [])

    def test_no_stage_condition(self):          # AN2 aus v1: E2 auch nach Versand und Rechnung
        self.assertTriggers(case(open_items=49001, invoice_amount=1000, paid_amount=1000), DONE, ["E2"])


class TestE3(Base):
    def test_days_left_1_fires_2_does_not(self):
        self.assertTriggers(case(promised_delivery_date="2026-05-21"), ORDER, ["E3"])
        self.assertTriggers(case(promised_delivery_date="2026-05-22"), ORDER, [])

    def test_today_and_passed_fire(self):
        self.assertTriggers(case(promised_delivery_date="2026-05-20"), ORDER, ["E3"])
        self.assertTriggers(case(promised_delivery_date="2026-05-10"), ORDER, ["E3"])

    def test_day_granularity_ignores_clock(self):
        c = case(promised_delivery_date="2026-05-22")
        self.assertTriggers(c, ORDER, [], now=datetime(2026, 5, 20, 23, 59))
        self.assertTriggers(c, ORDER, ["E3"], now=datetime(2026, 5, 21, 0, 1))

    def test_shipped_does_not_fire(self):
        self.assertTriggers(case(promised_delivery_date="2026-05-10"), SHIP, [])

    def test_storno_excluded(self):              # change_v2
        ev = ORDER + [("Auftrag stornieren", "2026-05-05 10:00")]
        self.assertTriggers(case(promised_delivery_date="2026-05-10"), ev, [])
        self.assertTriggers(case(promised_delivery_date="2026-05-10"), ev + [("Fall abschliessen", "2026-05-05 12:00")], [])

    def test_partial_delivery_is_not_versenden(self):   # Wortlaut: nur 'Versenden' schliesst aus (AN3 aus v1)
        ev = ORDER + [("Kommissionieren", "2026-05-05 10:00"), ("Teillieferung", "2026-05-06 10:00")]
        self.assertTriggers(case(promised_delivery_date="2026-05-21"), ev, ["E3"])


class TestE5(Base):
    def test_invoice_before_ship_same_day_fires(self):  # Reihenfolge nach Zeitstempel (order_check)
        ev = ORDER + [("Kommissionieren", "2026-05-05 08:30"), ("Rechnung stellen", "2026-05-05 09:00"),
                      ("Versenden", "2026-05-05 15:00")]
        self.assertTriggers(case(invoice_amount=1000), ev, ["E5"])

    def test_invoice_after_partial_delivery_before_ship_fires(self):   # partial_delivery: nur 'Versenden' zaehlt
        ev = ORDER + [("Kommissionieren", "2026-05-05 10:00"), ("Teillieferung", "2026-05-06 10:00"),
                      ("Rechnung stellen", "2026-05-07 10:00"), ("Versenden", "2026-05-08 10:00")]
        self.assertTriggers(case(invoice_amount=1000), ev, ["E5"])

    def test_invoice_without_ship_fires(self):
        self.assertTriggers(case(invoice_amount=1000), ORDER + [("Rechnung stellen", "2026-05-05 09:00")], ["E5"])

    def test_invoice_after_ship_does_not_fire(self):
        self.assertTriggers(case(invoice_amount=1000), INV, [])

    def test_same_timestamp_does_not_fire(self):
        ev = ORDER + [("Versenden", "2026-05-06 10:00"), ("Rechnung stellen", "2026-05-06 10:00")]
        self.assertTriggers(case(invoice_amount=1000), ev, [])


class TestE6(Base):
    def test_overdue_by_one_day_fires(self):
        self.assertTriggers(case(invoice_amount=1000), INV, ["E6"], now=datetime(2026, 6, 7, 18))

    def test_due_today_does_not_fire(self):
        self.assertTriggers(case(invoice_amount=1000), INV, [], now=datetime(2026, 6, 6, 18))

    def test_payment_received_does_not_fire(self):
        self.assertTriggers(case(invoice_amount=1000, paid_amount=1000), PAID, [], now=datetime(2026, 8, 1, 18))

    def test_due_counts_from_first_invoice(self):    # invoice_date = erstes 'Rechnung stellen'
        ev = INV + [("Rechnung stellen", "2026-05-30 10:00")]
        self.assertTriggers(case(invoice_amount=1000), ev, ["E6"], now=datetime(2026, 6, 7, 18))

    def test_reminders_do_not_change_trigger(self):
        ev = INV + [("Zahlungserinnerung", "2026-06-10 10:00"), ("Mahnung Stufe 2", "2026-06-22 10:00")]
        self.assertTriggers(case(invoice_amount=1000), ev, ["E6"], now=datetime(2026, 6, 25, 18))


class TestE7(Base):
    def test_e2_and_e3_is_e7(self):
        r = self.assertTriggers(case(open_items=49001, promised_delivery_date="2026-05-21"), ORDER, ["E2", "E3"])
        self.assertEqual(r["detected_type"], "E7")


    def test_e7_before_all_other_types(self):         # precedence v2.1.1: auch vor E5 und E12
        c = case(open_items=49001, promised_delivery_date="2026-05-21", invoice_amount=1000)
        r = self.assertTriggers(c, ORDER + [("Rechnung stellen", "2026-05-05 10:00")], ["E2", "E3", "E5"])
        self.assertEqual(r["detected_type"], "E7")
        c = case(open_items=49001, promised_delivery_date="2026-05-21", restock_date="2026-05-25")
        r = self.assertTriggers(c, BO, ["E2", "E3", "E12"])
        self.assertEqual(r["detected_type"], "E7")


class TestE8(Base):
    def test_storno_after_ship_fires(self):
        self.assertTriggers(case(), SHIP + [("Auftrag stornieren", "2026-05-08 10:00")], ["E8"])

    def test_storno_after_partial_delivery_fires(self):
        ev = ORDER + [("Kommissionieren", "2026-05-05 10:00"), ("Teillieferung", "2026-05-06 10:00"),
                      ("Auftrag stornieren", "2026-05-08 10:00")]
        self.assertTriggers(case(), ev, ["E8"])

    def test_storno_before_ship_does_not_fire(self):
        self.assertTriggers(case(), ORDER + [("Auftrag stornieren", "2026-05-05 10:00")], [])

    def test_same_day_order_by_timestamp(self):
        ev = ORDER + [("Kommissionieren", "2026-05-05 08:30"), ("Auftrag stornieren", "2026-05-06 09:00"),
                      ("Versenden", "2026-05-06 15:00")]
        self.assertTriggers(case(), ev, [])
        ev = ORDER + [("Kommissionieren", "2026-05-05 08:30"), ("Versenden", "2026-05-06 09:00"),
                      ("Auftrag stornieren", "2026-05-06 15:00")]
        self.assertTriggers(case(), ev, ["E8"])

    def test_same_timestamp_does_not_fire(self):
        self.assertTriggers(case(), ORDER + [("Versenden", "2026-05-06 10:00"), ("Auftrag stornieren", "2026-05-06 10:00")], [])

    def test_first_storno_counts(self):
        ev = ORDER + [("Auftrag stornieren", "2026-05-05 10:00"), ("Versenden", "2026-05-06 10:00"),
                      ("Auftrag stornieren", "2026-05-07 10:00")]
        self.assertTriggers(case(), ev, [])

    def test_storno_after_invoice_fires(self):
        self.assertTriggers(case(invoice_amount=1000), INV + [("Auftrag stornieren", "2026-05-12 10:00")], ["E8"])


class TestE9(Base):
    def test_tolerance_boundaries(self):
        for inv, exp in [(1001, []), (999, []), (1002, ["E9"]), (998, ["E9"]), (1000, [])]:
            with self.subTest(invoice=inv):
                self.assertTriggers(case(invoice_amount=inv), INV, exp)

    def test_no_invoice_amount_does_not_fire(self):
        self.assertTriggers(case(order_value=5000, invoice_amount=0), SHIP, [])

    def test_requires_invoice_event(self):              # v2.1.1: 'Rechnung stellen' in events
        self.assertTriggers(case(invoice_amount=1100), SHIP, [])

    def test_invoice_after_now_does_not_fire(self):    # Betrag zum Stichtag, Rechnung erst nach now (R9)
        self.assertTriggers(case(invoice_amount=1100), SHIP + [("Rechnung stellen", "2026-05-21 10:00")], [])
        self.assertTriggers(case(invoice_amount=1100), SHIP + [("Rechnung stellen", "2026-05-20 10:00")], ["E9"])

    def test_corrected_invoice_does_not_fire(self):  # nach 'Rechnung korrigieren' gilt invoice_amount = order_value
        self.assertTriggers(case(invoice_amount=1000), INV + [("Rechnung korrigieren", "2026-05-08 10:00")], [])

    def test_fires_on_closed_case(self):              # Wortlaut: keine Stadiumsbedingung
        self.assertTriggers(case(invoice_amount=1100, paid_amount=1100), DONE, ["E9"])


class TestE10(Base):
    def test_tolerance_boundaries(self):
        for paid, exp in [(999, []), (998, ["E10"]), (1000, []), (1200, [])]:
            with self.subTest(paid=paid):
                self.assertTriggers(case(invoice_amount=1000, paid_amount=paid), PAID, exp)

    def test_credit_note_reduces_claim(self):
        self.assertTriggers(case(invoice_amount=1000, credit_note_amount=300, paid_amount=700), PAID, [])
        self.assertTriggers(case(invoice_amount=1000, credit_note_amount=300, paid_amount=698), PAID, ["E10"])

    def test_requires_payment_event(self):
        self.assertTriggers(case(invoice_amount=1000, paid_amount=0), INV, [])


RET = INV + [("Reklamation erfassen", "2026-05-08 10:00"), ("Retoure erfassen", "2026-05-09 10:00")]
C11 = case(invoice_amount=1000, payment_terms_days=60)               # kein E6 bis 06.07.


class TestE11(Base):
    def test_day_boundary(self):
        self.assertTriggers(C11, RET, [], now=datetime(2026, 5, 19, 18))        # genau 10 Tage
        self.assertTriggers(C11, RET, ["E11"], now=datetime(2026, 5, 20, 18))   # 11 Tage

    def test_credit_note_after_return_does_not_fire(self):
        self.assertTriggers(C11, RET + [("Gutschrift erstellen", "2026-05-12 10:00")], [])

    def test_credit_note_same_timestamp_is_not_after(self):
        self.assertTriggers(C11, RET + [("Gutschrift erstellen", "2026-05-09 10:00")], ["E11"])

    def test_credit_note_before_return_does_not_count(self):
        ev = INV + [("Reklamation erfassen", "2026-05-08 10:00"), ("Gutschrift erstellen", "2026-05-08 14:00"),
                    ("Retoure erfassen", "2026-05-09 10:00")]
        self.assertTriggers(C11, ev, ["E11"])

    def test_multiple_returns_last_counts(self):
        first = INV + [("Retoure erfassen", "2026-05-08 10:00"), ("Gutschrift erstellen", "2026-05-08 15:00")]
        second = first + [("Retoure erfassen", "2026-05-09 10:00")]
        self.assertTriggers(C11, second, ["E11"])
        self.assertTriggers(C11, second + [("Gutschrift erstellen", "2026-05-11 10:00")], [])
        recent = first + [("Retoure erfassen", "2026-05-15 10:00")]               # letzte Retoure erst 5 Tage alt
        self.assertTriggers(C11, recent, [])

    def test_requires_invoice_before_return(self):
        no_inv = SHIP + [("Reklamation erfassen", "2026-05-07 10:00"), ("Retoure erfassen", "2026-05-08 10:00")]
        self.assertTriggers(case(), no_inv, [])
        late_inv = no_inv + [("Rechnung stellen", "2026-05-08 14:00")]
        self.assertTriggers(C11, late_inv, [])
        same_ts = SHIP + [("Rechnung stellen", "2026-05-08 10:00"), ("Retoure erfassen", "2026-05-08 10:00")]
        self.assertTriggers(C11, same_ts, [])


BO = [("Auftrag erfassen", "2026-05-18 08:00"), ("Kreditpruefung", "2026-05-18 08:30"),
      ("Verfuegbarkeitspruefung", "2026-05-18 09:00"), ("Ware nachbestellen", "2026-05-18 10:00"),
      ("Auftrag bestaetigen", "2026-05-18 14:00")]


class TestE12(Base):
    def test_restock_boundary(self):
        self.assertTriggers(case(promised_delivery_date="2026-05-29", restock_date="2026-05-29"), BO, ["E12"])
        self.assertTriggers(case(promised_delivery_date="2026-05-29", restock_date="2026-06-05"), BO, ["E12"])
        self.assertTriggers(case(promised_delivery_date="2026-05-29", restock_date="2026-05-28"), BO, [])

    def test_empty_restock_date_does_not_fire(self):
        self.assertTriggers(case(promised_delivery_date="2026-05-29", restock_date=""), BO, [])

    def test_requires_backorder_event(self):
        self.assertTriggers(case(promised_delivery_date="2026-05-29", restock_date="2026-06-05"), ORDER, [])

    def test_exclusions(self):
        c = case(promised_delivery_date="2026-05-29", restock_date="2026-06-05")
        for act in ("Wareneingang Lager", "Versenden", "Auftrag stornieren"):
            with self.subTest(excluded_by=act):
                self.assertTriggers(c, BO + [(act, "2026-05-19 10:00")], [])

    def test_partial_delivery_does_not_exclude(self):  # Wortlaut: nur 'Versenden' schliesst aus
        c = case(promised_delivery_date="2026-05-29", restock_date="2026-06-05")
        self.assertTriggers(c, BO + [("Kommissionieren", "2026-05-19 09:00"), ("Teillieferung", "2026-05-19 14:00")], ["E12"])


# ---------------------------------------------------------------------------
# 3. Prioritaeten (multi_trigger_priority) und Ketten
# ---------------------------------------------------------------------------
LATE = datetime(2026, 7, 1, 18)                 # Rechnung 07.05. + 30 Tage ist ueberfaellig


class TestPriority(Base):
    def check(self, c, ev, triggers, winner, now=NOW):
        r = self.assertTriggers(c, ev, triggers, now)
        self.assertEqual(r["detected_type"], winner)

    def test_chains_root_cause_over_e6(self):
        self.check(case(invoice_amount=1000), INV + [("Auftrag stornieren", "2026-05-12 10:00")], ["E8", "E6"], "E8", LATE)
        self.check(case(invoice_amount=1100), INV, ["E9", "E6"], "E9", LATE)
        self.check(case(invoice_amount=1000), RET, ["E11", "E6"], "E11", LATE)

    def test_e5_over_e6_and_e9(self):
        ev = ORDER + [("Rechnung stellen", "2026-05-05 09:00")]
        self.check(case(invoice_amount=1100, promised_delivery_date="2026-12-31"), ev, ["E5", "E6", "E9"], "E5", LATE)

    def test_e8_over_e9(self):
        self.check(case(invoice_amount=1100), INV + [("Auftrag stornieren", "2026-05-12 10:00")], ["E8", "E9"], "E8")

    def test_e11_over_e9_and_e10(self):
        ev = RET + [("Zahlungseingang", "2026-05-12 10:00")]
        self.check(case(invoice_amount=1100, paid_amount=500), ev, ["E11", "E9", "E10"], "E11")

    def test_e9_over_e10(self):
        self.check(case(invoice_amount=1100, paid_amount=1000), PAID, ["E9", "E10"], "E9")

    def test_e6_over_e2(self):
        self.check(case(open_items=49001, invoice_amount=1000), INV, ["E2", "E6"], "E6", LATE)

    def test_e3_over_e12(self):
        self.check(case(promised_delivery_date="2026-05-21", restock_date="2026-05-25"), BO, ["E3", "E12"], "E3")

    def test_e2_over_e12(self):
        self.check(case(open_items=49001, promised_delivery_date="2026-05-29", restock_date="2026-06-05"), BO,
                   ["E2", "E12"], "E2")


class TestMissingValues(Base):
    """detection.missing_values (v2.1.1): Pflichtfeld leer oder fehlend -> Fehler, Betraege leer -> 0."""

    def test_required_field_empty_or_missing_raises(self):
        for key in SPEC["detection"]["missing_values"]["required"]:
            for variant in ("leer", "Leerzeichen", "fehlt"):
                c = case()
                if variant == "fehlt":
                    del c[key]
                else:
                    c[key] = "" if variant == "leer" else "  "
                with self.subTest(field=key, variant=variant), self.assertRaises(ValueError):
                    evaluate(c, evs(*INV), NOW)

    def test_required_field_raises_even_without_events(self):   # nicht erst, wenn eine Regel das Feld braucht
        c = case()
        c["payment_terms_days"] = ""
        with self.assertRaises(ValueError):
            evaluate(c, evs(*ORDER[:1]), NOW)

    def test_empty_amounts_count_as_zero(self):
        c = case(invoice_amount="", credit_note_amount="", paid_amount="")
        self.assertTriggers(c, SHIP, [])
        for key in ("invoice_amount", "credit_note_amount", "paid_amount"):
            c = case()
            del c[key]
            with self.subTest(field=key):
                self.assertTriggers(c, SHIP, [])

    def test_empty_paid_amount_with_payment_event_is_underpayment(self):   # 0 bezahlt -> E10
        self.assertTriggers(case(invoice_amount=1000, paid_amount=""), PAID, ["E10"])

    def test_empty_restock_date_allowed(self):
        self.assertTriggers(case(restock_date=""), ORDER, [])


class TestEventsAfterNow(Base):
    """AN1: Events nach dem Stichtag zaehlen nicht."""

    def test_payment_after_now_keeps_e6(self):
        self.assertTriggers(case(invoice_amount=1000), INV + [("Zahlungseingang", "2026-07-02 10:00")], ["E6"], LATE)

    def test_credit_note_after_now_keeps_e11(self):
        self.assertTriggers(C11, RET + [("Gutschrift erstellen", "2026-05-21 10:00")], ["E11"])

    def test_goods_receipt_after_now_keeps_e12(self):
        c = case(promised_delivery_date="2026-05-29", restock_date="2026-06-05")
        self.assertTriggers(c, BO + [("Wareneingang Lager", "2026-05-21 10:00")], ["E12"])

    def test_shipping_after_now_keeps_e3(self):
        self.assertTriggers(case(promised_delivery_date="2026-05-21"), ORDER + [("Versenden", "2026-05-21 09:00")], ["E3"])

    def test_storno_after_now_no_e8(self):
        self.assertTriggers(case(), SHIP + [("Auftrag stornieren", "2026-05-21 10:00")], [])

    def test_event_on_same_day_after_18h_ignored(self):
        self.assertTriggers(case(), SHIP + [("Auftrag stornieren", "2026-05-20 18:30")], [])


# ---------------------------------------------------------------------------
# 4. Eigenschaftstest: zufaellige Verlaeufe (fester Seed), Orakel = detect_v2, Prioritaet
# ---------------------------------------------------------------------------
ACTS = ["Kreditpruefung", "Verfuegbarkeitspruefung", "Ware nachbestellen", "Wareneingang Lager",
        "Auftrag bestaetigen", "Auftrag aendern", "Kommissionieren", "Teillieferung", "Versenden",
        "Rechnung stellen", "Rechnung korrigieren", "Reklamation erfassen", "Retoure erfassen",
        "Gutschrift erstellen", "Zahlungserinnerung", "Mahnung Stufe 2", "Zahlungseingang",
        "Zahlung zuordnen", "Auftrag stornieren", "Fall abschliessen"]


class TestProperty(unittest.TestCase):
    def test_random_cases_match_oracle_and_priority(self):
        rnd = random.Random(42)
        seen = set()
        for _ in range(5000):
            t = datetime(2026, 4, 1, 9)
            ev = [{"activity": "Auftrag erfassen", "timestamp": t}]
            for a in rnd.sample(ACTS, rnd.randint(0, 9)):
                t += timedelta(days=rnd.randint(0, 9), hours=rnd.randint(0, 4))
                ev.append({"activity": a, "timestamp": t})
            now = datetime(2026, 5, 1, 18) + timedelta(days=rnd.randint(0, 40))
            has = {e["activity"] for e in ev}
            c = case(open_items=rnd.choice([0, 49000, 49001]), payment_terms_days=rnd.choice([14, 30]),
                     promised_delivery_date=(now + timedelta(days=rnd.randint(-3, 6))).date().isoformat(),
                     restock_date=(now + timedelta(days=rnd.randint(-3, 9))).date().isoformat()
                     if "Ware nachbestellen" in has else "",
                     invoice_amount=rnd.choice([1000, 1001, 1002]) if "Rechnung stellen" in has else 0,
                     credit_note_amount=rnd.choice([0, 300]) if "Gutschrift erstellen" in has else 0,
                     paid_amount=rnd.choice([1000, 999, 700, 698]) if "Zahlungseingang" in has else 0)
            r = evaluate(c, ev, now)
            exp = spec_oracle(c, ev, now)
            self.assertEqual((set(r["hard_triggers"]), r["detected_type"]), exp, (c, ev, now))
            hard = set(r["hard_triggers"])
            if not {"E2", "E3"} <= hard:
                self.assertEqual(r["detected_type"], next((x for x in PRIORITY if x in hard), "none"))
            seen |= hard
        self.assertEqual(seen, set(PRIORITY))          # jeder harte Trigger wurde mindestens einmal erzeugt


# ---------------------------------------------------------------------------
# 5. Erzeugte Daten: Erkennung = Ground Truth, Plausibilitaet, Reproduzierbarkeit
# ---------------------------------------------------------------------------
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


class TestGeneratedData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases, cls.events = detect_v2.load(DATA)
        cls.gt = pd.read_csv(DATA / "ground_truth.csv", keep_default_na=False).set_index("case_id")
        cls.ev = pd.read_csv(DATA / "event_log.csv")

    def test_detection_equals_ground_truth_and_oracle(self):
        expected_hard = {"none": set(), "E7": {"E2", "E3"}}
        for c in self.cases.to_dict("records"):
            cid = c["case_id"]
            now = datetime.strptime(c["snapshot_time"], "%Y-%m-%d %H:%M:%S")
            r = evaluate(c, self.events[cid], now)
            g = self.gt.loc[cid]
            exp = expected_hard.get(g.exception_type, {g.exception_type})
            if "chain_e6" in g.generator_tag.split(";"):
                exp = exp | {"E6"}
            self.assertEqual(r["detected_type"], g.exception_type, cid)
            self.assertEqual(set(r["hard_triggers"]), exp, cid)
            self.assertEqual(spec_oracle(c, self.events[cid], now), (exp, g.exception_type), cid)

    def test_committed_detections_are_current(self):
        fresh = detect_v2.run(DATA)
        old = pd.read_csv(ROOT / "out" / "v2" / "detections.csv", keep_default_na=False)
        self.assertEqual(list(fresh.detected_type), list(old.detected_type))
        self.assertEqual(list(fresh.hard_triggers.fillna("")), list(old.hard_triggers))

    def test_process_order_plausible(self):
        for cid, g in self.ev.groupby("case_id"):
            a = list(g.activity)
            pos = {x: i for i, x in reversed(list(enumerate(a)))}           # erstes Auftreten
            if "Auftrag stornieren" in a:
                self.assertLessEqual(set(a[a.index("Auftrag stornieren") + 1:]), {"Fall abschliessen"}, cid)
            for later, earlier in [("Zahlung zuordnen", "Zahlungseingang"), ("Mahnung Stufe 2", "Zahlungserinnerung"),
                                   ("Wareneingang Lager", "Ware nachbestellen"), ("Gutschrift erstellen", "Retoure erfassen"),
                                   ("Retoure erfassen", "Reklamation erfassen"), ("Reklamation erfassen", "Versenden"),
                                   ("Gutschrift erstellen", "Rechnung stellen"),
                                   ("Rechnung korrigieren", "Rechnung stellen"), ("Ware nachbestellen", "Verfuegbarkeitspruefung"),
                                   ("Teillieferung", "Kommissionieren")]:
                if later in pos:
                    self.assertIn(earlier, pos, f"{cid}: {later} ohne {earlier}")
                    self.assertLess(pos[earlier], pos[later], f"{cid}: {later} vor {earlier}")
            if "Teillieferung" in a and "Versenden" not in a:            # v2.2.0: Rest noch offen (E3, E8, E12)
                self.assertNotIn("Fall abschliessen", a, cid)

    def test_goods_receipt_on_restock_date_and_open_restock_in_future(self):
        cs = self.cases.set_index("case_id")
        we = self.ev[self.ev.activity == "Wareneingang Lager"].set_index("case_id").timestamp.str[:10]
        for cid, d in we.items():
            self.assertEqual(d, cs.loc[cid, "restock_date"], cid)
        acts = self.ev.groupby("case_id").activity.apply(set)
        for cid, r in cs[cs.restock_date != ""].iterrows():
            if "Wareneingang Lager" not in acts[cid]:
                self.assertGreater(r.restock_date, r.snapshot_time[:10], cid)

    def test_rules_from_v2_1_0_decide_cases(self):
        """R2, R5: Jede Praezisierung aus v2.1.0 und die Annahme zur Teillieferung entscheiden in den Daten
        ueber Faelle (Mutant weicht ab)."""
        base = {}
        for c in self.cases.to_dict("records"):
            now = datetime.strptime(c["snapshot_time"], "%Y-%m-%d %H:%M:%S")
            base[c["case_id"]] = (c, self.events[c["case_id"]], now, spec_oracle(c, self.events[c["case_id"]], now)[0])
        for mut in ("e8_no_partial", "e11_no_invoice", "e12_no_receipt", "e12_no_storno", "partial_is_ship"):
            n = sum(spec_oracle(c, e, now, (mut,))[0] != t for c, e, now, t in base.values())
            with self.subTest(mutant=mut):
                self.assertGreaterEqual(n, 5, f"{mut}: nur {n} Faelle")

    def test_new_variants_also_in_exception_cases(self):
        """R3, R4: Varianten nicht nur im Happy Path, E11 und E12 mit mehreren Spuren."""
        acts = self.ev.groupby("case_id").activity.apply(set)
        exc = set(self.gt.index[self.gt.exception_type != "none"])
        for a in SPEC["process"]["allowed_variants"]:
            with self.subTest(activity=a):
                self.assertTrue(any(a in acts[c] for c in exc), a)
        traces = self.ev.groupby("case_id").activity.apply(tuple)
        for t, g in self.gt.groupby("exception_type"):
            vc = traces[g.index].value_counts()
            with self.subTest(type=t):
                self.assertGreaterEqual(len(vc), 3)
                self.assertLessEqual(vc.iloc[0] / len(g), 0.7)

    def test_amounts_consistent(self):
        cs = self.cases
        inv, cn, paid = (cs[k].astype(int) for k in ("invoice_amount", "credit_note_amount", "paid_amount"))
        self.assertTrue((cn <= inv).all())
        self.assertTrue((paid <= inv - cn).all())          # keine Ueberzahlung im Log


class TestReproducibility(unittest.TestCase):
    def test_two_runs_identical_and_equal_committed_data(self):
        files = ["event_log.csv", "cases.csv", "ground_truth.csv"]
        with tempfile.TemporaryDirectory() as a, tempfile.TemporaryDirectory() as b:
            for out in (a, b):
                subprocess.run([sys.executable, str(ROOT / "src" / "generate_log_v2.py"), "--out", out],
                               check=True, capture_output=True)
            for f in files:
                self.assertEqual(sha(Path(a) / f), sha(Path(b) / f), f)
                self.assertEqual(sha(Path(a) / f), sha(DATA / f), f"{f} weicht von data/v2 ab")


if __name__ == "__main__":
    unittest.main()
