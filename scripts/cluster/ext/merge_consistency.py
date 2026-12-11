"""Concatenate pregeneration parts after checking complete, unique global indices."""

import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parts", nargs="+", type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--num_samples", required=True, type=int, help="expected number of eligible indices")
    args = parser.parse_args(argv)
    if args.num_samples < 0 or args.out.resolve() in {part.resolve() for part in args.parts}:
        parser.error("expected a nonnegative count and an output distinct from every input part")

    seen = set()
    with TemporaryDirectory(dir=args.out.parent) as tmp:
        staged = Path(tmp) / "merged.jsonl"
        with staged.open("w", encoding="utf-8") as merged:
            for part in args.parts:
                with part.open(encoding="utf-8") as source:
                    for line_no, line in enumerate(source, 1):
                        if not line.strip():
                            continue
                        row = json.loads(line)
                        idx = row.get("index") if isinstance(row, dict) else None
                        if type(idx) is not int or not 0 <= idx < args.num_samples or idx in seen:
                            parser.error(f"{part} line {line_no} has a duplicate or invalid index")
                        seen.add(idx)
                        merged.write(line.rstrip("\n") + "\n")
        if len(seen) != args.num_samples:
            parser.error(f"expected {args.num_samples} indices, found {len(seen)}")
        staged.replace(args.out)
    print(len(seen))


if __name__ == "__main__":
    main()
