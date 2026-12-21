"""领域策略单元测试。作者：王家浩　学号：2024214372。"""
from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone

from app.domain import (
    LOAN_PERIOD_DAYS,
    MAX_RENEWALS,
    PolicyError,
    RENEW_PERIOD_DAYS,
    STATE_LABELS,
    compute_due_date,
    from_iso,
    loan_state,
    renew_due_date,
    renewal_decision,
    to_iso,
)


def loan(**overrides):
    base = {
        "borrowed_at": "2026-12-01T08:00:00+00:00",
        "due_at": "2026-12-31T08:00:00+00:00",
        "returned_at": None,
        "renewed_count": 0,
    }
    base.update(overrides)
    return base


class DomainPolicyTests(unittest.TestCase):
    def test_due_date_is_thirty_days_after_borrow_instant(self):
        borrowed = datetime(2026, 12, 21, 8, 30, 15, tzinfo=timezone.utc)
        due = compute_due_date(borrowed)
        self.assertEqual(due, borrowed + timedelta(days=30))
        self.assertEqual(LOAN_PERIOD_DAYS, 30)
        self.assertEqual(to_iso(due), "2027-01-20T08:30:15+00:00")

    def test_due_date_handles_leap_year_and_daylight_free_utc(self):
        self.assertEqual(
            compute_due_date(datetime(2028, 2, 1, tzinfo=timezone.utc), 29),
            datetime(2028, 3, 1, tzinfo=timezone.utc),
        )
        self.assertTrue(
            to_iso(datetime(2026, 12, 21, tzinfo=timezone.utc)).endswith("+00:00")
        )

    def test_naive_datetime_and_nonpositive_days_are_rejected(self):
        with self.assertRaises(PolicyError):
            compute_due_date(datetime(2026, 12, 21))
        with self.assertRaises(PolicyError):
            compute_due_date(datetime(2026, 12, 21, tzinfo=timezone.utc), 0)

    def test_state_machine_boundaries(self):
        due = from_iso("2026-12-31T08:00:00+00:00")
        self.assertEqual(loan_state(loan(), due), "borrowed")
        self.assertEqual(loan_state(loan(), due + timedelta(seconds=1)), "overdue")
        self.assertEqual(
            loan_state(loan(renewed_count=1), due - timedelta(days=1)), "renewed"
        )
        self.assertEqual(
            loan_state(
                loan(returned_at="2026-12-10T00:00:00+00:00"), due + timedelta(days=99)
            ),
            "returned",
        )

    def test_all_states_have_chinese_labels(self):
        self.assertEqual(set(STATE_LABELS), {"borrowed", "renewed", "overdue", "returned"})
        self.assertEqual(STATE_LABELS["overdue"], "已逾期")

    def test_renewal_allowed_once_before_due(self):
        now = from_iso("2026-12-20T00:00:00+00:00")
        allowed, message = renewal_decision(loan(), now)
        self.assertTrue(allowed)
        self.assertIn("可续借", message)
        self.assertEqual(MAX_RENEWALS, 1)
        self.assertEqual(RENEW_PERIOD_DAYS, 15)

    def test_renewal_rejected_after_one_renewal(self):
        now = from_iso("2026-12-20T00:00:00+00:00")
        allowed, message = renewal_decision(loan(renewed_count=1), now)
        self.assertFalse(allowed)
        self.assertIn("1 次", message)

    def test_renewal_rejected_when_overdue_or_returned(self):
        now = from_iso("2027-01-02T00:00:00+00:00")
        self.assertFalse(renewal_decision(loan(), now)[0])
        self.assertIn("逾期", renewal_decision(loan(), now)[1])
        returned = loan(returned_at="2026-12-25T00:00:00+00:00")
        self.assertFalse(renewal_decision(returned, now)[0])

    def test_renew_extends_from_existing_due_date(self):
        current_due = datetime(2026, 12, 31, 8, tzinfo=timezone.utc)
        self.assertEqual(renew_due_date(current_due), current_due + timedelta(days=15))


if __name__ == "__main__":
    unittest.main()
