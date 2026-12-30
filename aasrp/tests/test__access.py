"""
Testing access to AA-SRP
"""

# Standard Library
from http import HTTPStatus

# Third Party
from faker import Faker

# Django
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import get_random_string

# Alliance Auth
from allianceauth.groupmanagement.models import Group
from allianceauth.tests.auth_utils import AuthUtils
from allianceauth.utils.testing import NoSocketsTestCase

# AA SRP
from aasrp.models import SrpLink
from aasrp.tests.fixtures.randomise import random_id

fake = Faker()


class TestAccess(NoSocketsTestCase):
    """
    Testing access to various views
    """

    def setUp(self) -> None:
        """
        Set up groups and users
        """

        self.group = Group.objects.create(name="Enterprise Crew")

        # User without access
        self.user_without_access = AuthUtils.create_member(username="Wesley Crusher")
        AuthUtils.add_main_character_2(
            user=self.user_without_access,
            name="Wesley Crusher",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )

        # User with basic_access
        self.user_with_basic_access = AuthUtils.create_member(username="Miles O'Brian")
        AuthUtils.add_main_character_2(
            user=self.user_with_basic_access,
            name="Miles O'Brian",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        self.user_with_basic_access = AuthUtils.add_permissions_to_user_by_name(
            perms=["aasrp.basic_access"],
            user=self.user_with_basic_access,
            disconnect_signals=True,
        )

        # User with create_srp
        self.user_with_create_srp = AuthUtils.create_member(username="Worf")
        AuthUtils.add_main_character_2(
            user=self.user_with_create_srp,
            name="Worf",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        self.user_with_create_srp = AuthUtils.add_permissions_to_user_by_name(
            perms=["aasrp.basic_access", "aasrp.create_srp"],
            user=self.user_with_create_srp,
            disconnect_signals=True,
        )

        # User with manage_srp_requests
        self.user_with_manage_srp_requests = AuthUtils.create_member(
            username="James T. Kirk"
        )
        AuthUtils.add_main_character_2(
            user=self.user_with_manage_srp_requests,
            name="James T. Kirk",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        self.user_with_manage_srp_requests = AuthUtils.add_permissions_to_user_by_name(
            perms=["aasrp.basic_access", "aasrp.manage_srp_requests"],
            user=self.user_with_manage_srp_requests,
            disconnect_signals=True,
        )

        # User with manage_srp
        self.user_with_manage_srp = AuthUtils.create_member(username="Jean Luc Picard")
        AuthUtils.add_main_character_2(
            user=self.user_with_manage_srp,
            name="Jean Luc Picard",
            character_id=random_id(),
            corp_id=2001,
            corp_name="Starfleet Command",
            corp_ticker="SFC",
            alliance_id=3001,
            alliance_name="United Federation of Planets",
        )
        self.user_with_manage_srp = AuthUtils.add_permissions_to_user_by_name(
            perms=["aasrp.basic_access", "aasrp.manage_srp"],
            user=self.user_with_manage_srp,
            disconnect_signals=True,
        )

        self.defaul_srp_link = SrpLink(
            srp_name="Foobar",
            fleet_time=timezone.now(),
            fleet_doctrine="Ships",
            aar_link="",
            debrief_link="",
            srp_code=get_random_string(length=16),
            creator=self.user_with_create_srp,
        )
        self.defaul_srp_link.save()

    def test_should_show_dashboard(self):
        """
        Test that a user with basic_access can see the srp module

        :return:
        :rtype:
        """

        # given
        self.client.force_login(self.user_with_basic_access)

        # when
        res = self.client.get(path=reverse("aasrp:srp_links"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)

    def test_should_not_show_dashboard(self):
        """
        Test that a user without basic_access can't see the srp module

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_without_access)

        # when
        res = self.client.get(path=reverse("aasrp:srp_links"))

        # then
        self.assertNotEqual(first=res.status_code, second=HTTPStatus.OK)
        self.assertEqual(first=res.status_code, second=HTTPStatus.FOUND)

    def test_should_show_dashboard_with_all_srp_links(self):
        """
        Test that a user with manage_srp can see all srp links

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_with_manage_srp)

        # when
        res = self.client.get(path=reverse("aasrp:srp_links_all"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)

    def test_should_not_show_dashboard_with_all_srp_links(self):
        """
        Test that a user without manage_srp can't see all srp links

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_with_basic_access)

        # when
        res = self.client.get(path=reverse("aasrp:srp_links_all"))

        # then
        self.assertNotEqual(first=res.status_code, second=HTTPStatus.OK)
        self.assertEqual(first=res.status_code, second=HTTPStatus.FOUND)

    def test_basic_user_cannot_access_all_links_data(self):
        """
        Test that a user with basic_access cannot access the all links data endpoint

        :return:
        """

        self.client.force_login(user=self.user_with_basic_access)

        response = self.client.get(
            path=reverse("aasrp:ajax_dashboard_srp_links_all_data"),
            data={"draw": 1, "start": 0, "length": 10},
        )

        self.assertEqual(response.status_code, HTTPStatus.FORBIDDEN)

    def test_srp_link_add_with_create_srp_permission(self):
        """
        Test if a user with create_srp permission can create an SRP link

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_with_create_srp)

        # when
        res = self.client.get(path=reverse("aasrp:add_srp_link"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)

    def test_srp_link_add_with_manage_srp_permission(self):
        """
        Test if a user with manage_srp permission can create an SRP link

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_with_manage_srp)

        # when
        res = self.client.get(path=reverse("aasrp:add_srp_link"))

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)

    def test_srp_link_add_without_appropriate_permission(self):
        """
        Test that a user with basic_access permission cannot create an SRP link

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_with_basic_access)

        # when
        res = self.client.get(path=reverse("aasrp:add_srp_link"))

        # then
        self.assertNotEqual(first=res.status_code, second=HTTPStatus.OK)
        self.assertEqual(first=res.status_code, second=HTTPStatus.FOUND)

    def test_srp_link_add_without_permission(self):
        """
        Test that a user without permissions canot create an SRP link

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_without_access)

        # when
        res = self.client.get(path=reverse("aasrp:add_srp_link"))

        # then
        self.assertNotEqual(first=res.status_code, second=HTTPStatus.OK)
        self.assertEqual(first=res.status_code, second=HTTPStatus.FOUND)

    def test_srp_link_edit_with_create_srp_permission(self):
        """
        Test if a user with create_srp permission can edit an SRP link

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_with_create_srp)

        # when
        res = self.client.get(
            path=reverse(
                viewname="aasrp:edit_srp_link", args=[self.defaul_srp_link.srp_code]
            )
        )

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)

    def test_srp_link_edit_with_manage_srp_permission(self):
        """
        Test if a user with manage_srp permission can edit an SRP link

        :return:
        :rtype:
        """

        # given
        self.defaul_srp_link.creator = self.user_with_manage_srp
        self.defaul_srp_link.save(update_fields=["creator"])
        self.client.force_login(user=self.user_with_manage_srp)

        # when
        res = self.client.get(
            path=reverse(
                viewname="aasrp:edit_srp_link", args=[self.defaul_srp_link.srp_code]
            )
        )

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)

    def test_request_srp_with_basic_access_permission(self):
        """
        Test if a user with basic_access can open the Request SRP view

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_with_basic_access)

        # when
        res = self.client.get(
            path=reverse(
                viewname="aasrp:request_srp", args=[self.defaul_srp_link.srp_code]
            )
        )

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)

    def test_request_srp_without_permission(self):
        """
        Test that a user without access cannot open the Request SRP view

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_without_access)

        # when
        res = self.client.get(
            path=reverse(
                viewname="aasrp:request_srp", args=[self.defaul_srp_link.srp_code]
            )
        )

        # then
        self.assertNotEqual(first=res.status_code, second=HTTPStatus.OK)
        self.assertEqual(first=res.status_code, second=HTTPStatus.FOUND)

    def test_srp_link_view_requests_with_manage_srp_permission(self):
        """
        Test if a user with manage_srp permission can view srp requests

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_with_manage_srp)

        # when
        res = self.client.get(
            path=reverse(
                viewname="aasrp:view_srp_requests", args=[self.defaul_srp_link.srp_code]
            )
        )

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)

    def test_srp_link_view_requests_with_manage_srp_requests_permission(self):
        """
        Test if a user with manage_srp_requests permission can view srp requests

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_with_manage_srp_requests)

        # when
        res = self.client.get(
            path=reverse(
                viewname="aasrp:view_srp_requests", args=[self.defaul_srp_link.srp_code]
            )
        )

        # then
        self.assertEqual(first=res.status_code, second=HTTPStatus.OK)

    def test_srp_link_view_requests_without_permission(self):
        """
        Test that a user with basic_access permission cannot view srp requests

        :return:
        :rtype:
        """

        # given
        self.client.force_login(user=self.user_with_basic_access)

        # when
        res = self.client.get(
            path=reverse(
                viewname="aasrp:view_srp_requests", args=[self.defaul_srp_link.srp_code]
            )
        )

        # then
        self.assertNotEqual(first=res.status_code, second=HTTPStatus.OK)
        self.assertEqual(first=res.status_code, second=HTTPStatus.FOUND)
