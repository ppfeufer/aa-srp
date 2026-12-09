"""
Models for AA-SRP
"""

# Standard Library
from typing import ClassVar

# Third Party
from eve_sde.models import ItemType
from solo.models import SingletonModel

# Django
from django.db import models
from django.utils import timezone
from django.utils.crypto import get_random_string
from django.utils.translation import gettext_lazy as _

# Alliance Auth
from allianceauth.authentication.models import User
from allianceauth.eveonline.models import EveCharacter
from allianceauth.framework.api.user import (
    get_main_character_name_from_user,
    get_sentinel_user,
)
from allianceauth.groupmanagement.models import Group

# AA SRP
from aasrp.managers import SettingManager, SrpRequestManager


class AaSrp(models.Model):
    """
    Meta model for defining application-level permissions for the AA-SRP module.
    """

    class Meta:  # pylint: disable=too-few-public-methods
        """
        Meta options for the AaSrp model.
        """

        verbose_name = "AA-SRP"
        managed = False
        default_permissions = ()
        permissions = (
            # Can open the SRP app and submit SRP requests
            ("basic_access", "Can access the AA-SRP module"),
            # Can create SRP links
            ("create_srp", "Can create new SRP links"),
            # Can manage the complete SRP module
            ("manage_srp", "Can manage SRP"),
            # Can manage SRP requests only
            ("manage_srp_requests", "Can manage SRP requests"),
        )


class FleetType(models.Model):
    """
    FleetType
    """

    id = models.AutoField(primary_key=True)

    name = models.CharField(
        max_length=254,
        help_text=_("Descriptive name of your fleet type"),
        verbose_name=_("Name"),
    )

    is_enabled = models.BooleanField(
        default=True,
        db_index=True,
        help_text=_("Whether this fleet type is active or not"),
        verbose_name=_("Is enabled"),
    )

    class Meta:  # pylint: disable=too-few-public-methods
        """
        Meta options for the FleetType model.
        """

        default_permissions = ()
        verbose_name = _("Fleet type")
        verbose_name_plural = _("Fleet types")

    def __str__(self) -> str:
        """
        Return the string representation of the FleetType instance.

        :return: The name of the fleet type.
        :rtype: str
        """

        return str(self.name)


