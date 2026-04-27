import graphene
from graphql import GraphQLError
from rest_framework_simplejwt.serializers import (
    TokenObtainPairSerializer,
    TokenRefreshSerializer,
)

from apps.payments.models import RentSchedule
from apps.payments.mobile_money import MobileMoneyParser
from apps.payments.serializers import RecordPaymentSerializer
from apps.payments.services import PaymentService
from apps.properties.serializers import PropertyCreateSerializer, UnitCreateSerializer
from apps.properties.services import PropertyService
from apps.tenants.serializers import LeaseCreateSerializer, TenantCreateSerializer
from apps.tenants.services import LeaseService, TenantService
from apps.users.models import Landlord
from apps.users.serializers import LandlordUpdateSerializer, RegisterSerializer
from core.exceptions import DomainException, UnauthorizedAccessException

from .types import (
    LandlordType,
    LeaseType,
    MobileMoneyParseResultType,
    MobileMoneyRecordPayload,
    PaymentType,
    PropertyType,
    ReceiptType,
    RentScheduleType,
    TenantType,
    UnitType,
)


def raise_graphql_error(message):
    raise GraphQLError(message)


def format_serializer_errors(serializer):
    messages = []
    for field, errors in serializer.errors.items():
        if isinstance(errors, (list, tuple)):
            for error in errors:
                messages.append(f"{field}: {error}")
        else:
            messages.append(f"{field}: {errors}")
    return '; '.join(messages)


def get_landlord(info):
    user = getattr(info.context, 'user', None)
    if not user or not user.is_authenticated:
        raise_graphql_error('Authentication required.')
    try:
        return user.landlord_profile
    except Landlord.DoesNotExist:
        raise_graphql_error('Authenticated user does not have a landlord profile.')


def validate_input(serializer_class, data, *, instance=None, partial=False):
    serializer = serializer_class(
        instance=instance,
        data=data,
        partial=partial or instance is not None,
    )
    if not serializer.is_valid():
        raise_graphql_error(format_serializer_errors(serializer))
    return serializer


class AuthPayload(graphene.ObjectType):
    access = graphene.String(required=True)
    refresh = graphene.String(required=True)


class DeletePayload(graphene.ObjectType):
    success = graphene.Boolean(required=True)


class RecordPaymentPayload(graphene.ObjectType):
    message = graphene.String(required=True)
    payment = graphene.Field(PaymentType, required=True)
    receipt = graphene.Field(ReceiptType, required=True)


class RegisterLandlordInput(graphene.InputObjectType):
    username = graphene.String(required=True)
    email = graphene.String(required=True)
    password = graphene.String(required=True)
    first_name = graphene.String(required=True)
    last_name = graphene.String(required=True)
    phone_number = graphene.String(required=True)
    business_name = graphene.String()
    country = graphene.String()
    currency = graphene.String()


class UpdateLandlordInput(graphene.InputObjectType):
    business_name = graphene.String()
    phone_number = graphene.String()
    country = graphene.String()
    currency = graphene.String()
    first_name = graphene.String()
    last_name = graphene.String()


class PropertyInput(graphene.InputObjectType):
    name = graphene.String()
    address = graphene.String()
    city = graphene.String()
    country = graphene.String()


class UnitInput(graphene.InputObjectType):
    unit_number = graphene.String()
    unit_type = graphene.String()
    base_rent_amount = graphene.Decimal()


class TenantInput(graphene.InputObjectType):
    full_name = graphene.String()
    phone_number = graphene.String()
    national_id = graphene.String()
    email = graphene.String()
    emergency_contact_name = graphene.String()
    emergency_contact_phone = graphene.String()


class LeaseInput(graphene.InputObjectType):
    unit_id = graphene.UUID(required=True)
    tenant_id = graphene.UUID(required=True)
    rent_amount = graphene.Decimal(required=True)
    start_date = graphene.Date(required=True)
    end_date = graphene.Date()
    payment_day = graphene.Int()
    deposit_amount = graphene.Decimal()


class RecordPaymentInput(graphene.InputObjectType):
    rent_schedule_id = graphene.UUID(required=True)
    amount = graphene.Decimal(required=True)
    payment_date = graphene.Date(required=True)
    payment_method = graphene.String(required=True)
    transaction_reference = graphene.String()
    notes = graphene.String()


class RecordMobileMoneySMSInput(graphene.InputObjectType):
    sms_text = graphene.String(required=True)


class RegisterLandlord(graphene.Mutation):
    class Arguments:
        input = RegisterLandlordInput(required=True)

    landlord = graphene.Field(LandlordType, required=True)

    @classmethod
    def mutate(cls, root, info, input):
        serializer = validate_input(RegisterSerializer, dict(input))
        landlord = serializer.save()
        return cls(landlord=landlord)


class ObtainTokenPair(graphene.Mutation):
    class Arguments:
        username = graphene.String(required=True)
        password = graphene.String(required=True)

    auth = graphene.Field(AuthPayload, required=True)

    @classmethod
    def mutate(cls, root, info, username, password):
        serializer = TokenObtainPairSerializer(
            data={'username': username, 'password': password}
        )
        if not serializer.is_valid():
            raise_graphql_error(format_serializer_errors(serializer))
        return cls(auth=AuthPayload(**serializer.validated_data))


