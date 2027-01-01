"""
Tests for aasrp/views/general.py
"""

# Standard Library
import importlib
import sys
import types
from contextlib import ExitStack
from http import HTTPStatus
from unittest.mock import MagicMock, patch

# Third Party
import requests
from eve_sde.models import ItemType

# Django
from django.contrib.messages import get_messages
from django.test import Client
from django.urls import reverse
from django.utils import timezone

# Django ESI
from esi.exceptions import HTTPClientError

# Alliance Auth
from allianceauth.authentication.models import Permission
from allianceauth.eveonline.models import EveCharacter
from allianceauth.tests.auth_utils import AuthUtils
from allianceauth.utils.testing import NoSocketsTestCase

# AA SRP
from aasrp.models import Setting, SrpLink, SrpRequest, UserSetting
from aasrp.tests.fixtures.randomise import random_id
from aasrp.views.general import _save_srp_request

MODULE = "aasrp.views.general"


class TestGeneralModuleOptionalFittingsImport(NoSocketsTestCase):
    """
    Tests for optional Doctrine import in aasrp.views.general.
    """

    def _import_general_module_with_fittings_state(
        self, fittings_is_installed: bool, include_fittings_module: bool = False
    ):
        """
        Import aasrp.views.general with a controlled fittings installation state.

        :param fittings_is_installed:
        :type fittings_is_installed:
        :param include_fittings_module:
        :type include_fittings_module:
        :return:
        :rtype:
        """

        original_module = sys.modules.get(MODULE)
        sys.modules.pop(MODULE, None)

        with ExitStack() as stack:
            stack.enter_context(
                patch(
                    "aasrp.app_settings.fittings_installed",
                    return_value=fittings_is_installed,
                )
            )

            if include_fittings_module:
                fake_fittings_module = types.ModuleType("fittings")
                fake_fittings_models_module = types.ModuleType("fittings.models")

                class FakeDoctrine:
                    pass

                fake_fittings_models_module.Doctrine = FakeDoctrine

                stack.enter_context(
                    patch.dict(
                        sys.modules,
                        {
                            "fittings": fake_fittings_module,
                            "fittings.models": fake_fittings_models_module,
                        },
                    )
                )

            imported_module = importlib.import_module(MODULE)

        sys.modules.pop(MODULE, None)
        if original_module is not None:
            sys.modules[MODULE] = original_module

        return imported_module

    def test_imports_doctrine_when_fittings_is_installed(self):
        """
        Test that Doctrine is imported when fittings is installed.

        :return:
        :rtype:
        """

        imported_module = self._import_general_module_with_fittings_state(
            fittings_is_installed=True, include_fittings_module=True
        )

        self.assertTrue(hasattr(imported_module, "Doctrine"))
        self.assertEqual(imported_module.Doctrine.__name__, "FakeDoctrine")

    def test_does_not_import_doctrine_when_fittings_is_not_installed(self):
        """
        Test that Doctrine is not imported when fittings is not installed.

        :return:
        :rtype:
        """

        imported_module = self._import_general_module_with_fittings_state(
            fittings_is_installed=False
        )

        self.assertFalse(hasattr(imported_module, "Doctrine"))


