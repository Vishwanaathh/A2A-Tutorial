"""Turn the Markdown lessons into PDFs.

    pip install -r requirements-docs.txt
    python tools/build_pdfs.py

Printing is done by Chrome, Edge or Chromium. Set BROWSER to its path if it is not found.
"""

import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
OUTPUT = DOCS / "pdf"

STYLE = """
@page { size: A4; margin: 18mm; }
body { font: 11pt/1.5 "Segoe UI", Arial, sans-serif; color: #1c2330; }
h1 { font-size: 20pt; border-bottom: 3px solid #0f766e; padding-bottom: 6px; }
h2 { font-size: 14pt; margin-top: 20px; }
h1, h2 { break-after: avoid; }
pre { background: #f4f5f7; padding: 10px; border-radius: 6px; font-size: 9pt; white-space: pre-wrap; }
code { font-family: Consolas, monospace; }
pre, table { break-inside: avoid; }
table { border-collapse: collapse; width: 100%; }
td, th { border: 1px solid #d5d9e0; padding: 5px 8px; text-align: left; vertical-align: top; }
section + section { break-before: page; }
"""


def find_browser() -> str:
    candidates = [os.getenv("BROWSER"), *(shutil.which(n) for n in ("chrome", "msedge", "chromium", "google-chrome"))]
    for base in (os.getenv("PROGRAMFILES"), os.getenv("PROGRAMFILES(X86)")):
        if base:
            candidates += [f"{base}/Google/Chrome/Application/chrome.exe", f"{base}/Microsoft/Edge/Application/msedge.exe"]
    candidates.append("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    for path in candidates:
        if path and Path(path).exists():
            return path
    sys.exit("No Chrome, Edge or Chromium found. Set the BROWSER environment variable.")


def to_html(source: Path) -> str:
    text = source.read_text(encoding="utf-8")
    text = re.sub(r"\]\((?!http)[^)]*\)", "](#)", text)  # no links to files on this computer
    return markdown.markdown(text, extensions=["tables", "fenced_code"])


def print_pdf(browser: str, title: str, sections: list[str], target: Path, folder: Path):
    page = folder / "page.html"
    body = "".join(f"<section>{section}</section>" for section in sections)
    page.write_text(
        f'<!doctype html><meta charset="utf-8"><title>{title}</title><style>{STYLE}</style>{body}',
        encoding="utf-8",
    )
    subprocess.run(
        [browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
         f"--user-data-dir={folder / 'profile'}", f"--print-to-pdf={target}", page.as_uri()],
        check=True, capture_output=True, timeout=120,
    )
    print("wrote", target.relative_to(ROOT))


def main():
    browser = find_browser()
    OUTPUT.mkdir(exist_ok=True)
    lessons = sorted(DOCS.glob("*.md"))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporary:
        folder = Path(temporary)
        for lesson in lessons:
            title = lesson.read_text(encoding="utf-8").splitlines()[0].lstrip("# ")
            print_pdf(browser, title, [to_html(lesson)], OUTPUT / f"{lesson.stem}.pdf", folder)
        everything = [to_html(path) for path in [*lessons, ROOT / "FILES.md"]]
        print_pdf(browser, "A2A Tutorial Handbook", everything, OUTPUT / "a2a-tutorial-handbook.pdf", folder)


if __name__ == "__main__":
    main()
