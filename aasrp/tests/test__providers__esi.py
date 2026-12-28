"""
Test user agent header for ESI requests
"""

# Standard Library
from http import HTTPStatus
from unittest.mock import MagicMock, patch

# Third Party
import httpx2
from aiopenapi3 import ContentTypeError, RequestError

# Django
from django.conf import settings

# Django ESI
from esi import __url__ as esi_url
from esi import __version__ as esi_version
from esi.exceptions import (
    ESIBucketLimitException,
    ESIErrorLimitException,
    HTTPClientError,
    HTTPNotModified,
    HTTPServerError,
)
from esi.openapi_clients import ESIClientProvider
from esi.tests.test_openapi import SPEC_PATH

# Alliance Auth
from allianceauth.utils.testing import NoSocketsTestCase

# AA SRP
from aasrp import (
    __app_name_useragent__,
    __esi_compatibility_date__,
    __github_url__,
    __version__,
)
from aasrp.providers.esi import ESIHandler


class TestESIHandlerResult(NoSocketsTestCase):
    """
    Test the ESIHandler.result method.
    """

    def test_returns_result_when_operation_succeeds(self):
        """
        Test returning an ESIHandler result.

        :return:
        :rtype:
        """

        operation = MagicMock()
        operation.operation = MagicMock(operationId="GetSomething")
        operation.result.return_value = {"data": 1}

        result = ESIHandler.result(
            operation=operation,
            use_etag=True,
            return_response=False,
            force_refresh=False,
            use_cache=True,
        )

        self.assertEqual(result, {"data": 1})
        operation.result.assert_called_once_with(
            use_etag=True, return_response=False, force_refresh=False, use_cache=True
        )

    def test_returns_result_and_response_when_return_response_true(self):
        """
        Test returning an ESIHandler result along with the response when `return_response` is set to `True`.

        :return:
        :rtype:
        """

        operation = MagicMock()
        operation.operation = MagicMock(operationId="GetSomething")
        response_obj = MagicMock()
        operation.result.return_value = ([1, 2, 3], response_obj)

        result = ESIHandler.result(
            operation=operation,
            use_etag=False,
            return_response=True,
            force_refresh=True,
            use_cache=False,
        )

        self.assertIsInstance(result, tuple)
        self.assertEqual(result[0], [1, 2, 3])
        self.assertIs(result[1], response_obj)
        operation.result.assert_called_once_with(
            use_etag=False, return_response=True, force_refresh=True, use_cache=False
        )

    def test_returns_none_on_http_not_modified(self):
        """
        Test returns `None` on HTTP Not Modified.

        :return:
        :rtype:
        """

        operation = MagicMock()
        operation.operation = MagicMock(operationId="GetSomething")
        # HTTPNotModified requires status_code and headers
        operation.result.side_effect = HTTPNotModified(HTTPStatus.NOT_MODIFIED, {})

        result = ESIHandler.result(operation=operation, return_response=False)

        self.assertIsNone(result)

    def test_returns_none_tuple_on_http_not_modified_when_return_response_true(self):
        """
        Test returns `None` on HTTP Not Modified when `return_response` is set to `True`.

        :return:
        :rtype:
        """

        operation = MagicMock()
        operation.operation = MagicMock(operationId="GetSomething")
        # HTTPNotModified requires status_code and headers
        operation.result.side_effect = HTTPNotModified(HTTPStatus.NOT_MODIFIED, {})

        result = ESIHandler.result(operation=operation, return_response=True)

        self.assertEqual(result, (None, None))

    def test_returns_none_on_content_type_error(self):
        """
        Test returns `None` on content type error.

        :return:
        :rtype:
        """

        operation = MagicMock()
        operation.operation = MagicMock(operationId="GetSomething")
        # ContentTypeError requires operation, content_type, message and response
        operation.result.side_effect = ContentTypeError(
            None, "application/json", "invalid", None
        )

        result = ESIHandler.result(operation=operation)

        self.assertIsNone(result)

    def test_returns_none_on_client_or_request_error(self):
        """
        Test returns `None` on client or request error.

        :return:
        :rtype:
        """

        # HTTPClientError requires status_code, headers and data; construct with dummy values
        client_exc = HTTPClientError(HTTPStatus.INTERNAL_SERVER_ERROR, {}, None)
        # RequestError requires operation, request, data and parameters
        request_exc = RequestError(None, None, None, None)

        for exc in (client_exc, request_exc):
            operation = MagicMock()
            operation.operation = MagicMock(operationId="GetSomething")
            operation.result.side_effect = exc

            result = ESIHandler.result(operation=operation)
            self.assertIsNone(result)

    def test_returns_none_on_server_error(self):
        """
        Test returns `None` on ESI 5xx errors.

        :return:
        :rtype:
        """

        operation = MagicMock()
        operation.operation = MagicMock(operationId="GetSomething")
        operation.result.side_effect = HTTPServerError(HTTPStatus.BAD_GATEWAY, {}, None)

        result = ESIHandler.result(operation=operation)

        self.assertIsNone(result)

    def test_returns_none_on_rate_limit(self):
        """
        Test returns `None` when django-esi refuses to send a request due to rate limiting.

        :return:
        :rtype:
        """

        for exc in (
            ESIErrorLimitException(reset=60),
            ESIBucketLimitException(bucket=MagicMock(), reset=60),
        ):
            operation = MagicMock()
            operation.operation = MagicMock(operationId="GetSomething")
            operation.result.side_effect = exc

            result = ESIHandler.result(operation=operation)
            self.assertIsNone(result)

    def test_passes_extra_kwargs_to_operation_result(self):
        """
        Test passes extra kwargs to operation result.

        :return:
        :rtype:
        """

        operation = MagicMock()
        operation.operation = MagicMock(operationId="GetSomething")
        operation.result.return_value = "ok"

        result = ESIHandler.result(
            operation=operation,
            use_etag=False,
            return_response=False,
            force_refresh=True,
            use_cache=False,
            foo="bar",
        )

        self.assertEqual(result, "ok")
        operation.result.assert_called_once_with(
            use_etag=False,
            return_response=False,
            force_refresh=True,
            use_cache=False,
            foo="bar",
        )


