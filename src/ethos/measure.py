"""Measure source consistently for per-file and aggregate budgets.

Count physical lines occupied by meaningful tokens, including literal data.
Exclude comments, whitespace and documentation: in Python, standalone string
expressions (including docstrings), without removing other code on those lines;
in every other language, what its Pygments lexer types as a comment or
documentation, except directives, attributes and shebangs. Invalid Python has no
measurement. Formatting remains a separate native-tool obligation.

Python also has a layout-invariant count: the code tokens that remain once comments, line
structure, standalone string expressions, statement semicolons and a comma directly before a
closing bracket are removed. A reformat that keeps the syntax tree cannot move it.
"""

import ast
import io
import tokenize
from functools import lru_cache

from pygments.lexers import get_lexer_by_name
from pygments.token import Comment
from pygments.token import String
from pygments.token import Whitespace

_CODE_COMMENTS = (Comment.Preproc, Comment.PreprocFile, Comment.Hashbang)
_LAYOUT = frozenset(
    {
        tokenize.COMMENT,
        tokenize.NL,
        tokenize.NEWLINE,
        tokenize.INDENT,
        tokenize.DEDENT,
        tokenize.ENDMARKER,
        tokenize.ENCODING,
    }
)
_CLOSERS = frozenset({")", "]", "}"})
type _Position = tuple[int, int]


def _string_expressions(source: str, tree: ast.AST) -> list[tuple[_Position, _Position]]:
    """The tokenize start and end of every standalone string expression, in source order.

    The tree counts columns in UTF-8 bytes and tokenize in characters, so each column is read back
    through its line's bytes.
    """
    lines = io.StringIO(source).readlines()

    def column(row: int, offset: int) -> int:
        return len(lines[row - 1].encode("utf-8")[:offset].decode("utf-8"))

    return sorted(
        (
            (node.lineno, column(node.lineno, node.col_offset)),
            (
                node.end_lineno or node.lineno,
                column(node.end_lineno or node.lineno, node.end_col_offset or 0),
            ),
        )
        for node in ast.walk(tree)
        if isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Constant)
        and isinstance(node.value.value, str)
    )


def _code_tokens(source: str) -> list[tokenize.TokenInfo]:
    """Tokens that are code: no comment, layout, standalone string or statement semicolon.

    The source is tokenized as it is and the standalone strings are left out by their position.
    Blanking them in the text instead broke the indentation of a statement that followed one on
    its line, so valid Python such as `"doc"; b = 2` after an indented block raised
    `IndentationError` (independent review of b0a735de6..27add0225, F4).
    """
    source = io.StringIO(source, newline=None).read()
    spans = _string_expressions(source, ast.parse(source))
    kept: list[tokenize.TokenInfo] = []
    index = 0
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        while index < len(spans) and spans[index][1] <= token.start:
            index += 1
        inside = index < len(spans) and spans[index][0] <= token.start
        semicolon = token.type == tokenize.OP and token.string == ";"
        if not inside and not semicolon and token.type not in _LAYOUT:
            kept.append(token)
    return kept


@lru_cache(maxsize=4_096)
def effective_code_lines_for_source(source: str) -> int:
    """Count token-bearing physical lines; propagate invalid syntax to the caller."""
    occupied: set[int] = set()
    for token in _code_tokens(source):
        occupied.update(range(token.start[0], token.end[0] + bool(token.end[1])))
    return len(occupied)


@lru_cache(maxsize=4_096)
def layout_invariant_code_tokens(source: str) -> int:
    """Count code tokens, without a trailing comma; propagate invalid syntax to the caller."""
    tokens = _code_tokens(source)
    return sum(
        not (
            token.type == tokenize.OP
            and token.string == ","
            and index + 1 < len(tokens)
            and tokens[index + 1].string in _CLOSERS
        )
        for index, token in enumerate(tokens)
    )


def require_lexer(lexer: str) -> None:
    """Refuse a lexer that Pygments cannot load, raising what the lexed measure would raise."""
    get_lexer_by_name(lexer)


@lru_cache(maxsize=4_096)
def lexed_effective_lines(source: str, lexer: str) -> int:
    """Count physical lines that hold a token which is not whitespace, comment or documentation."""
    occupied: set[int] = set()
    line = 1
    for token, value in get_lexer_by_name(lexer, stripnl=False, ensurenl=False).get_tokens(source):
        excluded = token in Whitespace or token in String.Doc
        excluded |= token in Comment and not any(token in kind for kind in _CODE_COMMENTS)
        for index, part in enumerate(value.split("\n")):
            line += bool(index)
            if part.strip() and not excluded:
                occupied.add(line)
    return len(occupied)
