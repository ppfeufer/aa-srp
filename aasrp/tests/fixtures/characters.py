"""
Character and token fixtures for AA SRP tests.
"""

# Standard Library
import datetime as dt
import random
import string

# Django
from django.utils import timezone

# Django ESI
from esi.models import Scope, Token

# Alliance Auth
from allianceauth.authentication.models import CharacterOwnership, User
from allianceauth.eveonline.models import EveCharacter
from allianceauth.tests.auth_utils import AuthUtils


def random_string(char_count: int) -> str:
    """
    Generate a random string of uppercase letters and digits with the specified length.

    :param char_count:
    :return:
    """

    return "".join(
        random.choice(string.ascii_uppercase + string.digits) for _ in range(char_count)
    )


def dt_eveformat(my_dt: dt.datetime) -> str:
    """
    Format a datetime object into the EVE Online API datetime string format.

    :param my_dt:
    :return:
    """

    my_dt_2 = dt.datetime(
        my_dt.year,
        my_dt.month,
        my_dt.day,
        my_dt.hour,
        my_dt.minute,
        my_dt.second,
    )

    return my_dt_2.isoformat()


def _generate_token(
    character_id: int,
    character_name: str,
    owner_hash: str | None = None,
    access_token: str = "access_token",
    refresh_token: str = "refresh_token",
    scopes: list | None = None,
    timestamp_dt: dt.datetime | None = None,
    expires_in: int = 1200,
) -> dict:
    """
    Generate a dictionary representing an EVE Online API token for the specified character and user.

    :param character_id:
    :param character_name:
    :param owner_hash:
    :param access_token:
    :param refresh_token:
    :param scopes:
    :param timestamp_dt:
    :param expires_in:
    :return:
    """

    if timestamp_dt is None:
        timestamp_dt = timezone.now()

    if scopes is None:
        scopes = [
            "esi-mail.read_mail.v1",
            "esi-wallet.read_character_wallet.v1",
            "esi-universe.read_structures.v1",
        ]

    if owner_hash is None:
        owner_hash = random_string(28)

    return {
        "access_token": access_token,
        "token_type": "Bearer",
        "expires_in": expires_in,
        "refresh_token": refresh_token,
        "timestamp": int(timestamp_dt.timestamp()),
        "CharacterID": character_id,
        "CharacterName": character_name,
        "ExpiresOn": dt_eveformat(timestamp_dt + dt.timedelta(seconds=expires_in)),
        "Scopes": " ".join(list(scopes)),
        "TokenType": "Character",
        "CharacterOwnerHash": owner_hash,
        "IntellectualProperty": "EVE",
    }


def _store_as_token(token: dict, user: object) -> Token:
    """
    Store the given token dictionary as a Token object associated with the specified user.

    :param token:
    :param user:
    :return:
    """

    character_tokens = user.token_set.filter(character_id=token["CharacterID"])

    if character_tokens.exists():
        token["CharacterOwnerHash"] = character_tokens.first().character_owner_hash

    obj = Token.objects.create(
        access_token=token["access_token"],
        refresh_token=token["refresh_token"],
        user=user,
        character_id=token["CharacterID"],
        character_name=token["CharacterName"],
        token_type=token["TokenType"],
        character_owner_hash=token["CharacterOwnerHash"],
    )

    for scope_name in token["Scopes"].split(" "):
        scope, _ = Scope.objects.get_or_create(name=scope_name)
        obj.scopes.add(scope)

    return obj


def add_new_token(
    user: User,
    character: EveCharacter,
    scopes: list[str] | None = None,
    owner_hash: str | None = None,
) -> Token:
    """
    Add a new token for the specified user and character with the given scopes and owner hash.

    :param user:
    :param character:
    :param scopes:
    :param owner_hash:
    :return:
    """

    return _store_as_token(
        token=_generate_token(
            character_id=character.character_id,
            character_name=character.character_name,
            owner_hash=owner_hash,
            scopes=scopes,
        ),
        user=user,
    )


def add_character_to_user(
    user: User,
    character: EveCharacter,
    is_main: bool = False,
    scopes: list[str] | None = None,
    disconnect_signals: bool = False,
) -> CharacterOwnership:
    """
    Add the specified character to the user's account, optionally marking it as the main character and assigning scopes.

    :param user:
    :param character:
    :param is_main:
    :param scopes:
    :param disconnect_signals:
    :return:
    """

    if not scopes:
        scopes = ["publicData"]

    if disconnect_signals:
        AuthUtils.disconnect_signals()

    add_new_token(user=user, character=character, scopes=scopes)

    if is_main:
        user.profile.main_character = character
        user.profile.save()
        user.save()

    if disconnect_signals:
        AuthUtils.connect_signals()

    return CharacterOwnership.objects.get(user=user, character=character)


def create_eve_character(
    character_id: int,
    character_name: str,
    **kwargs,
) -> EveCharacter:
    """
    Create and return a new EveCharacter object with the specified character ID, name, and additional attributes.

    :param character_id:
    :param character_name:
    :param kwargs:
    :return:
    """

    params = {
        "character_id": character_id,
        "character_name": character_name,
        "corporation_id": 2001,
        "corporation_name": "Starfleet Command",
        "corporation_ticker": "WYT",
        "alliance_id": 3001,
        "alliance_name": "United Federation of Planets",
        "alliance_ticker": "WYE",
    }
    params.update(kwargs)

    return EveCharacter.objects.create(**params)
