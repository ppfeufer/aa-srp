"""
Model fixtures for AA SRP tests.
"""

# AA SRP
from aasrp.models import Setting


def create_setting(**kwargs) -> Setting:
    """
    Create a new Setting object with the given keyword arguments.

    :param kwargs:
    :return:
    """

    return Setting.objects.create(**kwargs)