class TestViewsBase(NoSocketsTestCase):
    """
    Base test case for views tests.
    """

    def setUp(self) -> None:
        """
        Set up a SrpLink instance for testing.

        :return:
        :rtype:
        """

        self.user_jean_luc_picard = AuthUtils.create_member(username="Jean Luc Picard")
        AuthUtils.add_main_character_2(
            user=self.user_jean_luc_picard,
            name="Jean Luc Picard",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        self.user_jean_luc_picard = AuthUtils.add_permissions_to_user_by_name(
            perms=["aasrp.basic_access", "aasrp.manage_srp"],
            user=self.user_jean_luc_picard,
            disconnect_signals=True,
        )
        self.user_wesley_crusher = AuthUtils.create_member(username="Wesley Crusher")
        AuthUtils.add_main_character_2(
            user=self.user_wesley_crusher,
            name="Wesley Crusher",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        self.user_wesley_crusher = AuthUtils.add_permissions_to_user_by_name(
            perms=["aasrp.basic_access"],
            user=self.user_wesley_crusher,
            disconnect_signals=True,
        )


class TestViewOwnRequests(TestViewsBase):
    """
    Test the view_own_requests view.
    """

    def test_redirects_unauthenticated_user(self):
        """
        Test that an unauthenticated user is redirected to the login page when trying to access the view_own_requests view.

        :return:
        :rtype:
        """

        response = self.client.get(reverse("aasrp:own_srp_requests"))

        self.assertEqual(response.status_code, HTTPStatus.FOUND)

    def test_renders_template_for_authenticated_user(self):
        """
        Test that an authenticated user can access the view_own_requests view and the correct template is used.

        :return:
        :rtype:
        """

        self.client.force_login(self.user_jean_luc_picard)

        response = self.client.get(reverse("aasrp:own_srp_requests"))

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTemplateUsed(response, "aasrp/view-own-requests.html")


class TestUserSettingsView(TestViewsBase):
    def test_renders_user_settings_template_for_authenticated_user(self):
        """
        Test that an authenticated user can access the user_settings view and the correct template is used.

        :return:
        :rtype:
        """

        self.client.force_login(self.user_wesley_crusher)
        response = self.client.get(reverse("aasrp:user_settings"))

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTemplateUsed(response, "aasrp/user-settings.html")

    def test_redirects_unauthenticated_user_to_login(self):
        """
        Test that an unauthenticated user is redirected to the login page when trying to access the user_settings view.

        :return:
        :rtype:
        """

        response = self.client.get(reverse("aasrp:user_settings"))

        self.assertEqual(response.status_code, HTTPStatus.FOUND)
        self.assertIn("/login/", response.url)

    def test_saves_valid_user_settings_form(self):
        """
        Test that a valid user settings form is saved correctly.

        :return:
        :rtype:
        """

        user = self.user_wesley_crusher
        self.client.force_login(user)

        user_settings = UserSetting.objects.create(
            user=user, disable_notifications=False
        )
        form_data = {"disable_notifications": "on"}
        response = self.client.post(reverse("aasrp:user_settings"), data=form_data)
        user_settings.refresh_from_db()

        self.assertEqual(user_settings.disable_notifications, True)
        self.assertRedirects(response, reverse("aasrp:user_settings"))

    def test_does_not_save_invalid_user_settings_form(self):
        """
        Test that an invalid user settings form does not change the settings.

        :return:
        :rtype:
        """

        user = self.user_wesley_crusher
        self.client.force_login(user)

        user_settings = UserSetting.objects.create(
            user=user, disable_notifications=False
        )
        form_data = {}  # Checkbox omitted
        response = self.client.post(reverse("aasrp:user_settings"), data=form_data)
        user_settings.refresh_from_db()

        self.assertEqual(user_settings.disable_notifications, False)
        self.assertRedirects(response, reverse("aasrp:user_settings"))

    def test_re_renders_form_when_posted_user_settings_are_invalid(self):
        """
        Test that when invalid user settings are posted, the form is re-rendered with errors.

        :return:
        """

        user = self.user_jean_luc_picard
        self.client.force_login(user)

        user_settings = UserSetting.objects.create(
            user=user, disable_notifications=False
        )

        response = self.client.post(
            reverse("aasrp:user_settings"),
            data={
                "disable_notifications": "on",
                "ui_character": "99999999",
            },
        )
        user_settings.refresh_from_db()

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTemplateUsed(response, "aasrp/user-settings.html")
        self.assertTrue(response.context["user_settings_form"].errors)
        self.assertEqual(user_settings.disable_notifications, False)


class TestSrpLinkAddView(NoSocketsTestCase):
    """
    Tests for the srp_link_add view.
    """

    @classmethod
    def setUpTestData(cls):
        """
        Set up test data for the srp_link_add view tests.

        :return:
        :rtype:
        """

        cls.user = AuthUtils.create_user("test_user")

        AuthUtils.add_permission_to_user_by_name("aasrp.basic_access", cls.user)
        AuthUtils.add_permission_to_user_by_name("aasrp.create_srp", cls.user)
        AuthUtils.add_main_character_2(
            cls.user, name="Test Character", character_id=random_id()
        )

    def setUp(self):
        """
        Set up the test client and log in the test user.
        :return:
        :rtype:
        """

        self.client = Client()
        self.client.force_login(self.user)

    def test_srp_link_add_get_renders(self):
        """
        Test that the add SRP link GET view renders correctly.

        :return:
        :rtype:
        """

        response = self.client.get(reverse("aasrp:add_srp_link"))

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTemplateUsed(response, "aasrp/link-add.html")

    def test_srp_link_add_post_valid(self):
        """
        Test that a valid POST creates a new SRP link.

        :return:
        :rtype:
        """

        response = self.client.post(
            reverse("aasrp:add_srp_link"),
            data={
                "srp_name": "Test Fleet",
                "fleet_time": "2024-01-01 12:00:00",
                "fleet_doctrine": "Test Doctrine",
                "aar_link": "",
                "debrief_link": "",
            },
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))
        self.assertTrue(SrpLink.objects.filter(srp_name="Test Fleet").exists())

    def test_srp_link_add_post_invalid(self):
        """
        Test that an invalid POST does not create a new SRP link and re-renders the form with errors.

        :return:
        :rtype:
        """

        response = self.client.post(
            reverse("aasrp:add_srp_link"),
            data={},
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTemplateUsed(response, "aasrp/link-add.html")

    def test_srp_link_add_requires_permission(self):
        """
        Test that adding an SRP link requires the create_srp permission.

        :return:
        :rtype:
        """

        user_no_perm = AuthUtils.create_user("user_no_perm")
        AuthUtils.add_permission_to_user_by_name("aasrp.basic_access", user_no_perm)
        self.client.force_login(user_no_perm)

        response = self.client.get(reverse("aasrp:add_srp_link"))

        self.assertNotEqual(response.status_code, HTTPStatus.OK)

    @patch(MODULE + ".Doctrine.objects.all")
    @patch(MODULE + ".fittings_installed", return_value=True)
    def test_srp_link_add_includes_doctrines_when_fittings_is_installed(
        self, _mock_fittings_installed, mock_doctrine_all
    ):
        """
        Test that doctrines are added to the context when fittings is installed.

        :return:
        :rtype:
        """

        expected_doctrines = [{"name": "Alpha Doctrine"}, {"name": "Bravo Doctrine"}]

        mock_queryset = MagicMock()
        mock_values_qs = MagicMock()
        mock_values_qs.order_by.return_value = expected_doctrines
        mock_queryset.values.return_value = mock_values_qs
        mock_doctrine_all.return_value = mock_queryset

        response = self.client.get(reverse("aasrp:add_srp_link"))

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertIn("doctrines", response.context)
        self.assertEqual(response.context["doctrines"], expected_doctrines)
        mock_doctrine_all.assert_called_once_with()
        mock_queryset.values.assert_called_once_with("name")
        mock_values_qs.order_by.assert_called_once_with("name")

    @patch(MODULE + ".Doctrine.objects.all")
    @patch(MODULE + ".fittings_installed", return_value=False)
    def test_srp_link_add_omits_doctrines_when_fittings_is_not_installed(
        self, _mock_fittings_installed, mock_doctrine_all
    ):
        """
        Test that doctrines are not added to the context when fittings is not installed.

        :return:
        :rtype:
        """

        response = self.client.get(reverse("aasrp:add_srp_link"))

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertNotIn("doctrines", response.context)
        mock_doctrine_all.assert_not_called()


class TestSrpLinkEditView(NoSocketsTestCase):
    """
    Tests for the srp_link_edit view.
    """

    @classmethod
    def setUpTestData(cls):
        """
        Set up test data for the srp_link_edit view tests.

        :return:
        :rtype:
        """

        cls.user = AuthUtils.create_user("test_user")

        AuthUtils.add_permission_to_user_by_name("aasrp.basic_access", cls.user)
        AuthUtils.add_permission_to_user_by_name("aasrp.create_srp", cls.user)
        AuthUtils.add_main_character_2(
            cls.user, name="Test Character", character_id=random_id()
        )

        cls.srp_link = SrpLink.objects.create(
            srp_name="Test Fleet",
            fleet_time="2024-01-01 12:00:00",
            fleet_doctrine="Test Doctrine",
            srp_code="TESTCODE1234",
            creator=cls.user,
        )

    def setUp(self):
        """
        Set up the test client and log in the test user.

        :return:
        :rtype:
        """

        self.client = Client()
        self.client.force_login(self.user)

    def test_srp_link_edit_get_renders(self):
        """
        Test that the edit SRP link GET view renders correctly.

        :return:
        :rtype:
        """

        response = self.client.get(
            reverse("aasrp:edit_srp_link", args=[self.srp_link.srp_code])
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTemplateUsed(response, "aasrp/link-edit.html")

    def test_srp_link_edit_get_allowed_for_manage_srp_requests_permission(self):
        """
        Test that manage_srp_requests permission allows editing a link
        the user did not create.
        """

        user = AuthUtils.create_member(username="SRP Requests Manager")
        AuthUtils.add_main_character_2(
            user=user,
            name="SRP Requests Manager",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        user = AuthUtils.add_permissions_to_user_by_name(
            perms=[
                "aasrp.basic_access",
                "aasrp.create_srp",
                "aasrp.manage_srp_requests",
            ],
            user=user,
            disconnect_signals=True,
        )
        self.client.force_login(user)

        response = self.client.get(
            reverse("aasrp:edit_srp_link", args=[self.srp_link.srp_code])
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTemplateUsed(response, "aasrp/link-edit.html")

    def test_srp_link_edit_get_denied_for_other_create_srp_user(self):
        """
        Test that a create_srp user who is neither creator nor request manager
        cannot edit the link.

        :return:
        :rtype:
        """

        user = AuthUtils.create_member(username="Other SRP Creator")
        AuthUtils.add_main_character_2(
            user=user,
            name="Other SRP Creator",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        user = AuthUtils.add_permissions_to_user_by_name(
            perms=["aasrp.basic_access", "aasrp.create_srp"],
            user=user,
            disconnect_signals=True,
        )
        self.client.force_login(user)

        response = self.client.get(
            reverse("aasrp:edit_srp_link", args=[self.srp_link.srp_code])
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))

    def test_srp_link_edit_invalid_code_redirects(self):
        """
        Test that an invalid SRP code redirects with an error.

        :return:
        :rtype:
        """

        response = self.client.get(reverse("aasrp:edit_srp_link", args=["INVALIDCODE"]))

        self.assertRedirects(response, reverse("aasrp:srp_links"))

    def test_srp_link_edit_post_valid_aar_link(self):
        """
        Test that a valid POST updates the SRP link's AAR link.

        :return:
        :rtype:
        """

        response = self.client.post(
            reverse("aasrp:edit_srp_link", args=[self.srp_link.srp_code]),
            data={"aar_link": "https://example.com/aar"},
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))
        self.srp_link.refresh_from_db()
        self.assertEqual(self.srp_link.aar_link, "https://example.com/aar")

    def test_srp_link_edit_post_valid_debrief_link(self):
        """
        Test that a valid POST updates the SRP link's debrief link.

        :return:
        :rtype:
        """

        response = self.client.post(
            reverse("aasrp:edit_srp_link", args=[self.srp_link.srp_code]),
            data={"debrief_link": "https://example.com/debrief"},
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))
        self.srp_link.refresh_from_db()
        self.assertEqual(self.srp_link.debrief_link, "https://example.com/debrief")

    def test_srp_link_edit_post_invalid_aar_link_re_renders_form(self):
        """
        Test that an invalid POST re-renders the form with errors and does not update the SRP link's AAR link.

        :return:
        :rtype:
        """

        self.srp_link.aar_link = "https://example.com/current-aar"
        self.srp_link.save(update_fields=["aar_link"])

        response = self.client.post(
            reverse("aasrp:edit_srp_link", args=[self.srp_link.srp_code]),
            data={"aar_link": "x" * 255},
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTemplateUsed(response, "aasrp/link-edit.html")
        self.assertIn("aar_link", response.context["form"].errors)
        self.srp_link.refresh_from_db()
        self.assertEqual(self.srp_link.aar_link, "https://example.com/current-aar")

    def test_srp_link_edit_post_invalid_debrief_link_re_renders_form(self):
        """
        Test that an invalid POST re-renders the form with errors and does not update the SRP link's debrief link.

        :return:
        :rtype:
        """

        self.srp_link.debrief_link = "https://example.com/current-debrief"
        self.srp_link.save(update_fields=["debrief_link"])

        response = self.client.post(
            reverse("aasrp:edit_srp_link", args=[self.srp_link.srp_code]),
            data={"debrief_link": "x" * 255},
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTemplateUsed(response, "aasrp/link-edit.html")
        self.assertIn("debrief_link", response.context["form"].errors)
        self.srp_link.refresh_from_db()
        self.assertEqual(
            self.srp_link.debrief_link, "https://example.com/current-debrief"
        )


class TestCompleteSrpLinkView(NoSocketsTestCase):
    """
    Tests for the complete_srp_link view.
    """

    @classmethod
    def setUpTestData(cls):
        """
        Set up test data for the complete_srp_link view tests.

        :return:
        :rtype:
        """

        cls.user = AuthUtils.create_user("test_user")

        AuthUtils.add_permission_to_user_by_name("aasrp.manage_srp", cls.user)
        AuthUtils.add_main_character_2(
            cls.user, name="Test Character", character_id=random_id()
        )

        cls.srp_link = SrpLink.objects.create(
            srp_name="Test Fleet",
            fleet_time="2024-01-01 12:00:00",
            fleet_doctrine="Test Doctrine",
            srp_code="TESTCODE5678",
            creator=cls.user,
        )

    def setUp(self):
        """
        Set up the test client and log in the test user.

        :return:
        :rtype:
        """

        self.client = Client()
        self.client.force_login(self.user)

    def test_complete_srp_link(self):
        """
        Test that an SRP link can be marked as complete.

        :return:
        :rtype:
        """

        self.client.force_login(self.user)  # ensure user is logged in
        self.user.user_permissions.add(
            Permission.objects.get(
                codename="basic_access", content_type__app_label="aasrp"
            ),
            Permission.objects.get(
                codename="manage_srp", content_type__app_label="aasrp"
            ),
        )

        response = self.client.get(
            reverse("aasrp:complete_srp_link", args=[self.srp_link.srp_code])
        )

        self.assertRedirects(
            response,
            reverse("aasrp:srp_links"),
        )

        self.srp_link.refresh_from_db()
        self.assertEqual(self.srp_link.srp_status, SrpLink.Status.COMPLETED)

    def test_complete_srp_link_invalid_code(self):
        """
        Test that an invalid SRP code redirects with an error.

        :return:
        :rtype:
        """

        self.user.user_permissions.add(
            Permission.objects.get(
                codename="basic_access", content_type__app_label="aasrp"
            ),
            Permission.objects.get(
                codename="manage_srp", content_type__app_label="aasrp"
            ),
        )
        response = self.client.get(
            reverse("aasrp:complete_srp_link", args=["INVALID_CODE"])
        )
        self.assertRedirects(response, reverse("aasrp:srp_links"))

    def test_complete_srp_link_requires_manage_srp(self):
        """
        Test that marking an SRP link as complete requires the manage_srp permission.

        :return:
        :rtype:
        """

        user_no_perm = AuthUtils.create_user("user_no_manage")
        AuthUtils.add_permission_to_user_by_name("aasrp.basic_access", user_no_perm)
        self.client.force_login(user_no_perm)

        response = self.client.get(
            reverse("aasrp:complete_srp_link", args=[self.srp_link.srp_code])
        )

        self.assertNotEqual(response.status_code, HTTPStatus.OK)


class TestEnableDisableSrpLinkViews(NoSocketsTestCase):
    """
    Tests for the enable_srp_link and disable_srp_link views.
    """

    @classmethod
    def setUpTestData(cls):
        """
        Set up test data for the enable_srp_link and disable_srp_link view tests.

        :return:
        :rtype:
        """

        cls.user = AuthUtils.create_user("test_user")

        AuthUtils.add_permission_to_user_by_name("aasrp.manage_srp", cls.user)
        AuthUtils.add_main_character_2(
            cls.user, name="Test Character", character_id=random_id()
        )

        cls.srp_link = SrpLink.objects.create(
            srp_name="Test Fleet",
            fleet_time="2024-01-01 12:00:00",
            fleet_doctrine="Test Doctrine",
            srp_code="ENABLETEST01",
            creator=cls.user,
        )

    def setUp(self):
        """
        Set up the test client and log in the test user.

        :return:
        :rtype:
        """

        self.client = Client()
        self.client.force_login(self.user)

    def test_enable_srp_link(self):
        """
        Test that an SRP link can be enabled.

        :return:
        :rtype:
        """

        self.user.user_permissions.add(
            Permission.objects.get(
                codename="basic_access", content_type__app_label="aasrp"
            ),
            Permission.objects.get(
                codename="manage_srp", content_type__app_label="aasrp"
            ),
        )

        self.srp_link.srp_status = SrpLink.Status.CLOSED
        self.srp_link.save()

        response = self.client.get(
            reverse("aasrp:enable_srp_link", args=[self.srp_link.srp_code])
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))
        self.srp_link.refresh_from_db()
        self.assertEqual(self.srp_link.srp_status, SrpLink.Status.ACTIVE)

    def test_disable_srp_link(self):
        """
        Test that an SRP link can be disabled.

        :return:
        :rtype:
        """

        self.user.user_permissions.add(
            Permission.objects.get(
                codename="basic_access", content_type__app_label="aasrp"
            ),
            Permission.objects.get(
                codename="manage_srp", content_type__app_label="aasrp"
            ),
        )

        response = self.client.get(
            reverse("aasrp:disable_srp_link", args=[self.srp_link.srp_code])
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))
        self.srp_link.refresh_from_db()
        self.assertEqual(self.srp_link.srp_status, SrpLink.Status.CLOSED)

    def test_enable_srp_link_invalid_code(self):
        """
        Test that enabling an invalid SRP link shows an error.

        :return:
        :rtype:
        """

        self.user.user_permissions.add(
            Permission.objects.get(
                codename="basic_access", content_type__app_label="aasrp"
            ),
            Permission.objects.get(
                codename="manage_srp", content_type__app_label="aasrp"
            ),
        )

        response = self.client.get(
            reverse("aasrp:enable_srp_link", args=["INVALIDCODE"])
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))

    def test_disable_srp_link_invalid_code(self):
        """
        Test that disabling an invalid SRP link shows an error.

        :return:
        :rtype:
        """

        self.user.user_permissions.add(
            Permission.objects.get(
                codename="basic_access", content_type__app_label="aasrp"
            ),
            Permission.objects.get(
                codename="manage_srp", content_type__app_label="aasrp"
            ),
        )

        response = self.client.get(
            reverse("aasrp:disable_srp_link", args=["INVALIDCODE"])
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))


class TestDeleteSrpLinkView(NoSocketsTestCase):
    """
    Tests for the delete_srp_link view.
    """

    @classmethod
    def setUpTestData(cls):
        """
        Set up test data for the delete_srp_link view tests.

        :return:
        :rtype:
        """

        cls.user = AuthUtils.create_user("test_user")

        AuthUtils.add_permission_to_user_by_name("aasrp.manage_srp", cls.user)
        AuthUtils.add_main_character_2(
            cls.user, name="Test Character", character_id=random_id()
        )

    def setUp(self):
        """
        Set up the test client and log in the test user.

        :return:
        :rtype:
        """

        self.client = Client()
        self.client.force_login(self.user)

        self.srp_link = SrpLink.objects.create(
            srp_name="Test Fleet",
            fleet_time="2024-01-01 12:00:00",
            fleet_doctrine="Test Doctrine",
            srp_code="DELETETEST01",
            creator=self.user,
        )

    def test_delete_srp_link(self):
        """
        Test that an SRP link can be deleted.

        :return:
        :rtype:
        """

        self.user.user_permissions.add(
            Permission.objects.get(
                codename="basic_access", content_type__app_label="aasrp"
            ),
            Permission.objects.get(
                codename="manage_srp", content_type__app_label="aasrp"
            ),
        )

        response = self.client.get(
            reverse("aasrp:delete_srp_link", args=[self.srp_link.srp_code])
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))
        self.assertFalse(
            SrpLink.objects.filter(srp_code=self.srp_link.srp_code).exists()
        )

    def test_delete_srp_link_invalid_code(self):
        """
        Test that deleting an SRP link with an invalid code redirects with an error.

        :return:
        :rtype:
        """

        self.user.user_permissions.add(
            Permission.objects.get(
                codename="basic_access", content_type__app_label="aasrp"
            ),
            Permission.objects.get(
                codename="manage_srp", content_type__app_label="aasrp"
            ),
        )

        response = self.client.get(
            reverse("aasrp:delete_srp_link", args=["INVALIDCODE"])
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))

    def test_delete_srp_link_requires_manage_srp(self):
        """
        Test that deleting an SRP link requires the manage_srp permission.

        :return:
        :rtype:
        """

        user_no_perm = AuthUtils.create_user("user_no_delete")
        AuthUtils.add_permission_to_user_by_name("aasrp.basic_access", user_no_perm)
        self.client.force_login(user_no_perm)

        response = self.client.get(
            reverse("aasrp:delete_srp_link", args=[self.srp_link.srp_code])
        )

        self.assertNotEqual(response.status_code, HTTPStatus.OK)