class RefreshToken(graphene.Mutation):
    class Arguments:
        refresh = graphene.String(required=True)

    auth = graphene.Field(AuthPayload, required=True)

    @classmethod
    def mutate(cls, root, info, refresh):
        serializer = TokenRefreshSerializer(data={'refresh': refresh})
        if not serializer.is_valid():
            raise_graphql_error(format_serializer_errors(serializer))
        data = serializer.validated_data
        return cls(
            auth=AuthPayload(
                access=data['access'],
                refresh=data.get('refresh', refresh),
            )
        )


class UpdateLandlordProfile(graphene.Mutation):
    class Arguments:
        input = UpdateLandlordInput(required=True)

    landlord = graphene.Field(LandlordType, required=True)

    @classmethod
    def mutate(cls, root, info, input):
        landlord = get_landlord(info)
        serializer = validate_input(
            LandlordUpdateSerializer,
            dict(input),
            instance=landlord,
        )
        serializer.save()
        return cls(landlord=landlord)


class CreateProperty(graphene.Mutation):
    class Arguments:
        input = PropertyInput(required=True)

    property = graphene.Field(PropertyType, required=True)

    @classmethod
    def mutate(cls, root, info, input):
        landlord = get_landlord(info)
        serializer = validate_input(PropertyCreateSerializer, dict(input))
        prop = PropertyService.create_property(landlord, serializer.validated_data)
        return cls(property=prop)


class UpdateProperty(graphene.Mutation):
    class Arguments:
        id = graphene.UUID(required=True)
        input = PropertyInput(required=True)

    property = graphene.Field(PropertyType, required=True)

    @classmethod
    def mutate(cls, root, info, id, input):
        landlord = get_landlord(info)
        serializer = validate_input(
            PropertyCreateSerializer,
            dict(input),
            partial=True,
        )
        try:
            prop = PropertyService.update_property(
                landlord,
                str(id),
                serializer.validated_data,
            )
        except UnauthorizedAccessException as exc:
            raise_graphql_error(str(exc))
        return cls(property=prop)


class DeleteProperty(graphene.Mutation):
    class Arguments:
        id = graphene.UUID(required=True)

    result = graphene.Field(DeletePayload, required=True)

    @classmethod
    def mutate(cls, root, info, id):
        landlord = get_landlord(info)
        try:
            PropertyService.delete_property(landlord, str(id))
        except UnauthorizedAccessException as exc:
            raise_graphql_error(str(exc))
        return cls(result=DeletePayload(success=True))


class CreateUnit(graphene.Mutation):
    class Arguments:
        property_id = graphene.UUID(required=True)
        input = UnitInput(required=True)

    unit = graphene.Field(UnitType, required=True)

    @classmethod
    def mutate(cls, root, info, property_id, input):
        landlord = get_landlord(info)
        serializer = validate_input(UnitCreateSerializer, dict(input))
        try:
            unit = PropertyService.create_unit(
                landlord,
                str(property_id),
                serializer.validated_data,
            )
        except UnauthorizedAccessException as exc:
            raise_graphql_error(str(exc))
        return cls(unit=unit)


class UpdateUnit(graphene.Mutation):
    class Arguments:
        id = graphene.UUID(required=True)
        input = UnitInput(required=True)

    unit = graphene.Field(UnitType, required=True)

    @classmethod
    def mutate(cls, root, info, id, input):
        landlord = get_landlord(info)
        serializer = validate_input(
            UnitCreateSerializer,
            dict(input),
            partial=True,
        )
        try:
            unit = PropertyService.update_unit(
                landlord,
                str(id),
                serializer.validated_data,
            )
        except UnauthorizedAccessException as exc:
            raise_graphql_error(str(exc))
        return cls(unit=unit)


class DeleteUnit(graphene.Mutation):
    class Arguments:
        id = graphene.UUID(required=True)

    result = graphene.Field(DeletePayload, required=True)

    @classmethod
    def mutate(cls, root, info, id):
        landlord = get_landlord(info)
        try:
            PropertyService.delete_unit(landlord, str(id))
        except UnauthorizedAccessException as exc:
            raise_graphql_error(str(exc))
        return cls(result=DeletePayload(success=True))


class CreateTenant(graphene.Mutation):
    class Arguments:
        input = TenantInput(required=True)

    tenant = graphene.Field(TenantType, required=True)

    @classmethod
    def mutate(cls, root, info, input):
        landlord = get_landlord(info)
        serializer = validate_input(TenantCreateSerializer, dict(input))
        tenant = TenantService.create_tenant(landlord, serializer.validated_data)
        return cls(tenant=tenant)


class UpdateTenant(graphene.Mutation):
    class Arguments:
        id = graphene.UUID(required=True)
        input = TenantInput(required=True)

    tenant = graphene.Field(TenantType, required=True)

    @classmethod
    def mutate(cls, root, info, id, input):
        landlord = get_landlord(info)
        serializer = validate_input(
            TenantCreateSerializer,
            dict(input),
            partial=True,
        )
        try:
            tenant = TenantService.update_tenant(
                landlord,
                str(id),
                serializer.validated_data,
            )
        except UnauthorizedAccessException as exc:
            raise_graphql_error(str(exc))
        return cls(tenant=tenant)


