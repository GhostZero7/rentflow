import re


def normalize_phone_number(phone_number: str) -> str:
    digits = re.sub(r'\D', '', phone_number or '')
    if digits.startswith('260') and len(digits) == 12:
        return f'+{digits}'
    if digits.startswith('0') and len(digits) == 10:
        return f'+260{digits[1:]}'
    if len(digits) == 9:
        return f'+260{digits}'
    return (phone_number or '').strip()
