"""Replay the Kyoto contract on the four archived observation extracts."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent

CASES = ("fluka", "phits-first", "phits-raw", "phits-feedback")
VERDICTS = (
    "requested_task", "scoring", "declarations", "record_requirements",
)


def summary(record):
    return {key: record[key]["verdict"] for key in VERDICTS}


def replay(case):
    from xcode_accept.artifact_kernel.kyoto.contract import assess

    return assess(*case["sides"], registrations=case["registrations"])


def read_examples():
    manifest = json.loads((ROOT / "MANIFEST.json").read_bytes())
    if manifest["schema"] != "mcpair-kyoto-companion/1":
        raise ValueError("unsupported companion schema")
    files = manifest["files"]
    actual = {p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file()}
    if actual != set(files) | {"MANIFEST.json"}:
        raise ValueError("companion file inventory differs")
    for name, digest in files.items():
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"companion digest differs for {name}")
    examples = json.loads((ROOT / "examples.json").read_bytes())
    if set(examples) != set(CASES):
        raise ValueError("companion example inventory differs")
    return examples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--example", choices=CASES)
    selection.add_argument("--check", action="store_true", help="verify all four expected verdicts (default)")
    parser.add_argument("--json", action="store_true", help="include full replay records")
    args = parser.parse_args()
    try:
        examples = read_examples()
        sys.path.insert(0, str(ROOT / "src"))
        reports = {}
        for name in ([args.example] if args.example else CASES):
            case = examples[name]
            sides = [json.loads((ROOT / path).read_bytes()) for path in case["side_extracts"]]
            record = replay(dict(case, sides=sides))
            verdicts = summary(record)
            if verdicts != case["expected"]:
                raise ValueError(f"{name}: replay verdicts differ")
            reports[name] = (
                dict(evidence="archived observation extract", **record, input_copies=case["input_copies"])
                if args.json else verdicts
            )
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"companion verification failed: {error}\n")
    print(json.dumps(reports, ensure_ascii=False, indent=2, allow_nan=False))
    return int(args.example is not None and verdicts["record_requirements"] != "pass")


if __name__ == "__main__":
    raise SystemExit(main())
