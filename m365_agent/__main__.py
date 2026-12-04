import argparse
import json

from .core import execute
from .doctor import diagnose


def main() -> int:
    parser = argparse.ArgumentParser(description="Offline M365 agent demo")
    parser.add_argument("operation")
    parser.add_argument("product", nargs="?")
    parser.add_argument("--environment", default="mock")
    args = parser.parse_args()
    if args.operation == "doctor":
        if args.product is not None or args.environment != "mock":
            parser.error("doctor takes no product or environment")
        result = diagnose()
    else:
        if args.product is None:
            parser.error("product is required")
        result = execute(args.operation, args.product, args.environment)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "ok" else 2


if __name__ == "__main__":
    raise SystemExit(main())