class SrpLink(models.Model):
    """
    SRP link model
    """

    class Status(models.TextChoices):
        """
        Choices for SRP status
        """

        ACTIVE = "Active", _("Active")
        CLOSED = "Closed", _("Closed")
        COMPLETED = "Completed", _("Completed")

    srp_name = models.CharField(max_length=254, default="", verbose_name=_("SRP name"))
    srp_status = models.CharField(
        max_length=9,
        choices=Status.choices,
        default=Status.ACTIVE,
        verbose_name=_("SRP status"),
    )
    srp_code = models.CharField(max_length=16, default="", verbose_name=_("SRP code"))
    fleet_doctrine = models.CharField(
        max_length=254, default="", verbose_name=_("Doctrine")
    )
    fleet_type = models.ForeignKey(
        to=FleetType,
        related_name="+",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        default=None,
        help_text=_("The SRP link fleet type, if it's set"),
        verbose_name=_("Fleet type"),
    )
    fleet_time = models.DateTimeField(verbose_name=_("Fleet time"))
    aar_link = models.URLField(
        max_length=254,
        blank=True,
        default="",
        verbose_name=_("AAR/BR link"),
        help_text=_(
            "Link to the public After Action Report or Battle Report. (Anyone with access to the app can see this link)"
        ),
    )
    debrief_link = models.URLField(
        max_length=254,
        blank=True,
        default="",
        verbose_name=_("Fleet debrief link"),
        help_text=_(
            "Link to the internal fleet debrief, if applicable. (Only the SRP team can see this link)"
        ),
    )
    creator = models.ForeignKey(
        to=User,
        related_name="+",
        null=True,
        blank=True,
        default=None,
        on_delete=models.SET(value=get_sentinel_user),
        help_text=_("Who created the SRP link?"),
        verbose_name=_("Creator"),
    )
    total_cost = models.PositiveBigIntegerField(
        default=0,
        help_text=_(
            "The total payout amount for approved SRP requests linked to this SRP link"
        ),
        verbose_name=_("Total cost"),
    )

    class Meta:  # pylint: disable=too-few-public-methods
        """
        Meta options for the SrpLink model.
        """

        default_permissions = ()
        verbose_name = _("SRP link")
        verbose_name_plural = _("SRP links")

    def __str__(self) -> str:
        """
        Return the string representation of the SRP link.

        :return: The name of the SRP link.
        :rtype: str
        """

        return str(self.srp_name)

    def save(self, *args, **kwargs) -> None:
        """
        Override the save method to add custom behavior when saving an SRP link.

        :param args: Positional arguments for the save method.
        :type args: tuple
        :param kwargs: Keyword arguments for the save method.
        :type kwargs: dict
        """

        if self.srp_code == "":
            # Generate a unique SRP code if it is not already set
            self.srp_code = get_random_string(length=16)

        # Call the original save method to ensure the SRP link is saved to the database
        super().save(*args, **kwargs)

    def _count_requests_by_status(self, status: str) -> int:
        """
        Count SRP requests by their status.

        :param status: The status to filter requests by.
        :type status: str
        :return: The count of requests with the specified status.
        :rtype: int
        """

        return self.srp_requests.filter(request_status=status).count()

    @property
    def total_requests_count(self) -> int:
        """
        Get the total number of SRP requests linked to this SRP link.

        :return: The total number of SRP requests.
        :rtype: int
        """

        return self.srp_requests.count()

    @property
    def pending_requests_count(self) -> int:
        """
        Get the number of pending SRP requests linked to this SRP link.

        :return: The number of pending SRP requests.
        :rtype: int
        """

        return self._count_requests_by_status(SrpRequest.Status.PENDING)

    @property
    def approved_requests_count(self) -> int:
        """
        Get the number of approved SRP requests linked to this SRP link.

        :return: The number of approved SRP requests.
        :rtype: int
        """

        return self._count_requests_by_status(SrpRequest.Status.APPROVED)

    @property
    def rejected_requests_count(self) -> int:
        """
        Get the number of rejected SRP requests linked to this SRP link.

        :return: The number of rejected SRP requests.
        :rtype: int
        """

        return self._count_requests_by_status(SrpRequest.Status.REJECTED)

    @property
    def requests(self) -> models.QuerySet:
        """
        Get all SRP requests linked to this SRP link.

        :return: A queryset of all SRP requests.
        :rtype: models.QuerySet
        """

        return self.srp_requests.all()

    @property
    def pending_cost(self) -> int:
        """
        Calculate the total payout amount for all pending SRP requests linked to this SRP link.

        :return: The total payout amount for pending requests.
        :rtype: int
        """

        return (
            self.srp_requests.filter(
                request_status=SrpRequest.Status.PENDING
            ).aggregate(total=models.aggregates.Sum("payout_amount"))["total"]
            or 0
        )

    @staticmethod
    def total_srp_cost() -> int:
        """
        Calculate the total payout amount for all approved SRP requests across all SRP links.

        :return: The total payout amount.
        :rtype: int
        """

        return (
            SrpLink.objects.aggregate(total=models.aggregates.Sum("total_cost"))[
                "total"
            ]
            or 0
        )

    @staticmethod
    def pending_srp_cost() -> int:
        """
        Calculate the total payout amount for all pending SRP requests across all SRP links.

        :return: The total payout amount for pending requests.
        :rtype: int
        """

        return (
            SrpRequest.objects.filter(
                request_status=SrpRequest.Status.PENDING
            ).aggregate(total=models.aggregates.Sum("payout_amount"))["total"]
            or 0
        )


