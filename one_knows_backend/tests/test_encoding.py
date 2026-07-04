import ast
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SKIP_DIRS = {".git", ".idea", ".venv", "venv", "node_modules", "__pycache__", "dist"}
TEXT_SUFFIXES = {
    ".bat",
    ".css",
    ".html",
    ".js",
    ".json",
    ".md",
    ".py",
    ".sh",
    ".toml",
    ".txt",
    ".vue",
    ".yaml",
    ".yml",
}
TEXT_NAMES = {".gitignore", ".python-version", "Dockerfile"}
BAD_CODEPOINTS = [
    0x9225,
    0x9983,
    0x93C2,
    0x9422,
    0x951B,
    0x922B,
    0xFFFD,
]
BAD_SEQUENCES = [
    "\u0432\u0402",
    "\u0436\u2013",
    "\u0437\u201d",
    "\u043f\u0458",
    "\u0440\u045f",
]


def iter_text_files():
    for path in ROOT.rglob("*"):
        if not path.is_file():
            continue
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix in TEXT_SUFFIXES or path.name in TEXT_NAMES:
            yield path


def test_text_files_are_utf8_without_bom_or_mojibake():
    bad_chars = [chr(codepoint) for codepoint in BAD_CODEPOINTS]

    for path in iter_text_files():
        data = path.read_bytes()
        assert not data.startswith(b"\xef\xbb\xbf"), f"{path} has UTF-8 BOM"

        text = data.decode("utf-8")
        for char in bad_chars:
            assert char not in text, f"{path} contains mojibake codepoint U+{ord(char):04X}"
        for sequence in BAD_SEQUENCES:
            assert sequence not in text, f"{path} contains mojibake sequence"


def test_tracked_python_files_parse():
    files = subprocess.check_output(
        ["git", "ls-files", "*.py"],
        cwd=ROOT,
        text=True,
    ).splitlines()

    failures = []
    for file in files:
        path = ROOT / file
        try:
            ast.parse(path.read_text(encoding="utf-8"), filename=file)
        except SyntaxError as exc:
            failures.append(f"{file}:{exc.lineno}:{exc.offset}: {exc.msg}")

    assert failures == []


def test_backend_python_files_are_ascii():
    files = subprocess.check_output(
        ["git", "ls-files", "*.py"],
        cwd=ROOT,
        text=True,
    ).splitlines()
    files = [file for file in files if file.startswith("one_knows_backend/")]

    failures = []
    for file in files:
        path = ROOT / file
        text = path.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), start=1):
            if any(ord(char) > 127 for char in line):
                failures.append(f"{file}:{lineno}")
                break

    assert failures == []
