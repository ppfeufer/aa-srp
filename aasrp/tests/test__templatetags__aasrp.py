"""
Tests for the template tags
"""

# Standard Library
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

# Django
from django.template import Context, Template
from django.test import RequestFactory, override_settings

# Alliance Auth
from allianceauth.framework.api.user import get_sentinel_user
from allianceauth.tests.auth_utils import AuthUtils
from allianceauth.utils.testing import NoSocketsTestCase

# AA SRP
from aasrp.models import SrpLink
from aasrp.templatetags.aasrp import aasrp_sri, srp_request_action_icons
from aasrp.tests.fixtures.randomise import random_id


class TestAasrpSri(NoSocketsTestCase):
    """
    Test the aasrp_sri template tag
    """

    @patch("aasrp.templatetags.aasrp.sri")
    def test_uses_sri_attrs_when_available(self, mock_sri) -> None:
        """
        Test the django-sri >= 1 sri_attrs branch
        """

        mock_sri.sri_attrs.return_value = (
            'integrity="sha384-test" crossorigin="anonymous"'
        )

        result = aasrp_sri(path="css/aasrp.min.css")

        self.assertEqual(
            first=result,
            second='integrity="sha384-test" crossorigin="anonymous"',
        )
        mock_sri.sri_attrs.assert_called_once_with("css/aasrp.min.css")

    @override_settings(USE_SRI=False)
    @patch(
        "aasrp.templatetags.aasrp.sri",
        new=SimpleNamespace(),
    )
    def test_returns_empty_when_sri_disabled(self) -> None:
        """
        Test the legacy branch with SRI disabled
        """

        result = aasrp_sri(path="css/aasrp.min.css")

        self.assertEqual(first=result, second="")

    @override_settings(USE_SRI=True)
    @patch("aasrp.templatetags.aasrp.flatatt")
    def test_returns_integrity_attributes_when_sri_enabled(self, mock_flatatt) -> None:
        """
        Test the legacy branch with SRI enabled
        """

        mock_flatatt.return_value = 'integrity="sha384-test" crossorigin="anonymous"'
        mock_sri_integrity_static = MagicMock(return_value="sha384-test")
        legacy_sri = SimpleNamespace(sri_integrity_static=mock_sri_integrity_static)

        with patch(
            "aasrp.templatetags.aasrp.sri",
            new=legacy_sri,
        ):
            result = aasrp_sri(path="css/aasrp.min.css")

        self.assertEqual(
            first=result,
            second='integrity="sha384-test" crossorigin="anonymous"',
        )
        mock_sri_integrity_static.assert_called_once_with("css/aasrp.min.css")
        mock_flatatt.assert_called_once_with(
            {"integrity": "sha384-test", "crossorigin": "anonymous"}
        )


class TestMainCharacterName(NoSocketsTestCase):
    """
    Tests for main_character_name template tag
    """

    def setUp(self) -> None:
        """
        Set up the test class by initializing the template for main_character_name.

        :return:
        """

        self.template = Template(
            template_string="{% load aasrp %}{{ user|main_character_name }}"
        )

    def test_should_contain_character_name_for_users_with_main(self):
        """
        Should contain the character name for a user with a main set

        :return:
        :rtype:
        """

        # given
        user = AuthUtils.create_member(username="William Riker")
        AuthUtils.add_main_character_2(
            user=user,
            name="William Riker",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="William Riker")

    def test_should_contain_user_character_name_for_users_without_main(self):
        """
        Should return the username for a users without a main character

        :return:
        :rtype:
        """

        # given
        user = AuthUtils.create_user(username="john")
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="john")

    def test_should_return_deleted_user_for_sentinel_user(self):
        """
        Should return "deleted" for the sentinel user

        :return:
        :rtype:
        """

        # given
        user = get_sentinel_user()
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="deleted")

    def test_should_be_deleted_for_none(self):
        """
        Test should be empty

        :return:
        :rtype:
        """

        # given
        context = Context(dict_={"user": None})
        # when
        result = self.template.render(context=context)
        # then
        self.assertEqual(first=result, second="deleted")