class TestSrpLinkViewRequestsView(NoSocketsTestCase):
    """
    Tests for the srp_link_view_requests view.
    """

    @classmethod
    def setUpTestData(cls):
        """
        Set up test data for the srp_link_view_requests view tests.

        :return:
        :rtype:
        """

        cls.user = AuthUtils.create_user("test_user")

        AuthUtils.add_permission_to_user_by_name("aasrp.manage_srp", cls.user)
        AuthUtils.add_main_character_2(
            cls.user, name="Test Character", character_id=random_id()
        )

        cls.srp_link = SrpLink.objects.create(
            srp_name="Test Fleet",
            fleet_time="2024-01-01 12:00:00",
            fleet_doctrine="Test Doctrine",
            srp_code="VIEWREQTEST1",
            creator=cls.user,
        )

    def setUp(self):
        """
        Set up the test client and log in the test user.

        :return:
        :rtype:
        """

        self.client = Client()
        self.client.force_login(self.user)

    def test_view_srp_requests_renders(self):
        """
        Test that the view SRP requests view renders correctly.

        :return:
        :rtype:
        """

        response = self.client.get(
            reverse("aasrp:view_srp_requests", args=[self.srp_link.srp_code])
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTemplateUsed(response, "aasrp/view-requests.html")

    def test_view_srp_requests_context(self):
        """
        Test that the view SRP requests view context contains the expected data.

        :return:
        :rtype:
        """

        response = self.client.get(
            reverse("aasrp:view_srp_requests", args=[self.srp_link.srp_code])
        )

        self.assertIn("srp_link", response.context)
        self.assertIn("forms", response.context)
        self.assertIn("reject_request", response.context["forms"])
        self.assertIn("accept_request", response.context["forms"])
        self.assertIn("accept_rejected_request", response.context["forms"])

    def test_view_srp_requests_invalid_code_redirects(self):
        """
        Test that an invalid SRP code redirects with an error.

        :return:
        :rtype:
        """

        self.user.user_permissions.add(
            Permission.objects.get(
                codename="basic_access", content_type__app_label="aasrp"
            ),
        )

        response = self.client.get(
            reverse("aasrp:view_srp_requests", args=["INVALIDCODE"])
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))

    def test_view_srp_requests_requires_permission(self):
        """
        Test that viewing SRP requests requires the manage_srp permission.

        :return:
        :rtype:
        """

        user_no_perm = AuthUtils.create_user("user_no_viewreq")
        AuthUtils.add_permission_to_user_by_name("aasrp.basic_access", user_no_perm)
        self.client.force_login(user_no_perm)

        response = self.client.get(
            reverse("aasrp:view_srp_requests", args=[self.srp_link.srp_code])
        )

        self.assertNotEqual(response.status_code, HTTPStatus.OK)


