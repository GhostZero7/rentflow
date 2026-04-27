from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


class DomainException(Exception):
    """Base domain exception."""
    pass


class UnitAlreadyOccupiedException(DomainException):
    pass


class LeaseAlreadyActiveException(DomainException):
    pass


class InvalidPaymentAmountException(DomainException):
    pass


class RentScheduleAlreadyPaidException(DomainException):
    pass


class TenantNotActiveException(DomainException):
    pass


class UnauthorizedAccessException(DomainException):
    pass


class MobileMoneyParseException(DomainException):
    pass


class MobileMoneyMatchException(DomainException):
    pass


class DuplicateMobileMoneyTransactionException(DomainException):
    pass


class TenantPhoneConflictException(DomainException):
    pass


class TenantLoginException(DomainException):
    pass


class InvalidLeaseDateException(DomainException):
    pass


def custom_exception_handler(exc, context):
    """
    Maps domain exceptions to appropriate HTTP responses.
    Keeps views clean — they raise domain exceptions, this translates them.
    """
    response = exception_handler(exc, context)

    if response is not None:
        return response

    if isinstance(exc, (UnitAlreadyOccupiedException,
                        LeaseAlreadyActiveException,
                        InvalidPaymentAmountException,
                        RentScheduleAlreadyPaidException,
                        TenantNotActiveException,
                        MobileMoneyParseException,
                        MobileMoneyMatchException,
                        DuplicateMobileMoneyTransactionException,
                        TenantPhoneConflictException,
                        TenantLoginException,
                        InvalidLeaseDateException)):
        return Response({'error': str(exc)}, status=status.HTTP_400_BAD_REQUEST)

    if isinstance(exc, UnauthorizedAccessException):
        return Response({'error': str(exc)}, status=status.HTTP_404_NOT_FOUND)

    return None
