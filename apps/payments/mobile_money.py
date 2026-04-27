import re
from dataclasses import dataclass
from decimal import Decimal

from django.utils import timezone

from core.exceptions import (
    DuplicateMobileMoneyTransactionException,
    MobileMoneyMatchException,
    MobileMoneyParseException,
)

from .models import Payment, PaymentSubmission, RentSchedule
from .services import PaymentService


@dataclass
class ParsedMobileMoneyMessage:
    provider: str
    amount: Decimal
    sender_phone: str
    transaction_reference: str
    raw_text: str
    payment_method: str


class MobileMoneyParser:
    """
    Parses forwarded mobile money SMS messages and records matching rent payments.

    Money never flows through RentFlow. The landlord receives the money directly,
    then forwards the provider SMS for automatic bookkeeping.
    """

    PROVIDER_PATTERNS = (
        {
            'provider': 'MTN MoMo',
            'payment_method': Payment.Method.MTN_MOMO,
            'patterns': (
                re.compile(
                    r'you have received\s*k(?P<amount>[\d,]+(?:\.\d{1,2})?)\s+from\s+'
                    r'(?P<phone>(?:\+?260|0)\d{9}).*?(?:transaction\s*(?:id|reference)[:\s]*'
                    r'(?P<reference>[A-Z0-9-]+))',
                    re.IGNORECASE | re.DOTALL,
                ),
                re.compile(
                    r'you have transferred\s+(?P<amount>[\d,]+(?:\.\d{1,2})?)\s*zmw\s+to\s+'
                    r'.*?\(\d+\).*?financial transaction id[:\s]*(?P<reference>\d+)',
                    re.IGNORECASE | re.DOTALL,
                ),
            ),
        },
        {
            'provider': 'Airtel Money',
            'payment_method': Payment.Method.AIRTEL_MONEY,
            'patterns': (
                re.compile(
                    r'you received\s*k(?P<amount>[\d,]+(?:\.\d{1,2})?)\s+from\s+'
                    r'(?P<phone>(?:\+?260|0)\d{9}).*?(?:transaction\s*(?:id|reference)[:\s]*'
                    r'(?P<reference>[A-Z0-9-]+))',
                    re.IGNORECASE | re.DOTALL,
                ),
                re.compile(
                    r'money sent to\s+.*?\son\s+\d+\.\s*amount\s+zmw\s+'
                    r'(?P<amount>[\d,]+(?:\.\d{1,2})?).*?tid[:\s]*(?P<reference>[A-Z0-9.\-]+)',
                    re.IGNORECASE | re.DOTALL,
                ),
            ),
        },
        {
            'provider': 'Zamtel Kwacha',
            'payment_method': Payment.Method.ZAMTEL,
            'patterns': (
                re.compile(
                    r'(?:you have received|received)\s*k(?P<amount>[\d,]+(?:\.\d{1,2})?)\s+from\s+'
                    r'(?P<phone>(?:\+?260|0)\d{9}).*?(?:transaction\s*(?:id|reference)[:\s]*'
                    r'(?P<reference>[A-Z0-9-]+))',
                    re.IGNORECASE | re.DOTALL,
                ),
            ),
        },
    )

    def __init__(self, payment_service=None):
        self.payment_service = payment_service or PaymentService()

    @staticmethod
    def normalize_phone(phone: str) -> str:
        digits = re.sub(r'\D', '', phone or '')
        if digits.startswith('260') and len(digits) == 12:
            return f'+{digits}'
        if digits.startswith('0') and len(digits) == 10:
            return f'+260{digits[1:]}'
        if len(digits) == 9:
            return f'+260{digits}'
        return phone.strip()

    def parse(self, sms_text: str) -> ParsedMobileMoneyMessage:
        sms_text = (sms_text or '').strip()
        if not sms_text:
            raise MobileMoneyParseException('SMS text is required.')

        for provider in self.PROVIDER_PATTERNS:
            for pattern in provider['patterns']:
                match = pattern.search(sms_text)
                if not match:
                    continue

                amount = Decimal(match.group('amount').replace(',', ''))
                phone = match.groupdict().get('phone', '')
                reference = match.group('reference').rstrip('.,;: ')
                return ParsedMobileMoneyMessage(
                    provider=provider['provider'],
                    amount=amount,
                    sender_phone=self.normalize_phone(phone) if phone else '',
                    transaction_reference=reference,
                    raw_text=sms_text,
                    payment_method=provider['payment_method'],
                )

        raise MobileMoneyParseException(
            'Could not parse this mobile money SMS. Check that it includes amount, sender phone, and transaction reference.'
        )

    def record_sms_payment(self, landlord, sms_text: str):
        parsed = self.parse(sms_text)

        if Payment.objects.filter(
            transaction_reference=parsed.transaction_reference
        ).exists():
            raise DuplicateMobileMoneyTransactionException(
                f'Transaction {parsed.transaction_reference} has already been recorded.'
            )

        tenant = self._match_tenant(landlord, parsed.sender_phone)
        schedule = self._match_schedule(tenant)

        payment = self.payment_service.record_payment(
            landlord,
            {
                'rent_schedule_id': schedule.id,
                'amount': parsed.amount,
                'payment_date': timezone.now().date(),
                'payment_method': parsed.payment_method,
                'transaction_reference': parsed.transaction_reference,
                'notes': f'Auto-recorded from {parsed.provider} SMS: {parsed.raw_text[:120]}',
            },
        )

        refreshed_schedule = RentSchedule.objects.get(id=schedule.id)
        return {
            'parsed': parsed,
            'tenant': tenant,
            'schedule': refreshed_schedule,
            'payment': payment,
        }

    def create_payment_submission(self, tenant, sms_text: str, screenshot=None):
        parsed = self.parse(sms_text)

        if parsed.sender_phone and self.normalize_phone(tenant.phone_number) != parsed.sender_phone:
            raise MobileMoneyMatchException(
                'The sender phone in the payment message does not match your tenant profile.'
            )

        if Payment.objects.filter(
            transaction_reference=parsed.transaction_reference
        ).exists():
            raise DuplicateMobileMoneyTransactionException(
                f'Transaction {parsed.transaction_reference} has already been recorded.'
            )

        if PaymentSubmission.objects.filter(
            transaction_reference=parsed.transaction_reference,
            status=PaymentSubmission.Status.PENDING,
        ).exists():
            raise DuplicateMobileMoneyTransactionException(
                f'Transaction {parsed.transaction_reference} is already waiting for landlord review.'
            )

        suggested_schedule = self._match_schedule(tenant)
        submission = PaymentSubmission.objects.create(
            tenant=tenant,
            lease=tenant.get_active_lease(),
            suggested_rent_schedule=suggested_schedule,
            raw_message=parsed.raw_text,
            parsed_provider=parsed.provider,
            parsed_amount=parsed.amount,
            parsed_sender_phone=parsed.sender_phone,
            transaction_reference=parsed.transaction_reference,
            payment_method=parsed.payment_method,
            screenshot=screenshot,
        )
        return {
            'parsed': parsed,
            'tenant': tenant,
            'schedule': suggested_schedule,
            'submission': submission,
        }

    def _match_tenant(self, landlord, sender_phone: str):
        normalized_sender = self.normalize_phone(sender_phone)
        for tenant in landlord.tenants.all():
            if self.normalize_phone(tenant.phone_number) == normalized_sender:
                return tenant
        raise MobileMoneyMatchException(
            f'No tenant matched sender phone number {normalized_sender}.'
        )

    @staticmethod
    def _match_schedule(tenant):
        schedule = RentSchedule.objects.filter(
            lease__tenant=tenant,
            status__in=[
                RentSchedule.Status.PENDING,
                RentSchedule.Status.LATE,
                RentSchedule.Status.PARTIALLY_PAID,
            ],
        ).select_related(
            'lease__tenant',
            'lease__unit__property',
        ).order_by('due_date', 'created_at').first()

        if schedule is None:
            raise MobileMoneyMatchException(
                f'No open rent schedule was found for tenant {tenant.full_name}.'
            )
        return schedule