class TestRequestSrpView(NoSocketsTestCase):
    """
    Tests for the request_srp view.
    """

    @classmethod
    def setUpTestData(cls):
        """
        Set up test data for the request_srp view tests.

        :return:
        :rtype:
        """

        cls.user = AuthUtils.create_user("test_user")

        AuthUtils.add_permission_to_user_by_name("aasrp.basic_access", cls.user)
        AuthUtils.add_main_character_2(
            cls.user, name="Test Character", character_id=random_id()
        )

        cls.srp_link = SrpLink.objects.create(
            srp_name="Test Fleet",
            fleet_time="2024-01-01 12:00:00",
            fleet_doctrine="Test Doctrine",
            srp_code="REQSRPTEST01",
            srp_status=SrpLink.Status.ACTIVE,
            creator=cls.user,
        )

        cls.closed_srp_link = SrpLink.objects.create(
            srp_name="Closed Fleet",
            fleet_time="2024-01-01 12:00:00",
            fleet_doctrine="Test Doctrine",
            srp_code="CLOSEDSRP001",
            srp_status=SrpLink.Status.CLOSED,
            creator=cls.user,
        )

    def setUp(self):
        """
        Set up the test client and log in the test user.

        :return:
        :rtype:
        """

        self.client = Client()
        self.client.force_login(self.user)

    def test_request_srp_get_renders(self):
        """
        Test that the request SRP GET view renders correctly.

        :return:
        :rtype:
        """

        response = self.client.get(
            reverse("aasrp:request_srp", args=[self.srp_link.srp_code])
        )

        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertTemplateUsed(response, "aasrp/request-srp.html")

    def test_request_srp_invalid_code_redirects(self):
        """
        Test that an invalid SRP code redirects with an error.

        :return:
        :rtype:
        """

        response = self.client.get(reverse("aasrp:request_srp", args=["INVALIDCODE"]))

        self.assertRedirects(response, reverse("aasrp:srp_links"))

    def test_request_srp_closed_link_redirects(self):
        """
        Test that trying to request an SRP for a closed link redirects with an error.

        :return:
        :rtype:
        """

        response = self.client.get(
            reverse("aasrp:request_srp", args=[self.closed_srp_link.srp_code])
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))

    def test_request_srp_requires_login(self):
        """
        Test that requesting an SRP requires the user to be logged in.

        :return:
        :rtype:
        """

        self.client.logout()

        response = self.client.get(
            reverse("aasrp:request_srp", args=[self.srp_link.srp_code])
        )

        self.assertNotEqual(response.status_code, HTTPStatus.OK)