class TestMainCharacterId(NoSocketsTestCase):
    """
    Tests for main_character_id template tag
    """

    def setUp(self) -> None:
        self.template = Template(
            template_string="{% load aasrp %}{{ user|main_character_id }}"
        )

    def test_should_contain_character_id_for_users_with_main(self):
        """
        Test should contain main character ID for users with main

        :return:
        :rtype:
        """

        character_id = random_id()

        # given
        user = AuthUtils.create_member(username="William Riker")
        AuthUtils.add_main_character_2(
            user=user,
            name="William Riker",
            character_id=character_id,
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second=str(character_id))

    def test_should_contain_dummy_id_for_users_without_main(self):
        """
        Test should contain a dummy ID (1) for users without a main character

        :return:
        :rtype:
        """

        # given
        user = AuthUtils.create_user(username="john")
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="1")

    def test_should_be_dummy_id_for_sentinel_user(self):
        """
        Test should return a dummy ID (1) for the sentinel user

        :return:
        :rtype:
        """

        # given
        user = get_sentinel_user()
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="1")

    def test_should_be_dummy_id_for_none(self):
        """
        Test should return a dummy ID (1) for None

        :return:
        :rtype:
        """

        # given
        context = Context(dict_={"user": None})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="1")


class TestMainCharacterCorporationName(NoSocketsTestCase):
    """
    Tests for main_character_corporation_name template tag
    """

    def setUp(self) -> None:
        """
        Setup the template for testing the main_character_corporation_name template tag.

        :return:
        """

        self.template = Template(
            template_string="{% load aasrp %}{{ user|main_character_corporation_name }}"
        )

    def test_should_contain_corp_name_for_users_with_main(self):
        """
        Test should return the corporation name for users with a main character

        :return:
        :rtype:
        """

        # given
        user = AuthUtils.create_member(username="William Riker")
        AuthUtils.add_main_character_2(
            user=user,
            name="William Riker",
            character_id=random_id(),
            corp_id=random_id(),
            corp_name="Starfleet Command",
            corp_ticker="WYT",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="Starfleet Command")

    def test_should_be_empty_for_users_without_main(self):
        """
        Test should be empty for users without a main character

        :return:
        :rtype:
        """

        # given
        user = AuthUtils.create_user(username="john")
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="")

    def test_should_be_empty_for_sentinel_user(self):
        """
        Test should be empty for the sentinel user

        :return:
        :rtype:
        """

        # given
        user = get_sentinel_user()
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="")

    def test_should_be_empty_for_none(self):
        """
        Test should be empty for None

        :return:
        :rtype:
        """

        # given
        context = Context(dict_={"user": None})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="")


class TestMainCorporationId(NoSocketsTestCase):
    """
    Tests for main_character_corporation_id template tag
    """

    def setUp(self) -> None:
        """
        Setup the template for testing the main_character_corporation_id template tag.

        :return:
        """

        self.template = Template(
            template_string="{% load aasrp %}{{ user|main_character_corporation_id }}"
        )

    def test_should_contain_corporation_id_for_users_with_main(self):
        """
        Test should return the main character's corp ID for users with a main character

        :return:
        :rtype:
        """

        corporation_id = random_id()

        # given
        user = AuthUtils.create_member(username="William Riker")
        AuthUtils.add_main_character_2(
            user=user,
            name="William Riker",
            character_id=random_id(),
            corp_id=corporation_id,
            corp_name="Starfleet Command",
            corp_ticker="WYT",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second=str(corporation_id))

    def test_should_be_dummy_id_for_users_without_main(self):
        """
        Test should return a dummy ID (1) for users without a main character

        :return:
        :rtype:
        """

        # given
        user = AuthUtils.create_user(username="john")
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)
        # then

        self.assertEqual(first=result, second="1")

    def test_should_be_dummy_id_for_sentinel_user(self):
        """
        Test should return a dummy ID (1) for the sentinel user

        :return:
        :rtype:
        """

        # given
        user = get_sentinel_user()
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="1")

    def test_should_be_dummy_id_for_none(self):
        """
        Test should return a dummy ID (1) for None

        :return:
        :rtype:
        """

        # given
        context = Context(dict_={"user": None})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="1")


