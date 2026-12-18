from django.db.models import ProtectedError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Turn a blocked delete into a readable 409 instead of a server error."""
    if isinstance(exc, ProtectedError):
        return Response(
            {
                "detail": "This record is still in use (for example by a patient-doctor "
                "assignment). Remove those first, then try again."
            },
            status=status.HTTP_409_CONFLICT,
        )
    return exception_handler(exc, context)
