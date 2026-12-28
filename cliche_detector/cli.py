"""CLI entrypoint for chinese-ai-cliche-detector."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .analyzer import analyze_text, format_html_report, format_markdown_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="cliche-detector",
        description="Zero-dependency Chinese AI Cliché & Sentence-Length ECG Detector (Novel / WeChat GZH).",
    )
    parser.add_argument("-i", "--input", help="Input UTF-8 text/Markdown file path (reads stdin if omitted)")
    parser.add_argument("-s", "--scene", choices=["novel", "gzh", "all"], default="novel", help="Detection scene")
    parser.add_argument("-f", "--format", choices=["md", "html", "json"], default="md", help="Output format")
    parser.add_argument("-o", "--output", help="Write report to file instead of stdout")
    args = parser.parse_args(argv)

    if args.input:
        text = Path(args.input).read_text(encoding="utf-8")
    else:
        text = sys.stdin.read()

    if not text.strip():
        print("Error: input text is empty.", file=sys.stderr)
        return 1

    res = analyze_text(text, scene=args.scene)
    if args.format == "json":
        rendered = json.dumps(res.to_dict(), ensure_ascii=False, indent=2)
    elif args.format == "html":
        rendered = format_html_report(res)
    else:
        rendered = format_markdown_report(res)

    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8")
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
