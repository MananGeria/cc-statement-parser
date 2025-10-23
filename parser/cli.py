import argparse
import json
import os
from .issuer_parsers import parse_file


def parse_folder(input_dir: str, output_dir: str):
    os.makedirs(output_dir, exist_ok=True)
    for root, _, files in os.walk(input_dir):
        for f in files:
            if f.lower().endswith(".pdf"):
                path = os.path.join(root, f)
                print(f"Parsing {path}...")
                try:
                    out = parse_file(path)
                    out_path = os.path.join(output_dir, f"{os.path.splitext(f)[0]}.json")
                    with open(out_path, "w", encoding="utf-8") as fh:
                        json.dump(out, fh, indent=2)
                    print(f"Saved {out_path}")
                except Exception as e:
                    print(f"Failed to parse {path}: {e}")


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd")
    p = sub.add_parser("parse")
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    args = parser.parse_args()
    if args.cmd == "parse":
        parse_folder(args.input, args.output)


if __name__ == "__main__":
    main()
