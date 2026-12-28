"""
Permission fixtures for AA SRP tests.
"""

# Django
from django.contrib.contenttypes.models import ContentType


def get_permission_content_type() -> ContentType:
    """
    Get the ContentType object for the AA SRP app and model.

    :return:
    """

    return ContentType.objects.filter(app_label="aasrp", model="aasrp").get()