class BonusGroup(models.Model):
    """
    Bonus Group model
    """

    group = models.OneToOneField(
        to=Group,
        on_delete=models.CASCADE,
        related_name="aasrp_bonus_group",
        verbose_name=_("Group"),
    )
    bonus_percentage = models.FloatField(
        default=0.0, verbose_name=_("Bonus percentage")
    )

    class Meta:  # pylint: disable=too-few-public-methods
        """
        Meta options for the BonusGroup model.
        """

        default_permissions = ()
        verbose_name = _("Bonus group")
        verbose_name_plural = _("Bonus groups")

    def __str__(self) -> str:
        """
        Return the string representation of the BonusGroup instance.

        :return: The name of the bonus group.
        :rtype: str
        """

        return str(self.group)


class SrpRequest(models.Model):
    """
    SRP Request model
    """

    class Status(models.TextChoices):
        """
        Choices for SRP Request status
        """

        PENDING = "Pending", _("Pending")
        APPROVED = "Approved", _("Approved")
        REJECTED = "Rejected", _("Rejected")

    request_code = models.CharField(
        max_length=254, default="", verbose_name=_("Request code")
    )
    creator = models.ForeignKey(
        to=User,
        related_name="+",
        null=True,
        blank=True,
        default=None,
        on_delete=models.SET(value=get_sentinel_user),
        help_text=_("Who created the SRP request?"),
        verbose_name=_("Creator"),
    )
    character = models.ForeignKey(
        to=EveCharacter,
        related_name="+",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        verbose_name=_("Character"),
    )
    ship = models.ForeignKey(
        to=ItemType,
        related_name="srp_requests",
        null=True,
        blank=True,
        default=None,
        on_delete=models.SET_NULL,
        verbose_name=_("Ship"),
    )
    killboard_link = models.URLField(
        max_length=254, default="", verbose_name=_("Killboard link")
    )
    killmail_id = models.PositiveBigIntegerField(
        null=True,
        blank=True,
        default=None,
        unique=True,
        verbose_name=_("Killmail ID"),
    )
    additional_info = models.TextField(
        blank=True, default="", verbose_name=_("Additional information")
    )
    request_status = models.CharField(
        max_length=8,
        choices=Status.choices,
        default=Status.PENDING,
        verbose_name=_("Request status"),
    )
    payout_amount = models.PositiveBigIntegerField(
        default=0, verbose_name=_("Payout amount")
    )
    srp_link = models.ForeignKey(
        to=SrpLink,
        related_name="srp_requests",
        on_delete=models.CASCADE,
        verbose_name=_("SRP link"),
    )
    loss_amount = models.PositiveBigIntegerField(
        default=0, verbose_name=_("Loss amount")
    )
    post_time = models.DateTimeField(
        default=timezone.now, verbose_name=_("Request time")
    )
    reject_info = models.TextField(
        blank=True, default="", verbose_name=_("Reject reason")
    )
    bonus_srp = models.FloatField(
        default=0.0,
        verbose_name=_("Bonus SRP percentage"),
        help_text=_(
            "The bonus SRP percentage applied to this request, if any. "
            "This is determined by the requestor's main character's group membership."
        ),
    )

    objects: ClassVar[SrpRequestManager] = SrpRequestManager()

    class Meta:  # pylint: disable=too-few-public-methods
        """
        Meta options for the SrpRequest model.
        """

        default_permissions = ()
        verbose_name = _("Request")
        verbose_name_plural = _("Requests")

    def __str__(self) -> str:
        """
        Return the objects string name

        :return: The string representation of the SRP request.
        :rtype: str
        """

        character_name = self.character.character_name
        user_name = get_main_character_name_from_user(self.creator)
        ship = self.ship.name
        request_code = self.request_code

        return str(
            _(
                "{character_name} ({user_name}) SRP request for: {ship} ({request_code})"
            ).format(
                character_name=character_name,
                user_name=user_name,
                ship=ship,
                request_code=request_code,
            )
        )

    def save(
        self,
        *args,
        force_insert=False,
        force_update=False,
        using=None,
        update_fields=None,
    ) -> None:
        """
        Override the save method to add custom behavior when saving an SRP request.

        :param args:
        :param force_insert:
        :param force_update:
        :param using:
        :param update_fields:
        :return:
        """

        if self.request_code == "":
            # Generate a unique request code if it is not already set
            self.request_code = get_random_string(length=16)

        # Get the bonus group for the requestor's main character (When more than one bonus group is eligible, the highest bonus percentage will be used)
        if self._state.adding and self.creator is not None and self.bonus_srp == 0.0:
            bonus_groups = BonusGroup.objects.filter(
                group__in=self.creator.groups.all()
            ).order_by("-bonus_percentage")

            if bonus_groups.exists():
                applicable_bonus_group = bonus_groups.first()

                self.bonus_srp = applicable_bonus_group.bonus_percentage

        # Call the original save method to ensure the SRP request is saved to the database
        super().save(
            *args,
            force_insert=force_insert,
            force_update=force_update,
            using=using,
            update_fields=update_fields,
        )

    @staticmethod
    def pending_requests_count_for_user(user: User) -> int | None:
        """
        Returns the number of open SRP requests for given user or None if user has no permission

        :param user:
        :type user:
        :return:
        :rtype:
        """

        # AA SRP
        if user.has_perm(perm="aasrp.manage_srp") or user.has_perm(
            perm="aasrp.manage_srp_requests"
        ):
            return SrpRequest.objects.filter(
                request_status=SrpRequest.Status.PENDING
            ).count()

        return None


