"""Local render entry. Prints one JSON object to stdout."""

import argparse
import json
import sys
from pathlib import Path

from shorts_worker.render import render_short


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    try:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        result = render_short(spec, Path(args.out))
    except Exception as exc:
        print(json.dumps({"ok": False, "error": str(exc), "tools": ["ffmpeg", "espeak-ng"]}))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
