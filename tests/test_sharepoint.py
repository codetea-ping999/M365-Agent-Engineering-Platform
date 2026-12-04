import unittest
from dataclasses import replace
from unittest.mock import Mock, call

from m365_agent.sharepoint import (
    CAPABILITY, Inventory, ListMetadata, ReadError, Response, SharePointInventory, Target,
)


TARGET = Target(
    "aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa",
    "sandbox",
    "example.sharepoint.com,bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb,"
    "cccccccc-cccc-cccc-cccc-cccccccccccc",
)
LISTS_URL = f"https://graph.microsoft.com/v1.0/sites/{TARGET.site_id}/lists"
FIRST_URL = f"{LISTS_URL}?$select=id,displayName"
NEXT_URL = f"{LISTS_URL}?%24skiptoken=opaque%2Bcursor"


class SharePointInventoryTests(unittest.TestCase):
    def setUp(self):
        self.reader = Mock()
        self.adapter = SharePointInventory(TARGET, self.reader)

    def test_only_exactly_scoped_inventory_reaches_adapter(self):
        for capability, target in (
            ("graph.sharepoint.write", TARGET),
            ("pac arbitrary command", TARGET),
            (CAPABILITY, replace(TARGET, environment="production")),
            (CAPABILITY, replace(TARGET, tenant_id="other-tenant")),
            (CAPABILITY, replace(TARGET, site_id=TARGET.site_id.replace("example", "other"))),
        ):
            with self.subTest(capability=capability, target=target):
                self.assertIs(self.adapter.read(capability, target), ReadError.DENIED)
        self.reader.get.assert_not_called()

    def test_rejects_invalid_trusted_scope(self):
        for target in (
            replace(TARGET, tenant_id="bad"),
            replace(TARGET, site_id="../sites/other"),
            replace(TARGET, environment="production"),
        ):
            with self.subTest(target=target), self.assertRaises(ValueError):
                SharePointInventory(target, self.reader)

    def test_collects_pages_and_exposes_only_list_metadata(self):
        self.reader.get.side_effect = [
            Response(200, {"value": [], "@odata.nextLink": NEXT_URL}),
            Response(200, {"value": [{"id": "1", "displayName": "Synthetic", "extra": "ignored"}]}),
        ]
        result = self.adapter.read(CAPABILITY, TARGET)

        self.assertEqual(result, Inventory((ListMetadata("1", "Synthetic"),), CAPABILITY))
        self.assertEqual(self.reader.get.call_args_list, [
            call(FIRST_URL, tenant_id=TARGET.tenant_id, timeout=10.0),
            call(NEXT_URL, tenant_id=TARGET.tenant_id, timeout=10.0),
        ])

    def test_does_not_follow_out_of_scope_continuation(self):
        for link in (
            NEXT_URL.replace("graph.microsoft.com", "other.example"),
            NEXT_URL.replace("graph.microsoft.com", "user@graph.microsoft.com"),
            NEXT_URL.replace("https:", "http:"),
            NEXT_URL.replace("example.sharepoint.com", "other.sharepoint.com"),
            NEXT_URL.replace("/lists?", "/lists/list/items?"),
            f"{NEXT_URL}&$expand=items",
            f"{NEXT_URL}&$select=id&$select=id,displayName",
            f"{NEXT_URL}#",
            None,
        ):
            with self.subTest(link=link):
                self.reader.get.reset_mock()
                self.reader.get.return_value = Response(200, {"value": [], "@odata.nextLink": link})
                self.assertIs(self.adapter.read(CAPABILITY, TARGET), ReadError.INVALID_RESPONSE)
                self.reader.get.assert_called_once()

    def test_does_not_return_partial_data_on_next_page_error(self):
        self.reader.get.side_effect = [
            Response(200, {
                "value": [{"id": "1", "displayName": "Synthetic"}],
                "@odata.nextLink": NEXT_URL,
            }),
            Response(200, {"value": {"private": "malformed"}}),
        ]
        self.assertIs(self.adapter.read(CAPABILITY, TARGET), ReadError.INVALID_RESPONSE)

    def test_stops_repeated_continuation(self):
        self.reader.get.return_value = Response(200, {"value": [], "@odata.nextLink": NEXT_URL})
        self.assertIs(self.adapter.read(CAPABILITY, TARGET), ReadError.INVALID_RESPONSE)
        self.assertEqual(self.reader.get.call_count, 2)

    def test_stops_when_distinct_continuations_exceed_page_limit(self):
        self.reader.get.side_effect = (
            Response(200, {"value": [], "@odata.nextLink": f"{NEXT_URL}{number}"})
            for number in range(51)
        )
        self.assertIs(self.adapter.read(CAPABILITY, TARGET), ReadError.PAGE_LIMIT)
        self.assertEqual(self.reader.get.call_count, 50)

    def test_maps_error_statuses_without_echoing_response(self):
        for status, expected in (
            (401, ReadError.AUTH_REQUIRED),
            (403, ReadError.DENIED),
            (429, ReadError.THROTTLED),
            (302, ReadError.UPSTREAM),
            (500, ReadError.UPSTREAM),
        ):
            with self.subTest(status=status):
                self.reader.get.return_value = Response(status, {"error": "synthetic secret"})
                result = self.adapter.read(CAPABILITY, TARGET)
                self.assertIs(result, expected)
                self.assertNotIn("synthetic secret", str(result))

    def test_maps_transport_failures_without_echoing_exception(self):
        for error, expected in (
            (TimeoutError("synthetic secret"), ReadError.TIMEOUT),
            (OSError("synthetic secret"), ReadError.UPSTREAM),
        ):
            with self.subTest(error=type(error)):
                self.reader.get.side_effect = error
                result = self.adapter.read(CAPABILITY, TARGET)
                self.assertIs(result, expected)
                self.assertNotIn("synthetic secret", str(result))