class TestMainCharacterAllianceName(NoSocketsTestCase):
    """
    Tests for main_character_alliance_name template tag
    """

    def setUp(self) -> None:
        """
        Setup the template for testing the main_character_alliance_name template tag.

        :return:
        :rtype:
        """

        self.template = Template(
            template_string="{% load aasrp %}{{ user|main_character_alliance_name }}"
        )

    def test_should_contain_alliance_name_for_users_with_main(self):
        """
        Test should return the main character's alliance name for users with a main character

        :return:
        :rtype:
        """

        # given
        user = AuthUtils.create_member(username="William Riker")
        AuthUtils.add_main_character_2(
            user=user,
            name="William Riker",
            character_id=random_id(),
            corp_id=random_id(),
            corp_name="Starfleet Command",
            corp_ticker="WYT",
            alliance_id=random_id(),
            alliance_name="United Federation of Planets",
        )

        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="United Federation of Planets")

    def test_should_be_empty_for_users_without_main(self):
        """
        Test should be empty for users without a main character

        :return:
        :rtype:
        """

        # given
        user = AuthUtils.create_user(username="john")
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="")

    def test_should_be_empty_when_main_is_not_in_an_alliance(self):
        """
        Test should be empty when a main character is not in an alliance

        :return:
        :rtype:
        """

        # given
        user = AuthUtils.create_member(username="William Riker")
        AuthUtils.add_main_character_2(
            user=user,
            name="William Riker",
            character_id=random_id(),
            corp_id=random_id(),
            corp_name="Starfleet",
            corp_ticker="SF",
            alliance_id=None,
            alliance_name="",
        )

        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="")

    def test_should_be_empty_for_sentinel_user(self):
        """
        Test should be empty for the sentinel user

        :return:
        :rtype:
        """

        # given
        user = get_sentinel_user()
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="")

    def test_should_be_empty_for_none(self):
        """
        Test should be empty for None

        :return:
        :rtype:
        """

        # given
        context = Context(dict_={"user": None})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="")


class TestMainAllianceId(NoSocketsTestCase):
    """
    Tests for main_character_alliance_id template tag
    """

    def setUp(self) -> None:
        """
        Setup the template for testing the main_character_alliance_id template tag.

        :return:
        :rtype:
        """

        self.template = Template(
            template_string="{% load aasrp %}{{ user|main_character_alliance_id }}"
        )

    def test_should_contain_alliance_id_for_users_with_main(self):
        """
        Test should return the main character's alliance ID for user with a main character

        :return:
        :rtype:
        """

        alliance_id = random_id()

        # given
        user = AuthUtils.create_member(username="William Riker")
        AuthUtils.add_main_character_2(
            user=user,
            name="William Riker",
            character_id=random_id(),
            corp_id=random_id(),
            corp_name="Starfleet Command",
            corp_ticker="WYT",
            alliance_id=alliance_id,
            alliance_name="United Federation of Planets",
        )
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second=str(alliance_id))

    def test_should_be_dummy_id_for_users_without_main(self):
        """
        Test should return a dummy ID (1) for user without a main character

        :return:
        :rtype:
        """

        # given
        user = AuthUtils.create_user(username="john")
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="1")

    def test_should_dummy_id_when_main_is_not_in_an_alliance(self):
        """
        Test should return a dummy ID (1) when the main character is not in an alliance

        :return:
        :rtype:
        """

        # given
        user = AuthUtils.create_member(username="William Riker")
        AuthUtils.add_main_character_2(
            user=user,
            name="William Riker",
            character_id=random_id(),
            corp_id=random_id(),
            corp_name="Starfleet",
            corp_ticker="SF",
            alliance_id=None,
            alliance_name="",
        )

        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="1")

    def test_should_be_dummy_id_for_sentinel_user(self):
        """
        Test should return a dummy ID (1) for the sentinel user

        :return:
        :rtype:
        """

        # given
        user = get_sentinel_user()
        context = Context(dict_={"user": user})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="1")

    def test_should_be_dummy_id_for_none(self):
        """
        Test should return a dummy ID (1) for None

        :return:
        :rtype:
        """

        # given
        context = Context(dict_={"user": None})

        # when
        result = self.template.render(context=context)

        # then
        self.assertEqual(first=result, second="1")