class TestSaveSrpRequest(NoSocketsTestCase):
    """
    Tests for the _save_srp_request function.
    """

    def setUp(self):
        """
        Set up common test data for the _save_srp_request tests.

        :return:
        :rtype:
        """

        # use a real User instance so RequestComment.creator accepts it
        self.user = AuthUtils.create_user(
            username="save_srp_user", disconnect_signals=True
        )
        self.request = MagicMock(user=self.user)
        self.srp_link = MagicMock(srp_name="Test Fleet", srp_code="TESTCODE")
        self.killmail_link = "https://zkillboard.com/kill/12345678/"
        self.ship_type_id = 123
        self.ship_value = 1000000
        self.victim_id = 456
        self.additional_info = "Test additional info"

    @patch(MODULE + ".EveCharacter.objects.get_character_by_id")
    @patch(MODULE + ".ItemType.objects.get")
    @patch(MODULE + ".SrpRequest.objects.create")
    @patch(MODULE + ".RequestComment.objects.bulk_create")
    @patch(MODULE + ".SrpRequest.objects.get_insurance_for_ship_type")
    @patch(MODULE + ".Insurance.objects.bulk_create")
    def test_saves_valid_srp_request(
        self,
        mock_insurance_bulk_create,
        mock_get_insurance,
        mock_comment_bulk_create,
        mock_srp_request_create,
        mock_item_type_get,
        mock_get_character_by_id,
    ):
        """
        Test that a valid SRP request is saved correctly.

        :param mock_insurance_bulk_create:
        :type mock_insurance_bulk_create:
        :param mock_get_insurance:
        :type mock_get_insurance:
        :param mock_comment_bulk_create:
        :type mock_comment_bulk_create:
        :param mock_srp_request_create:
        :type mock_srp_request_create:
        :param mock_item_type_get:
        :type mock_item_type_get:
        :param mock_get_character_by_id:
        :type mock_get_character_by_id:
        :return:
        :rtype:
        """

        mock_character = MagicMock()
        mock_get_character_by_id.return_value = mock_character

        mock_ship = MagicMock(name="Test Ship")
        mock_item_type_get.return_value = mock_ship

        srp_request_instance = SrpRequest()
        mock_srp_request_create.return_value = srp_request_instance

        mock_insurance = MagicMock()
        mock_get_insurance.return_value.levels = [mock_insurance]

        result = _save_srp_request(
            request=self.request,
            srp_link=self.srp_link,
            killmail_link=self.killmail_link,
            ship_type_id=self.ship_type_id,
            ship_value=self.ship_value,
            victim_id=self.victim_id,
            additional_info=self.additional_info,
        )

        self.assertEqual(result, srp_request_instance)
        mock_get_character_by_id.assert_called_once_with(character_id=self.victim_id)
        mock_item_type_get.assert_called_once_with(id=self.ship_type_id)
        mock_srp_request_create.assert_called_once()
        mock_comment_bulk_create.assert_called_once()
        mock_get_insurance.assert_called_once_with(ship_type_id=self.ship_type_id)
        mock_insurance_bulk_create.assert_called_once()

    @patch(MODULE + ".EveCharacter.objects.get_character_by_id")
    def test_raises_error_for_invalid_character(self, mock_get_character_by_id):
        """
        Test that an invalid character ID raises an error.

        :param mock_get_character_by_id:
        :type mock_get_character_by_id:
        :return:
        :rtype:
        """

        mock_get_character_by_id.side_effect = EveCharacter.DoesNotExist

        with self.assertRaises(EveCharacter.DoesNotExist):
            _save_srp_request(
                request=self.request,
                srp_link=self.srp_link,
                killmail_link=self.killmail_link,
                ship_type_id=self.ship_type_id,
                ship_value=self.ship_value,
                victim_id=self.victim_id,
                additional_info=self.additional_info,
            )

    @patch(MODULE + ".ItemType.objects.get")
    def test_raises_error_for_invalid_ship_type(self, mock_item_type_get):
        """
        Test that an invalid ship type ID raises an error.

        :param mock_item_type_get:
        :type mock_item_type_get:
        :return:
        :rtype:
        """

        mock_item_type_get.side_effect = ItemType.DoesNotExist

        with self.assertRaises(ItemType.DoesNotExist):
            _save_srp_request(
                request=self.request,
                srp_link=self.srp_link,
                killmail_link=self.killmail_link,
                ship_type_id=self.ship_type_id,
                ship_value=self.ship_value,
                victim_id=self.victim_id,
                additional_info=self.additional_info,
            )


