"""Offline command contract; this module does not launch PAC or authenticate."""
from dataclasses import dataclass
import re

CAPABILITY = "pac.dataverse.solution_list"
_GUID = re.compile(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\Z")


@dataclass(frozen=True)
class SandboxTarget:
    tenant_id: str
    environment_id: str
    environment_type: str


class SolutionListContract:
    def __init__(self, approved: SandboxTarget):
        if (approved.environment_type != "sandbox"
                or not _GUID.fullmatch(approved.tenant_id)
                or not _GUID.fullmatch(approved.environment_id)):
            raise ValueError("Invalid sandbox target")
        self._approved = approved

    def arguments(self, capability: str, requested: SandboxTarget) -> tuple[str, ...] | None:
        if capability != CAPABILITY or requested != self._approved:
            return None
        return ("solution", "list", "--environment", self._approved.environment_id, "--json")