class TestSrpLinkActions(NoSocketsTestCase):
    """
    Tests for srp_link_actions template tag
    """

    def setUp(self) -> None:
        """
        Set up the test class by initializing the template for srp_link_actions.

        :return:
        """

        self.template = Template(
            template_string="{% load aasrp %}{{ srp_link|srp_link_actions:request }}"
        )

    def test_should_return_empty_string_when_srp_link_is_none(self):
        """
        Test that the template tag returns an empty string when srp_link is None.

        :return:
        """

        context = Context(
            dict_={"srp_link": None, "request": RequestFactory().get("/")}
        )

        result = self.template.render(context=context)

        self.assertEqual(first=result, second="")

    def test_should_render_raw_html_from_action_icons(self):
        """
        Test that the template tag renders raw HTML returned from dashboard_action_icons.

        :return:
        """

        srp_link = SrpLink(srp_name="SRP", fleet_time="2026-01-01T00:00:00Z")
        context = Context(
            dict_={"srp_link": srp_link, "request": RequestFactory().get("/")}
        )

        with patch("aasrp.templatetags.aasrp.dashboard_action_icons") as mock_icons:
            mock_icons.return_value = "<span>View & Edit</span>"

            result = self.template.render(context=context)

        self.assertEqual(first=result, second="<span>View & Edit</span>")

    def test_should_pass_request_and_srp_link_to_dashboard_action_icons(self):
        """
        Test that the template tag passes the request and srp_link to dashboard_action_icons.

        :return:
        """

        srp_link = SrpLink(srp_name="SRP", fleet_time="2026-01-01T00:00:00Z")
        request = RequestFactory().get("/")
        context = Context(dict_={"srp_link": srp_link, "request": request})

        with patch("aasrp.templatetags.aasrp.dashboard_action_icons") as mock_icons:
            mock_icons.return_value = "<span>Actions</span>"

            self.template.render(context=context)

        mock_icons.assert_called_once_with(request=request, srp_link=srp_link)