class Insurance(models.Model):
    """
    Insurance Model
    """

    srp_request = models.ForeignKey(
        to=SrpRequest,
        on_delete=models.CASCADE,
        related_name="insurance",
        verbose_name=_("SRP request"),
    )
    insurance_level = models.CharField(
        max_length=254, default="", verbose_name=_("Insurance level")
    )
    insurance_cost = models.FloatField(verbose_name=_("Insurance cost"))
    insurance_payout = models.FloatField(verbose_name=_("Insurance payout"))

    class Meta:  # pylint: disable=too-few-public-methods
        """
        Meta options for the Insurance model.
        """

        default_permissions = ()
        verbose_name = _("Ship insurance")
        verbose_name_plural = _("Ship insurances")


class RequestComment(models.Model):
    """
    SRP Request Comments model
    """

    class Type(models.TextChoices):
        """
        Choices for comment types
        """

        COMMENT = "Comment", _("Comment")
        REQUEST_ADDED = "Request Added", _("SRP request added")
        REQUEST_INFO = "Request Information", _("Additional information")
        REJECT_REASON = "Reject Reason", _("Reject reason")
        STATUS_CHANGE = "Status Changed", _("Status changed")
        REVISER_COMMENT = "Reviser Comment", _("Reviser comment")

    comment = models.TextField(blank=True, default="", verbose_name=_("Comment"))

    comment_type = models.CharField(
        max_length=19,
        choices=Type.choices,
        default=Type.COMMENT,
        verbose_name=_("Comment type"),
    )

    creator = models.ForeignKey(
        to=User,
        related_name="+",
        null=True,
        blank=True,
        default=None,
        on_delete=models.SET(value=get_sentinel_user),
        verbose_name=_("Creator"),
    )

    srp_request = models.ForeignKey(
        to=SrpRequest,
        related_name="srp_request_comments",
        null=True,
        blank=True,
        default=None,
        on_delete=models.CASCADE,
        verbose_name=_("SRP request"),
    )

    comment_time = models.DateTimeField(
        default=timezone.now,
        null=True,
        blank=True,
        # Translators: This is the time when the comment was made
        verbose_name=_("Comment time"),
    )

    new_status = models.CharField(
        max_length=8,
        choices=SrpRequest.Status.choices,
        blank=True,
        default="",
        # Translators: New SRP request status that might have been set
        verbose_name=_("New SRP request status"),
    )

    class Meta:  # pylint: disable=too-few-public-methods
        """
        Meta options for the RequestComment model.
        """

        default_permissions = ()
        verbose_name = _("Comment")
        verbose_name_plural = _("Comments")


