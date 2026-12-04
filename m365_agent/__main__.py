import argparse
import json

from .core import execute
from .planning import plan


def main() -> int:
    parser = argparse.ArgumentParser(description="Offline M365 agent demo")
    parser.add_argument("operation")
    parser.add_argument("product")
    parser.add_argument("--environment", default="mock")
    args = parser.parse_args()
    if args.operation == "plan":
        if args.environment != "mock":
            result = {"status": "denied", "reason": "計画はオフライン限定です。"}
        else:
            result = plan(args.product)
    else:
        result = execute(args.operation, args.product, args.environment)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "ok" else 2


if __name__ == "__main__":
    raise SystemExit(main())