class DeactivateTenant(graphene.Mutation):
    class Arguments:
        id = graphene.UUID(required=True)

    tenant = graphene.Field(TenantType, required=True)

    @classmethod
    def mutate(cls, root, info, id):
        landlord = get_landlord(info)
        try:
            tenant = TenantService.deactivate_tenant(landlord, str(id))
        except UnauthorizedAccessException as exc:
            raise_graphql_error(str(exc))
        return cls(tenant=tenant)


class CreateLease(graphene.Mutation):
    class Arguments:
        input = LeaseInput(required=True)

    lease = graphene.Field(LeaseType, required=True)

    @classmethod
    def mutate(cls, root, info, input):
        landlord = get_landlord(info)
        serializer = validate_input(LeaseCreateSerializer, dict(input))
        try:
            lease = LeaseService.create_lease(landlord, serializer.validated_data)
        except DomainException as exc:
            raise_graphql_error(str(exc))
        return cls(lease=lease)


class TerminateLease(graphene.Mutation):
    class Arguments:
        id = graphene.UUID(required=True)

    lease = graphene.Field(LeaseType, required=True)

    @classmethod
    def mutate(cls, root, info, id):
        landlord = get_landlord(info)
        try:
            lease = LeaseService.terminate_lease(landlord, str(id))
        except UnauthorizedAccessException as exc:
            raise_graphql_error(str(exc))
        return cls(lease=lease)


class RecordPayment(graphene.Mutation):
    class Arguments:
        input = RecordPaymentInput(required=True)

    result = graphene.Field(RecordPaymentPayload, required=True)

    @classmethod
    def mutate(cls, root, info, input):
        landlord = get_landlord(info)
        serializer = validate_input(RecordPaymentSerializer, dict(input))
        payment_service = PaymentService()
        try:
            payment = payment_service.record_payment(
                landlord,
                serializer.validated_data,
            )
        except DomainException as exc:
            raise_graphql_error(str(exc))
        return cls(
            result=RecordPaymentPayload(
                message='Payment recorded successfully.',
                payment=payment,
                receipt=ReceiptType(**payment.get_receipt_data()),
            )
        )


class RecordMobileMoneySMS(graphene.Mutation):
    class Arguments:
        input = RecordMobileMoneySMSInput(required=True)

    result = graphene.Field(MobileMoneyRecordPayload, required=True)

    @classmethod
    def mutate(cls, root, info, input):
        landlord = get_landlord(info)
        parser = MobileMoneyParser()
        try:
            outcome = parser.record_sms_payment(landlord, input.sms_text)
        except DomainException as exc:
            raise_graphql_error(str(exc))

        parsed = outcome['parsed']
        payment = outcome['payment']
        schedule = outcome['schedule']
        tenant = outcome['tenant']

        return cls(
            result=MobileMoneyRecordPayload(
                message='Mobile money SMS parsed and payment recorded successfully.',
                parsed=MobileMoneyParseResultType(
                    provider=parsed.provider,
                    amount=parsed.amount,
                    sender_phone=parsed.sender_phone,
                    transaction_reference=parsed.transaction_reference,
                    payment_method=parsed.payment_method,
                ),
                tenant=tenant,
                rent_schedule=schedule,
                payment=payment,
                receipt=ReceiptType(**payment.get_receipt_data()),
            )
        )


class WaiveRentSchedule(graphene.Mutation):
    class Arguments:
        id = graphene.UUID(required=True)

    rent_schedule = graphene.Field(RentScheduleType, required=True)

    @classmethod
    def mutate(cls, root, info, id):
        landlord = get_landlord(info)
        try:
            schedule = RentSchedule.objects.get(
                id=id,
                lease__unit__property__landlord=landlord,
            )
        except RentSchedule.DoesNotExist:
            raise_graphql_error('Rent schedule not found.')
        schedule.waive()
        return cls(rent_schedule=schedule)


class Mutation(graphene.ObjectType):
    register_landlord = RegisterLandlord.Field()
    obtain_token_pair = ObtainTokenPair.Field()
    refresh_token = RefreshToken.Field()
    update_landlord_profile = UpdateLandlordProfile.Field()
    create_property = CreateProperty.Field()
    update_property = UpdateProperty.Field()
    delete_property = DeleteProperty.Field()
    create_unit = CreateUnit.Field()
    update_unit = UpdateUnit.Field()
    delete_unit = DeleteUnit.Field()
    create_tenant = CreateTenant.Field()
    update_tenant = UpdateTenant.Field()
    deactivate_tenant = DeactivateTenant.Field()
    create_lease = CreateLease.Field()
    terminate_lease = TerminateLease.Field()
    record_payment = RecordPayment.Field()
    record_mobile_money_sms = RecordMobileMoneySMS.Field()
    waive_rent_schedule = WaiveRentSchedule.Field()