class UserSetting(models.Model):
    """
    User settings
    """

    user = models.ForeignKey(
        to=User,
        related_name="+",
        null=True,
        blank=True,
        default=None,
        on_delete=models.SET(value=get_sentinel_user),
        verbose_name=_("User"),
    )

    disable_notifications = models.BooleanField(
        default=False, verbose_name=_("Disable notifications")
    )

    ui_character = models.ForeignKey(
        to=EveCharacter,
        related_name="+",
        null=True,
        blank=True,
        default=None,
        on_delete=models.SET_NULL,
        verbose_name=_("In-game UI character"),
        help_text=_(
            "Character used to open information windows in your EVE client "
            "from the SRP requests view"
        ),
    )

    class Meta:  # pylint: disable=too-few-public-methods
        """
        Meta options for the UserSetting model.
        """

        default_permissions = ()
        verbose_name = _("User settings")
        verbose_name_plural = _("User settings")


class Setting(SingletonModel):
    """
    SRP module settings
    """

    class Field(models.TextChoices):
        """
        Choices for Setting.Field
        """

        SRP_TEAM_DISCORD_CHANNEL_ID = "srp_team_discord_channel_id", _(
            "SRP team Discord channel ID"
        )
        LOSS_VALUE_SOURCE = "loss_value_source", _("Loss value source")
        PAYOUT_RECEIVER = "payout_receiver", _("Payout receiver")
        PAYOUT_EDITABLE_MODE = "payout_editable_mode", _("Payout editable mode")

    class PayoutEditableMode(models.TextChoices):
        """
        Choices for Setting.PayoutEditableMode
        """

        POPUP = "popup", _("Popup")
        INLINE = "inline", _("Inline")

    class PayoutReceiver(models.TextChoices):
        """
        Choices for Setting.PayoutReceiver
        """

        REQUESTOR = "requestor", _("Requestor's main character")
        LOSER = "loser", _("The character that lost the ship")

    class LossValueSource(models.TextChoices):
        """
        Choices for Setting.LossValueSource
        """

        FITTED_VALUE = "fittedValue", _("Fitted value (Ship and Fitting)")
        TOTAL_VALUE = "totalValue", _("Total value (Ship, Fitting and Cargo)")

    srp_team_discord_channel_id = models.PositiveBigIntegerField(
        blank=True,
        default=None,
        null=True,
        verbose_name=Field.SRP_TEAM_DISCORD_CHANNEL_ID.label,  # pylint: disable=no-member
    )

    loss_value_source = models.CharField(
        choices=LossValueSource.choices,
        default=LossValueSource.TOTAL_VALUE,
        help_text=_(
            "The source for the loss value of a killmail. "
            "Fitted value is the value of the ship and its fitting. "
            "Total value is the value of the ship, its fitting and the cargo. "
            "(Default: Total value)"
        ),
        max_length=11,
        verbose_name=Field.LOSS_VALUE_SOURCE.label,  # pylint: disable=no-member
    )
    payout_receiver = models.CharField(
        choices=PayoutReceiver.choices,
        default=PayoutReceiver.REQUESTOR,
        help_text=_(
            "Who should receive the payout for an approved SRP request? "
            "The requestor's main character or the character that lost the ship. "
            "(Default: Requestor's main character)"
        ),
        max_length=9,
        verbose_name=Field.PAYOUT_RECEIVER.label,  # pylint: disable=no-member
    )
    payout_editable_mode = models.CharField(
        choices=PayoutEditableMode.choices,
        default=PayoutEditableMode.POPUP,
        help_text=_(
            "How should the payout amount be edited? "
            "Popup will open a popup window to edit the payout amount. "
            "Inline will allow editing the payout amount directly in the table. "
            "(Default: Popup)"
        ),
        max_length=6,
        verbose_name=Field.PAYOUT_EDITABLE_MODE.label,  # pylint: disable=no-member
    )

    objects: ClassVar[SettingManager] = SettingManager()

    class Meta:  # pylint: disable=too-few-public-methods
        """
        Meta options for the Setting model.
        """

        default_permissions = ()
        verbose_name = _("Setting")
        verbose_name_plural = _("Settings")

    def __str__(self) -> str:
        """
        Return the objects string name

        :return:
        :rtype:
        """

        return str(_("AA-SRP settings"))