class TestRequestSrp(TestViewsBase):
    """
    Tests for the request_srp view.
    """

    def setUp(self):
        """
        Set up common test data for the request_srp view tests.

        :return:
        :rtype:
        """

        super().setUp()
        self.user = self.user_wesley_crusher
        self.client.force_login(self.user)

        self.srp_link = SrpLink.objects.create(
            srp_name="Test Fleet",
            srp_code="TESTCODE",
            srp_status=SrpLink.Status.ACTIVE,
            creator=self.user,
            fleet_time=timezone.now(),
        )
        self.url = reverse("aasrp:request_srp", args=[self.srp_link.srp_code])

    @patch("aasrp.managers.SrpRequestManager.get_killmail_id")
    @patch("aasrp.managers.SrpRequestManager.get_killmail_data")
    @patch(MODULE + "._save_srp_request")
    @patch(MODULE + ".notify_srp_team")
    def test_saves_valid_srp_request(
        self,
        mock_notify_srp_team,
        mock_save_srp_request,
        mock_get_killmail_data,
        mock_get_killmail_id,
    ):
        """
        Test that a valid SRP request is saved correctly through the request_srp view.

        :param mock_notify_srp_team:
        :type mock_notify_srp_team:
        :param mock_save_srp_request:
        :type mock_save_srp_request:
        :param mock_get_killmail_data:
        :type mock_get_killmail_data:
        :param mock_get_killmail_id:
        :type mock_get_killmail_id:
        :return:
        :rtype:
        """

        # Get or create the singleton Setting instance
        setting = Setting.get_solo()
        setting.loss_value_source = "totalValue"
        setting.save()

        mock_get_killmail_id.return_value = 12345678
        mock_get_killmail_data.return_value = {
            "victim_id": 456,
            "ship_type_id": 123,
            "ship_value": 1000000,
        }

        victim_char = EveCharacter.objects.create(
            character_id=456,
            character_name="Victim Character",
            corporation_id=789,
            corporation_name="Victim Corp",
        )
        self.user.character_ownerships.create(character=victim_char)
        self.user.profile.main_character = victim_char
        self.user.profile.save()

        mock_save_srp_request.return_value = MagicMock()

        response = self.client.post(
            self.url,
            {
                "killboard_link": "https://zkillboard.com/kill/12345678/",
                "additional_info": "Test additional info",
            },
        )

        self.assertEqual(response.status_code, HTTPStatus.FOUND)
        self.assertEqual(response.url, reverse("aasrp:srp_links"))
        # Called once during form validation. _save_srp_request is mocked in this test.
        self.assertEqual(mock_get_killmail_id.call_count, 1)
        mock_get_killmail_data.assert_called_once()
        mock_save_srp_request.assert_called_once()
        mock_notify_srp_team.assert_called_once()

    @patch("aasrp.managers.SrpRequestManager.get_killmail_id")
    @patch("aasrp.managers.SrpRequestManager.get_killmail_data")
    @patch(MODULE + "._save_srp_request")
    def test_normalizes_esi_killmail_link_before_saving(
        self, mock_save_srp_request, mock_get_killmail_data, mock_get_killmail_id
    ):
        """
        Test that an ESI killmail link is normalized to a zKillboard link before saving.

        :param mock_save_srp_request:
        :param mock_get_killmail_data:
        :param mock_get_killmail_id:
        :return:
        """

        setting = Setting.get_solo()
        setting.loss_value_source = "totalValue"
        setting.save()

        killmail_id = "12345678"
        mock_get_killmail_id.return_value = killmail_id
        mock_get_killmail_data.return_value = {
            "killmail_id": killmail_id,
            "victim_id": 456,
            "ship_type_id": 123,
            "ship_value": 1000000,
        }

        victim_char = EveCharacter.objects.create(
            character_id=456,
            character_name="Victim Character",
            corporation_id=789,
            corporation_name="Victim Corp",
        )
        self.user.character_ownerships.create(character=victim_char)

        mock_save_srp_request.return_value = MagicMock()

        response = self.client.post(
            self.url,
            {
                "killboard_link": f"https://esi.evetech.net/killmails/{killmail_id}/{'a' * 40}/",
                "additional_info": "Test additional info",
            },
        )

        self.assertEqual(response.status_code, HTTPStatus.FOUND)
        self.assertEqual(response.url, reverse("aasrp:srp_links"))
        self.assertEqual(
            mock_save_srp_request.call_args.kwargs["killmail_link"],
            f"https://zkillboard.com/kill/{killmail_id}/",
        )

    @patch(MODULE + ".SrpRequest.objects.get_killmail_id")
    @patch(MODULE + ".SrpRequest.objects.get_killmail_data")
    def test_shows_error_when_character_not_owned(
        self, mock_get_killmail_data, mock_get_killmail_id
    ):
        """
        Test that a killmail not involving the user's character shows an error message.

        :param mock_get_killmail_data:
        :type mock_get_killmail_data:
        :param mock_get_killmail_id:
        :type mock_get_killmail_id:
        :return:
        :rtype:
        """

        mock_get_killmail_id.return_value = "128743453"
        mock_get_killmail_data.return_value = {
            "victim_id": 1,
            "ship_value": "1000000",
            "ship_type_id": 99999,
        }
        form_data = {
            "killboard_link": "https://zkillboard.com/kill/128743453/",
            "additional_info": "Test additional info",
        }
        response = self.client.post(self.url, data=form_data)
        self.assertRedirects(response, reverse("aasrp:srp_links"))

    def test_redirects_for_invalid_srp_code(self):
        """
        Test that accessing the request_srp view with an invalid SRP code redirects with an error.

        :return:
        :rtype:
        """

        invalid_url = reverse("aasrp:request_srp", args=["INVALIDCODE"])

        response = self.client.get(invalid_url)

        self.assertRedirects(response, reverse("aasrp:srp_links"))

    def test_redirects_for_inactive_srp_link(self):
        """
        Test that accessing the request_srp view for an inactive SRP link redirects with an error.

        :return:
        :rtype:
        """

        self.srp_link.srp_status = SrpLink.Status.CLOSED
        self.srp_link.save()

        response = self.client.get(self.url)

        self.assertRedirects(response, reverse("aasrp:srp_links"))

    @patch(MODULE + ".SrpRequest.objects.get_killmail_id")
    def test_handles_invalid_killmail(self, mock_get_killmail_id):
        """
        Test that submitting a killmail that cannot be parsed shows form errors.

        :return:
        :rtype:
        """

        mock_get_killmail_id.side_effect = ValueError("Invalid killmail")

        response = self.client.post(
            self.url,
            {
                "killboard_link": "https://zkillboard.com/kill/12345/",
                "additional_info": "Test info",
            },
        )

        # Should re-render the form with errors, not redirect
        self.assertEqual(response.status_code, HTTPStatus.OK)
        self.assertFormError(
            response.context["form"], "killboard_link", "Invalid killmail"
        )

    @patch(MODULE + ".SrpRequest.objects.get_killmail_data")
    @patch(MODULE + ".SrpRequest.objects.get_killmail_id")
    def test_handles_invalid_killmail_in_view(
        self, mock_get_killmail_id, mock_get_killmail_data
    ):
        """
        Test that if the killmail is valid enough to get an ID but fails when fetching data, it shows an error message.

        :param mock_get_killmail_id:
        :type mock_get_killmail_id:
        :param mock_get_killmail_data:
        :type mock_get_killmail_data:
        :return:
        :rtype:
        """

        mock_get_killmail_id.return_value = "12345"
        mock_get_killmail_data.side_effect = ValueError("API error")

        response = self.client.post(
            self.url,
            {
                "killboard_link": "https://zkillboard.com/kill/12345/",
                "additional_info": "Test info",
            },
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))

    @patch(MODULE + ".SrpRequest.objects.get_killmail_data")
    @patch(MODULE + ".SrpRequest.objects.get_killmail_id")
    def test_rejects_request_for_unowned_character(
        self, mock_get_killmail_id, mock_get_killmail_data
    ):
        """
        Test that submitting a killmail for a character not owned by the user redirects with an error.

        :return:
        :rtype:
        """

        # Ensure singleton setting exists and has expected loss value source
        setting = Setting.get_solo()
        setting.loss_value_source = "totalValue"
        setting.save()

        # Mock killmail parsing and data retrieval so we don't hit the network
        mock_get_killmail_id.return_value = "12345678"
        mock_get_killmail_data.return_value = {
            "victim_id": 9999999,
            "ship_type_id": 123,
            "ship_value": 1000,
        }

        response = self.client.post(
            self.url,
            {
                "killboard_link": "https://zkillboard.com/kill/12345678/",
                "additional_info": "Test additional info",
            },
        )

        self.assertRedirects(response, reverse("aasrp:srp_links"))


