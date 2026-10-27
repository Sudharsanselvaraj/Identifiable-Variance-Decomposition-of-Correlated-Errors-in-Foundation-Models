"""Doubles the backslash of every invalid escape sequence in non-raw string literals of scripts/make_advanced_figures_v2.py.
Python keeps an invalid escape as backslash + character, so the parsed string values are unchanged; the script asserts that
(ast.dump equal before and after) and that the file then compiles with warnings as errors."""
import ast, io, re, sys, tokenize, warnings
from pathlib import Path

p = Path(__file__).resolve().parents[2] / "scripts" / "make_advanced_figures_v2.py"
src = p.read_text()
warnings.simplefilter("ignore")
before = ast.dump(ast.parse(src))
lines = src.splitlines(keepends=True)
starts = [0]
for l in lines:
    starts.append(starts[-1] + len(l))
VALID = set("\n\\'\"abfnrtv01234567xNuU")
edits = []
for t in tokenize.generate_tokens(io.StringIO(src).readline):
    if t.type == tokenize.STRING and not re.match(r"(?i)^[a-z]*r[a-z]*['\"]", t.string):
        new = re.sub(r"\\(.)", lambda m: m.group(0) if m.group(1) in VALID else "\\\\" + m.group(1), t.string, flags=re.S)
        if new != t.string:
            a = starts[t.start[0] - 1] + t.start[1]
            b = starts[t.end[0] - 1] + t.end[1]
            edits.append((a, b, new))
for a, b, new in sorted(edits, reverse=True):
    src = src[:a] + new + src[b:]
after = ast.dump(ast.parse(src))
assert before == after, "string values changed"
warnings.simplefilter("error")
compile(src, str(p), "exec")
p.write_text(src)
print("fixed string literals:", len(edits), "| parsed constants identical | compiles with -W error")