class TestSrpRequestActionIcons(NoSocketsTestCase):
    """
    Tests for srp_request_action_icons template tag
    """

    def test_returns_empty_string_when_user_has_no_required_permissions(self):
        """
        Test that the template tag returns an empty string when the user has no required permissions.

        :return:
        """

        user = AuthUtils.create_member(username="Miles O'Brien")
        AuthUtils.add_main_character_2(
            user=user,
            name="Miles O'Brien",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        user = AuthUtils.add_permissions_to_user_by_name(
            perms=["aasrp.basic_access"], user=user, disconnect_signals=True
        )
        request = RequestFactory().get("/")
        request.user = user

        with patch(
            "aasrp.templatetags.aasrp.get_srp_request_action_icons"
        ) as mock_icons:
            result = srp_request_action_icons(
                context={"request": request},
                srp_link=MagicMock(),
                srp_request=MagicMock(),
            )

        self.assertEqual(first=result, second="")
        mock_icons.assert_not_called()

    def test_returns_icons_when_user_has_manage_srp_permission(self):
        """
        Test that the template tag returns the action icons when the user has the "aasrp.manage_srp" permission.

        :return:
        """

        user = AuthUtils.create_member(username="Kira Nerys")
        AuthUtils.add_main_character_2(
            user=user,
            name="Kira Nerys",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        user = AuthUtils.add_permissions_to_user_by_name(
            perms=["aasrp.manage_srp"], user=user, disconnect_signals=True
        )
        request = RequestFactory().get("/")
        request.user = user
        srp_link = MagicMock()
        srp_request = MagicMock()

        with patch(
            "aasrp.templatetags.aasrp.get_srp_request_action_icons"
        ) as mock_icons:
            mock_icons.return_value = "<button>Open</button>"

            result = srp_request_action_icons(
                context={"request": request},
                srp_link=srp_link,
                srp_request=srp_request,
            )

        self.assertEqual(first=result, second="<button>Open</button>")
        mock_icons.assert_called_once_with(request, srp_link, srp_request)

    def test_returns_icons_when_user_has_manage_srp_requests_permission(self):
        """
        Test that the template tag returns the action icons when the user has the "aasrp.manage_srp_requests" permission.

        :return:
        """

        user = AuthUtils.create_member(username="Jadzia Dax")
        AuthUtils.add_main_character_2(
            user=user,
            name="Jadzia Dax",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        user = AuthUtils.add_permissions_to_user_by_name(
            perms=["aasrp.manage_srp_requests"], user=user, disconnect_signals=True
        )
        request = RequestFactory().get("/")
        request.user = user
        srp_link = MagicMock()
        srp_request = MagicMock()

        with patch(
            "aasrp.templatetags.aasrp.get_srp_request_action_icons"
        ) as mock_icons:
            mock_icons.return_value = "<span>Actions</span>"

            result = srp_request_action_icons(
                context={"request": request},
                srp_link=srp_link,
                srp_request=srp_request,
            )

        self.assertEqual(first=result, second="<span>Actions</span>")
        mock_icons.assert_called_once_with(request, srp_link, srp_request)

    def test_raises_key_error_when_request_is_missing_from_context(self):
        """
        Test that the template tag raises a KeyError when the 'request' key is missing from the context.

        :return:
        """

        with self.assertRaises(KeyError):
            srp_request_action_icons(
                context={},
                srp_link=MagicMock(),
                srp_request=MagicMock(),
            )


class TestFirstLineExcerpt(NoSocketsTestCase):
    """
    Tests for first_line_excerpt template filter
    """

    def setUp(self) -> None:
        """
        Set up the test class by initializing the template for first_line_excerpt.

        :return:
        """

        self.template = Template(
            template_string="{% load aasrp %}{{ text|first_line_excerpt }}"
        )

    def test_returns_first_line_for_multiline_text(self):
        """
        Test that the template filter returns the first line of a multiline text.

        :return:
        """

        context = Context(dict_={"text": "First line\nSecond line\nThird line"})

        result = self.template.render(context=context)

        self.assertEqual(first=result, second="First line")

    def test_ignores_leading_blank_lines_and_trims_surrounding_whitespace(self):
        """
        Test that the template filter ignores leading blank lines and trims surrounding whitespace.

        :return:
        """

        context = Context(dict_={"text": "\n\n   First line   \nSecond line"})

        result = self.template.render(context=context)

        self.assertEqual(first=result, second="First line")

    def test_returns_single_line_when_text_has_no_line_breaks(self):
        """
        Test that the template filter returns the single line when the text has no line breaks.

        :return:
        """

        context = Context(dict_={"text": "  Single line value  "})

        result = self.template.render(context=context)

        self.assertEqual(first=result, second="Single line value")

    def test_returns_empty_string_for_empty_or_whitespace_only_text(self):
        """
        Test that the template filter returns an empty string for empty or whitespace-only text.

        :return:
        """

        context = Context(dict_={"text": "   \n\n  "})

        result = self.template.render(context=context)

        self.assertEqual(first=result, second="")
