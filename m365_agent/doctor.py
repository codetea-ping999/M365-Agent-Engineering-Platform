"""Offline readiness checks; never execute external programs or inspect credentials."""
import shutil
import sys


def diagnose() -> dict:
    python_ok = sys.version_info >= (3, 12)
    pac_found = shutil.which("pac") is not None
    return {
        "status": "not_ready",
        "mode": "offline",
        "checks": [
            {"id": "python", "status": "ok" if python_ok else "needs_python_3_12"},
            {"id": "pac_cli", "status": "detected_unverified" if pac_found else "not_found"},
            {"id": "graph_live_adapter", "status": "not_implemented"},
            {"id": "pac_live_adapter", "status": "not_implemented"},
            {"id": "tenant_authorization", "status": "not_checked"},
        ],
    }
