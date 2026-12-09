"""Run recorded pyLTBC examples using the production solver."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pyLTBC import geometric_screen, pyLTBC


def main():
    cases = json.loads((ROOT / "examples" / "cases.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", nargs="?", default="cantilever_1_load_1",
                        choices=[case["case"] for case in cases])
    parser.add_argument("--all", action="store_true", help="run all included examples")
    args = parser.parse_args()
    selected = cases if args.all else [case for case in cases if case["case"] == args.case]
    for case in selected:
        params = case["parameters"]
        screen = geometric_screen(**{key: params[key] for key in
                                     ("L", "h", "bf1", "bf2", "tf1", "tf2")})
        print(case["case"], flush=True)
        print(screen["text"], flush=True)
        result = pyLTBC(**params)
        print(result, flush=True)
        if result != case["result"]:
            raise SystemExit(f"Regression mismatch: expected {case['result']!r}")
        print("PASS\n", flush=True)


if __name__ == "__main__":
    main()
