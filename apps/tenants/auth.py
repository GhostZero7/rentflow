import random
from datetime import timedelta

from django.contrib.auth.hashers import check_password, make_password
from django.core import signing
from django.utils import timezone

from apps.notifications.providers.base import NotificationMessage
from apps.notifications.services import get_default_provider
from core.exceptions import TenantLoginException

from .models import Tenant, TenantLoginCode
from .utils import normalize_phone_number


class TenantAuthService:
    CODE_TTL_MINUTES = 10
    MAGIC_LINK_TTL_SECONDS = 60 * 60 * 24 * 7
    MAGIC_LINK_SALT = 'tenant-portal-magic-link'
    SESSION_KEY = 'tenant_portal_tenant_id'
    PENDING_PHONE_KEY = 'tenant_portal_pending_phone'

    def __init__(self, provider=None):
        self.provider = provider or get_default_provider()

    @staticmethod
    def _generate_code():
        return f"{random.randint(0, 999999):06d}"

    def request_login_code(self, phone_number: str):
        normalized_phone = normalize_phone_number(phone_number)
        tenant = self._get_tenant_by_phone(normalized_phone)

        code = self._generate_code()
        TenantLoginCode.objects.create(
            tenant=tenant,
            code_hash=make_password(code),
            expires_at=timezone.now() + timedelta(minutes=self.CODE_TTL_MINUTES),
            delivery_channel=TenantLoginCode.Channel.WHATSAPP,
        )

        result = self.provider.send(
            NotificationMessage(
                recipient_phone=tenant.phone_number,
                message_body=(
                    f"Your RentFlow tenant login code is {code}. "
                    f"It expires in {self.CODE_TTL_MINUTES} minutes."
                ),
                notification_type='TENANT_LOGIN_CODE',
            )
        )

        if not result.success:
            raise TenantLoginException(result.error_message or 'Failed to send login code.')

        return tenant

    def verify_login_code(self, phone_number: str, code: str):
        normalized_phone = normalize_phone_number(phone_number)
        tenant = self._get_tenant_by_phone(normalized_phone)
        login_code = tenant.login_codes.filter(
            used_at__isnull=True,
            expires_at__gte=timezone.now(),
        ).order_by('-created_at').first()

        if login_code is None:
            raise TenantLoginException('No active login code found. Request a new code.')
        if not check_password(code, login_code.code_hash):
            raise TenantLoginException('Invalid verification code.')

        login_code.used_at = timezone.now()
        login_code.save(update_fields=['used_at', 'updated_at'])

        if tenant.phone_verified_at is None:
            tenant.phone_verified_at = timezone.now()
            tenant.save(update_fields=['phone_verified_at', 'updated_at'])

        return tenant

    def generate_magic_link_token(self, tenant: Tenant) -> str:
        return signing.dumps(
            {'tenant_id': str(tenant.id)},
            salt=self.MAGIC_LINK_SALT,
        )

    def authenticate_magic_link(self, token: str) -> Tenant:
        try:
            payload = signing.loads(
                token,
                salt=self.MAGIC_LINK_SALT,
                max_age=self.MAGIC_LINK_TTL_SECONDS,
            )
        except signing.BadSignature:
            raise TenantLoginException('That tenant access link is invalid or has expired.')

        tenant = Tenant.objects.filter(
            id=payload.get('tenant_id'),
            is_active=True,
        ).first()
        if tenant is None:
            raise TenantLoginException('That tenant access link is no longer valid.')
        return tenant

    @staticmethod
    def _get_tenant_by_phone(normalized_phone: str) -> Tenant:
        tenant = Tenant.objects.filter(
            normalized_phone_number=normalized_phone,
            is_active=True,
        ).first()
        if tenant is None:
            raise TenantLoginException(
                'No active tenant account was found for that WhatsApp number.'
            )
        return tenant
