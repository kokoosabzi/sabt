from __future__ import annotations

import argparse
import subprocess
import tempfile
from html.parser import HTMLParser
from pathlib import Path


class InlineScriptExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self._active = False
        self._attributes: dict[str, str | None] = {}
        self._parts: list[str] = []
        self.scripts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() == "script":
            self._attributes = dict(attrs)
            self._active = "src" not in self._attributes
            self._parts = []

    def handle_data(self, data: str) -> None:
        if self._active:
            self._parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script" and self._active:
            source = "".join(self._parts).strip()
            if source:
                self.scripts.append(source)
            self._active = False
            self._parts = []


def main() -> int:
    parser = argparse.ArgumentParser(description="Syntax-check inline JavaScript in an HTML file.")
    parser.add_argument("html_file", type=Path)
    args = parser.parse_args()

    source = args.html_file.read_text(encoding="utf-8")
    extractor = InlineScriptExtractor()
    extractor.feed(source)
    if not extractor.scripts:
        parser.error(f"No inline script blocks found in {args.html_file}")

    with tempfile.TemporaryDirectory(prefix="sabt-inline-js-") as temp_dir:
        for index, script in enumerate(extractor.scripts, start=1):
            script_path = Path(temp_dir) / f"inline-{index}.js"
            script_path.write_text(script, encoding="utf-8")
            subprocess.run(["node", "--check", str(script_path)], check=True)

    print(f"Validated {len(extractor.scripts)} inline JavaScript block(s) in {args.html_file}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
