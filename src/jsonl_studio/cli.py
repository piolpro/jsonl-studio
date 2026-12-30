import argparse
import json
import sys
from .core import dedupe, deterministic_sample, project, read_valid_rows, stats, write_rows


def main(argv=None):
    parser = argparse.ArgumentParser(prog="jsonl-studio")
    sub = parser.add_subparsers(dest="command", required=True)
    st = sub.add_parser("stats")
    st.add_argument("path")
    de = sub.add_parser("dedupe")
    de.add_argument("path")
    de.add_argument("--keys", nargs="*")
    de.add_argument("--output", required=True)
    sample = sub.add_parser("sample")
    sample.add_argument("path")
    sample.add_argument("--count", type=int, required=True)
    sample.add_argument("--seed", type=int, default=0)
    sample.add_argument("--output", required=True)
    proj = sub.add_parser("project")
    proj.add_argument("path")
    proj.add_argument("--keys", nargs="+", required=True)
    proj.add_argument("--output", required=True)
    for transform in (de, sample, proj):
        transform.add_argument("--strict", action="store_true",
                               help="Reject malformed JSON lines without writing the output file")
    args = parser.parse_args(argv)
    if args.command == "sample" and args.count < 0:
        sample.error("--count must be non-negative")
    if args.command == "stats":
        print(json.dumps(stats(args.path), indent=2))
        return 0
    rows, errors = read_valid_rows(args.path)
    if args.strict and errors:
        print(json.dumps({"invalid_rows": len(errors), "errors": errors}), file=sys.stderr)
        return 1
    if args.command == "dedupe":
        output, duplicates = dedupe(rows, args.keys)
        write_rows(output, args.output)
        print(json.dumps({"rows": len(output), "duplicates_removed": duplicates, "invalid_rows": len(errors)}))
    elif args.command == "sample":
        output = deterministic_sample(rows, args.count, args.seed)
        write_rows(output, args.output)
        print(json.dumps({"rows": len(output), "seed": args.seed, "invalid_rows": len(errors)}))
    else:
        output = [project(row, args.keys) for row in rows]
        write_rows(output, args.output)
        print(json.dumps({"rows": len(output), "keys": args.keys, "invalid_rows": len(errors)}))
    return 0

if __name__ == "__main__":
    sys.exit(main())
