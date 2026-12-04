"""Offline contract for reading list metadata from one approved SharePoint site."""
from dataclasses import dataclass
from enum import Enum
import re
from typing import Protocol
from urllib.parse import parse_qsl, unquote, urlsplit


CAPABILITY = "graph.sharepoint.list_metadata"
GRAPH_ORIGIN = "https://graph.microsoft.com"
SELECT = "id,displayName"
_GUID = r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"
_SITE = rf"[a-z0-9][a-z0-9-]*\.sharepoint\.com,{_GUID},{_GUID}"
_MAX_PAGES = 50


@dataclass(frozen=True)
class Target:
    tenant_id: str
    environment: str
    site_id: str


@dataclass(frozen=True)
class Response:
    status: int
    body: object


class GraphReader(Protocol):
    def get(self, url: str, *, tenant_id: str, timeout: float) -> Response:
        """Read a Graph response without following redirects."""


class ReadError(str, Enum):
    DENIED = "denied"
    AUTH_REQUIRED = "auth_required"
    THROTTLED = "throttled"
    TIMEOUT = "timeout"
    UPSTREAM = "upstream"
    INVALID_RESPONSE = "invalid_response"
    PAGE_LIMIT = "page_limit"


@dataclass(frozen=True)
class ListMetadata:
    id: str
    name: str


@dataclass(frozen=True)
class Inventory:
    lists: tuple[ListMetadata, ...]
    source: str = CAPABILITY


def _is_allowed_next_link(url: str, path: str) -> bool:
    if any(ord(char) <= 32 or ord(char) == 127 for char in url) or "#" in url:
        return False
    try:
        parts = urlsplit(url)
        fields = parse_qsl(parts.query, keep_blank_values=True, strict_parsing=True,
                           max_num_fields=3)
        query = dict(fields)
    except ValueError:
        return False
    return (
        parts.scheme == "https"
        and parts.netloc == "graph.microsoft.com"
        and unquote(parts.path) == path
        and set(query) <= {"$select", "$skiptoken", "$top"}
        and query.get("$select", SELECT) == SELECT
        and bool(query.get("$skiptoken"))
        and len(fields) == len(query)
    )


class SharePointInventory:
    def __init__(self, approved: Target, reader: GraphReader):
        if (
            approved.environment != "sandbox"
            or not re.fullmatch(_GUID, approved.tenant_id)
            or not re.fullmatch(_SITE, approved.site_id)
        ):
            raise ValueError("Invalid SharePoint sandbox target")
        self._approved = approved
        self._reader = reader

    def read(self, capability: str, requested: Target) -> Inventory | ReadError:
        if capability != CAPABILITY or requested != self._approved:
            return ReadError.DENIED

        path = f"/v1.0/sites/{self._approved.site_id}/lists"
        url = f"{GRAPH_ORIGIN}{path}?$select={SELECT}"
        seen: set[str] = set()
        records: list[ListMetadata] = []

        for _ in range(_MAX_PAGES):
            if url in seen:
                return ReadError.INVALID_RESPONSE
            seen.add(url)
            try:
                response = self._reader.get(
                    url, tenant_id=self._approved.tenant_id, timeout=10.0
                )
            except TimeoutError:
                return ReadError.TIMEOUT
            except OSError:
                return ReadError.UPSTREAM

            if response.status != 200:
                return {
                    401: ReadError.AUTH_REQUIRED,
                    403: ReadError.DENIED,
                    429: ReadError.THROTTLED,
                }.get(response.status, ReadError.UPSTREAM)
            if not isinstance(response.body, dict):
                return ReadError.INVALID_RESPONSE
            values = response.body.get("value")
            if not isinstance(values, list):
                return ReadError.INVALID_RESPONSE
            for value in values:
                if not isinstance(value, dict):
                    return ReadError.INVALID_RESPONSE
                identifier, name = value.get("id"), value.get("displayName")
                if not isinstance(identifier, str) or not identifier or not isinstance(name, str):
                    return ReadError.INVALID_RESPONSE
                records.append(ListMetadata(identifier, name))
            if "@odata.nextLink" not in response.body:
                return Inventory(tuple(records))
            next_link = response.body["@odata.nextLink"]
            if not isinstance(next_link, str) or not _is_allowed_next_link(next_link, path):
                return ReadError.INVALID_RESPONSE
            url = next_link

        return ReadError.PAGE_LIMIT
