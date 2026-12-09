#!/usr/bin/env python3
"""compiler: Übersetzer für die Sprache (.lang) nach Python."""
import re
import sys
from dataclasses import dataclass


class SpracheError(Exception):
    """Fehler im Quelltext."""


@dataclass
class Tok:
    kind: str
    text: str
    start: int
    end: int


TOKEN_RE = re.compile(r"""
      (?P<ws>\s+)
    | (?P<comment>//.*|\#.*)
    | (?P<name>[^\W\d]\w*)
    | (?P<number>\d+(?:\.\d+)?)
    | (?P<op>==|!=|>=|<=|\+=|-=|\*=|/=|[^\s\w"'])
""", re.VERBOSE)

BLOCK_WORDS = {"obey": "def", "cap": "if", "mid": "elif", "lowkey": "elif", "brainwash": "while"}
STMT_WORDS = {
    "gaslight": "print({})",
    "reward": "return {}",
    "punish": "raise Exception({})",
}
EXPR_WORDS = {"rizz": "and", "ratio": "or", "nocap": "not", "twins": "==", "twin": "="}
KEYWORDS = set(BLOCK_WORDS) | set(STMT_WORDS) | set(EXPR_WORDS) | {"lowkey"}


def string_at(line: str, pos: int) -> "tuple[str, int] | None":
    """Erkennt einen String (Text!) ab pos.

    Gibt (Inhalt ohne abschließendes !, Endposition) zurück, oder None,
    wenn es sich um eine normale Klammer handelt.
    """
    chars, i = [], pos + 1
    while i < len(line):
        c = line[i]
        if c == "\\" and i + 1 < len(line) and line[i + 1] in "()\\":
            chars.append(line[i + 1])
            i += 2
            continue
        if c == "(":
            return None
        if c == ")":
            text = "".join(chars)
            if text.endswith("!"):
                return text[:-1], i + 1
            return None
        chars.append(c)
        i += 1
    return None


def starts_call(toks: list[Tok]) -> bool:
    """Ein '(' direkt nach einem Namen ist ein Funktionsaufruf."""
    return bool(toks) and toks[-1].kind == "name" and toks[-1].text not in KEYWORDS


def lex(line: str) -> list[Tok]:
    toks, pos = [], 0
    while pos < len(line):
        start = pos
        if line[pos] in "\"'":
            raise SpracheError("Anführungszeichen gibt es nicht, Strings stehen in (Klammern!)")
        if line[pos] == "(" and not starts_call(toks):
            found = string_at(line, pos)
            if found is not None:
                value, pos = found
                toks.append(Tok("string", repr(value), start, pos))
                continue
        m = TOKEN_RE.match(line, pos)
        if m is None:
            raise SpracheError(f"unbekanntes Zeichen {line[pos]!r}")
        pos = m.end()
        if m.lastgroup in ("ws", "comment"):
            continue
        toks.append(Tok(m.lastgroup, m.group(), m.start(), m.end()))
    return toks


def render(line: str, toks: list[Tok]) -> str:
    """Baut einen Token-Bereich wieder auf und übersetzt Schlüsselwörter."""
    out, prev = [], toks[0].start
    for t in toks:
        gap = line[prev:t.start]
        out.append(gap if gap.strip() == "" else " ")
        if t.kind == "name":
            out.append(EXPR_WORDS.get(t.text, t.text))
        else:
            out.append(t.text)
        prev = t.end
    return "".join(out)


def translate_line(line: str) -> str:
    toks = lex(line)
    if not toks:
        return ""
    indent = line[: len(line) - len(line.lstrip())]
    last = toks[-1]

    if last.kind == "op" and last.text == ":":
        body = toks[:-1]
        if not body:
            raise SpracheError("Doppelpunkt ohne Schlüsselwort")
        kw = body[-1]
        if kw.kind == "name" and kw.text == "lowkey" and len(body) == 1:
            return f"{indent}else:"
        if kw.kind == "name" and kw.text in BLOCK_WORDS:
            head = body[:-1]
            if not head:
                raise SpracheError(f"'{kw.text}' braucht eine Bedingung oder einen Namen davor")
            return f"{indent}{BLOCK_WORDS[kw.text]} {render(line, head)}:"
        raise SpracheError(f"unbekanntes Blockende {kw.text!r}")

    if last.kind == "name" and last.text in STMT_WORDS:
        head = toks[:-1]
        expr = render(line, head) if head else ""
        return indent + STMT_WORDS[last.text].format(expr).rstrip()

    return indent + render(line, toks)


def translate(src: str) -> str:
    out = []
    for lineno, line in enumerate(src.splitlines(), start=1):
        try:
            out.append(translate_line(line))
        except SpracheError as e:
            raise SpracheError(f"Zeile {lineno}: {e}") from None
    return "\n".join(out) + "\n"


def main() -> None:
    if len(sys.argv) not in (2, 3):
        sys.exit("Aufruf: python compiler.py datei.lang [--py]")
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        try:
            code = translate(f.read())
        except SpracheError as e:
            sys.exit(f"Fehler in {path}, {e}")
    if len(sys.argv) == 3 and sys.argv[2] == "--py":
        print(code)
        return
    exec(compile(code, path, "exec"), {"__name__": "__main__"})


if __name__ == "__main__":
    main()
