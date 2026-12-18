from django.core.validators import RegexValidator

phone_validator = RegexValidator(
    regex=r"^\+?\d{10,14}$",
    message="Enter a valid phone number (10-14 digits, optional leading +).",
)
