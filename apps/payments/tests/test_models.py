"""
Tests for PaymentService.
Run with: pytest apps/payments/tests/ -v
"""
import pytest
from decimal import Decimal
from unittest.mock import MagicMock, patch
from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()


class TestRentScheduleModel(TestCase):
    """Unit tests for RentSchedule domain logic."""

    def _make_schedule(self, amount_due=Decimal('1500.00'), amount_paid=Decimal('0')):
        from apps.payments.models import RentSchedule
        from unittest.mock import MagicMock
        import datetime

        schedule = RentSchedule()
        schedule.id = 'test-id'
        schedule.amount_due = amount_due
        schedule.amount_paid = amount_paid
        schedule.status = RentSchedule.Status.PENDING
        schedule.due_date = datetime.date(2026, 3, 1)
        schedule.period_month = 3
        schedule.period_year = 2026
        return schedule

    def test_outstanding_balance_unpaid(self):
        from apps.payments.models import RentSchedule
        schedule = self._make_schedule(
            amount_due=Decimal('1500.00'), amount_paid=Decimal('0')
        )
        self.assertEqual(schedule.outstanding_balance(), Decimal('1500.00'))

    def test_outstanding_balance_partially_paid(self):
        schedule = self._make_schedule(
            amount_due=Decimal('1500.00'), amount_paid=Decimal('500.00')
        )
        self.assertEqual(schedule.outstanding_balance(), Decimal('1000.00'))

    def test_outstanding_balance_fully_paid(self):
        schedule = self._make_schedule(
            amount_due=Decimal('1500.00'), amount_paid=Decimal('1500.00')
        )
        self.assertEqual(schedule.outstanding_balance(), Decimal('0'))

    def test_mark_paid_raises_on_zero_amount(self):
        from core.exceptions import InvalidPaymentAmountException
        schedule = self._make_schedule()
        with self.assertRaises(InvalidPaymentAmountException):
            schedule.mark_paid(Decimal('0'))

    def test_mark_paid_raises_on_negative_amount(self):
        from core.exceptions import InvalidPaymentAmountException
        schedule = self._make_schedule()
        with self.assertRaises(InvalidPaymentAmountException):
            schedule.mark_paid(Decimal('-100'))