class TestUserAgent(NoSocketsTestCase):
    """
    Test suite for verifying the `User-Agent` header in ESI requests.
    """

    @patch.object(httpx2.Client, "send")
    def test_user_agent_header(self, send: MagicMock):
        """
        Test that the `User-Agent` header is correctly set in ESI requests.

        This test verifies that the `User-Agent` header in HTTP requests made by the ESI client
        is constructed correctly based on the provided application name, version, and other metadata.

        Args:
            send (MagicMock): A mocked `httpx2.Client.send` method to intercept HTTP requests and provide a controlled response.

        Assertions:
            - The `User-Agent` header in the HTTP request matches the expected format.
            - The `players` field in the response JSON is correctly parsed and matches the expected value.
        """

        # Initialize the ESI client provider with test-specific metadata
        esi = ESIClientProvider(
            ua_appname=__app_name_useragent__,  # Application name for the User-Agent header
            ua_url=__github_url__,  # Application URL for the User-Agent header
            ua_version=__version__,  # Application version for the User-Agent header
            compatibility_date=__esi_compatibility_date__,  # Compatibility date for the ESI spec
            spec_file=SPEC_PATH,  # Path to the OpenAPI specification file
            operations=["GetStatus"],
        )

        # Mock the HTTP response returned by the `send` method
        send.return_value = httpx2.Response(
            status_code=HTTPStatus.OK,  # HTTP status code for the response
            json={  # Mocked JSON response body
                "players": 1234,
                "server_version": "1234",
                "start_time": "2029-09-19T11:02:08Z",
            },
            request=httpx2.Request(method="GET", url="test"),  # Mocked HTTP request
        )

        # Perform the ESI client request and retrieve the status
        status = esi.client.Status.GetStatus().result()

        # Retrieve the arguments passed to the mocked `send` method
        call_args, call_kwargs = send.call_args

        # Assert that the `User-Agent` header matches the expected format
        self.assertEqual(
            first=call_args[0].headers["user-agent"],
            second=(
                f"AaSrp/{__version__} "
                f"({settings.ESI_USER_CONTACT_EMAIL}; +{__github_url__}) "
                f"DjangoEsi/{esi_version} (+{esi_url})"
            ),
        )

        # Assert that the `players` field in the response matches the expected value
        self.assertEqual(first=status.players, second=1234)
