"""Phase 0: fixed offline capabilities; no external execution."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone

from .planning import plan


@dataclass(frozen=True)
class Capability:
    product: str
    adapter: str = "mock"
    operation: str = "inventory"


REGISTRY = tuple(Capability(product) for product in (
    "power-apps", "power-automate", "sharepoint"
))


def execute(operation: str, product: str, environment: str = "mock") -> dict:
    if operation == "plan" and environment == "mock":
        return plan(product)
    capability = next((c for c in REGISTRY if c.product == product
                       and c.operation == operation), None)
    allowed = environment == "mock" and capability is not None
    # Only canonical values are logged, never arbitrary caller-supplied strings.
    audit = {
        "time": datetime.now(timezone.utc).isoformat(),
        "environment": "mock" if environment == "mock" else "denied",
        "product": capability.product if capability else "unknown",
        "operation": capability.operation if capability else "unknown",
        "decision": "allow" if allowed else "deny",
        "mode": "offline",
    }
    if not allowed:
        return {"status": "denied", "audit": audit}
    return {
        "status": "ok",
        "capability": asdict(capability),
        "data": [{"id": f"synthetic-{capability.product}-01",
                  "name": "Synthetic sample", "source": "mock"}],
        "audit": audit,
    }
