"""Copies the four programs from the PlatformIO projects into components.html (section 3.3, The code).

Run it after changing any of the firmware: double-click "Update code on site.cmd", or
    python update-code.py
It rewrites only the part of components.html between the code:start and code:end markers.
"""
import html, pathlib, sys

PROJECTS = pathlib.Path.home() / "OneDrive" / "Documents" / "PlatformIO" / "Projects"
SITE = pathlib.Path(__file__).resolve().parent
PAGE = SITE / "components.html"

PROGRAMS = [
    ("Leonardo: the controller", "leonardo-xbox/src/main.cpp"),
    ("Sender D1 mini",           "d1-servo/src/sender.cpp"),
    ("Servo board D1 mini",      "d1-servo/src/main.cpp"),
    ("Board test",               "d1-servo/src/board_test.cpp"),
]
START = "<!-- code:start (written by update-code.py; do not edit by hand) -->\n"
END = "<!-- code:end -->\n"


def main():
    page = PAGE.read_text(encoding="utf-8")
    a, b = page.find(START), page.find(END)
    if a < 0 or b < 0 or b < a:
        sys.exit("components.html has no code:start / code:end markers; nothing changed.")
    parts = []
    for label, rel in PROGRAMS:
        src = PROJECTS / rel
        if not src.is_file():
            sys.exit(f"Missing: {src}\nNothing changed.")
        text = src.read_text(encoding="utf-8")
        lines = text.count("\n") + (0 if text.endswith("\n") else 1)
        parts.append(
            f'<details><summary>{label} <span class="meta">{rel} · {lines} lines</span></summary>'
            f'<pre><code>{html.escape(text.rstrip())}\n</code></pre></details>\n')
        print(f"{rel}: {lines} lines")
    new = page[:a + len(START)] + "".join(parts) + page[b:]
    PAGE.write_text(new, encoding="utf-8")
    print("components.html updated.")

if __name__ == "__main__":
    main()