class TestRequestSrpUpstreamFailures(NoSocketsTestCase):
    """
    Upstream (zKillboard/ESI) failures during SRP submission must not cause HTTP 500.
    """

    KILLMAIL_ID = 123456789
    KILLBOARD_LINK = f"https://zkillboard.com/kill/{KILLMAIL_ID}/"
    ZKILLBOARD_DATA = {
        "killmail_id": KILLMAIL_ID,
        "zkb": {"hash": "abc123", "totalValue": 1000000.0},
    }

    @classmethod
    def setUpTestData(cls):
        """
        Set up a user owning the victim character, a ship type and an active SRP link.

        :return:
        :rtype:
        """

        cls.victim_id = random_id()
        cls.user = AuthUtils.create_member(username="Upstream Victim")
        AuthUtils.add_main_character_2(
            user=cls.user,
            name="Upstream Victim",
            character_id=cls.victim_id,
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        cls.user = AuthUtils.add_permissions_to_user_by_name(
            perms=["aasrp.basic_access"], user=cls.user, disconnect_signals=True
        )
        cls.user.character_ownerships.get_or_create(
            character=EveCharacter.objects.get(character_id=cls.victim_id)
        )
        cls.ship = ItemType.objects.create(id=587, name="Rifter")
        cls.srp_link = SrpLink.objects.create(
            srp_name="Upstream Fleet",
            srp_code="UPSTREAM0001",
            srp_status=SrpLink.Status.ACTIVE,
            creator=cls.user,
            fleet_time=timezone.now(),
        )

        setting = Setting.get_solo()
        setting.loss_value_source = "totalValue"
        setting.save()

    def setUp(self):
        """
        Use a client that returns 500 responses instead of re-raising view exceptions.

        :return:
        :rtype:
        """

        self.client = Client(raise_request_exception=False)
        self.client.force_login(self.user)

        notify_patcher = patch(MODULE + ".notify_srp_team")
        notify_patcher.start()
        self.addCleanup(notify_patcher.stop)

    def _post_killmail(self):
        """
        Post a killmail to the request_srp view.

        :return:
        """

        return self.client.post(
            reverse("aasrp:request_srp", args=[self.srp_link.srp_code]),
            data={
                "killboard_link": self.KILLBOARD_LINK,
                "additional_info": "Lost it in fleet",
            },
        )

    def _assert_handled_gracefully(self, response):
        """
        Assert that the response does not return a 500 and redirects to the SRP links page.

        :param response:
        :return:
        """

        self.assertNotEqual(response.status_code, HTTPStatus.INTERNAL_SERVER_ERROR)
        self.assertRedirects(
            response, reverse("aasrp:srp_links"), fetch_redirect_response=False
        )

    @patch("aasrp.managers.requests.get")
    def test_zkillboard_connection_error_does_not_500(self, mock_requests_get):
        """
        requests.ConnectionError is not caught by get_zkillboard_data().

        :param mock_requests_get:
        :type mock_requests_get:
        :return:
        :rtype:
        """

        mock_requests_get.side_effect = requests.ConnectionError("Connection reset")

        response = self._post_killmail()

        self._assert_handled_gracefully(response)
        message = str(list(get_messages(response.wsgi_request))[0])
        self.assertIn("Please try again in an hour", message)
        self.assertNotIn("Connection reset", message)

    @patch("aasrp.managers.esi")
    @patch("aasrp.managers.SrpRequestManager.get_zkillboard_data")
    def test_esi_killmail_client_error_does_not_500(self, mock_zkb, mock_esi):
        """
        ESIHandler returns None on HTTPClientError and get_killmail_data() dereferences it.

        :param mock_zkb:
        :type mock_zkb:
        :param mock_esi:
        :type mock_esi:
        :return:
        :rtype:
        """

        mock_zkb.return_value = {
            **self.ZKILLBOARD_DATA,
            "victim": {
                "character_id": self.victim_id,
                "ship_type_id": self.ship.id,
            },
        }

        self._assert_handled_gracefully(self._post_killmail())

    @patch("aasrp.managers.esi")
    @patch("aasrp.managers.SrpRequestManager.get_zkillboard_data")
    def test_esi_killmail_server_error_does_not_500(self, mock_zkb, mock_esi):
        """
        ESIHandler does not catch HTTPServerError (ESI 5xx).

        :param mock_zkb:
        :type mock_zkb:
        :param mock_esi:
        :type mock_esi:
        :return:
        :rtype:
        """

        mock_zkb.return_value = {
            **self.ZKILLBOARD_DATA,
            "victim": {
                "character_id": self.victim_id,
                "ship_type_id": self.ship.id,
            },
        }

        self._assert_handled_gracefully(self._post_killmail())

    @patch("aasrp.managers.esi")
    @patch("aasrp.managers.SrpRequestManager.get_zkillboard_data")
    def test_esi_error_limit_does_not_500(self, mock_zkb, mock_esi):
        """
        ESIHandler does not catch ESIErrorLimitException, which django-esi raises
        for every request while the shared ESI error limit is exhausted.

        :param mock_zkb:
        :type mock_zkb:
        :param mock_esi:
        :type mock_esi:
        :return:
        :rtype:
        """

        mock_zkb.return_value = self.ZKILLBOARD_DATA

        self._assert_handled_gracefully(self._post_killmail())

    @patch("aasrp.managers.esi")
    @patch("aasrp.managers.SrpRequestManager.get_zkillboard_data")
    def test_esi_insurance_failure_does_not_500(self, mock_zkb, mock_esi):
        """
        ESIHandler returns None for the insurance call and get_insurance_for_ship_type() iterates it.

        :param mock_zkb:
        :type mock_zkb:
        :param mock_esi:
        :type mock_esi:
        :return:
        :rtype:
        """

        mock_zkb.return_value = {
            **self.ZKILLBOARD_DATA,
            "victim": {
                "character_id": self.victim_id,
                "ship_type_id": self.ship.id,
            },
        }
        # self._mock_esi_killmail(mock_esi)
        mock_esi.client.Insurance.GetInsurancePrices.return_value.result.side_effect = (
            HTTPClientError(420, {}, None)
        )

        self._assert_handled_gracefully(self._post_killmail())

    @patch("aasrp.managers.esi")
    @patch("aasrp.managers.SrpRequestManager.get_zkillboard_data")
    def test_ship_without_insurance_entry_is_saved(self, mock_zkb, mock_esi):
        """
        Ships without an ESI insurance entry (e.g. capsules) make _save_srp_request()
        access `.levels` on None.

        :param mock_zkb:
        :type mock_zkb:
        :param mock_esi:
        :type mock_esi:
        :return:
        :rtype:
        """

        mock_zkb.return_value = {
            **self.ZKILLBOARD_DATA,
            "victim": {
                "character_id": self.victim_id,
                "ship_type_id": self.ship.id,
            },
        }
        # self._mock_esi_killmail(mock_esi)
        mock_esi.client.Insurance.GetInsurancePrices.return_value.result.return_value = [
            MagicMock(type_id=self.ship.id + 1, levels=[])
        ]

        self._assert_handled_gracefully(self._post_killmail())
        self.assertTrue(
            SrpRequest.objects.filter(killboard_link=self.KILLBOARD_LINK).exists()
        )
