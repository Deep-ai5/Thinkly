"""A deliberately narrow, non-evaluating parser for Class 10 algebra input.

User text is tokenised, implicit multiplication is made explicit, and the
resulting Python AST is checked against a small allowlist.  Only then is the
AST converted directly to SymPy objects.  In particular, this module does not
use :func:`sympy.parsing.sympy_parser.parse_expr`, which evaluates Python code.

Anything outside that small language raises ``ParseFailure`` (or becomes an
unverified ``ParsedLine``).  Silence beats a confident wrong answer.
"""
from __future__ import annotations

import ast
import io
import math
import re
import tokenize
from dataclasses import dataclass, field

import sympy as sp

SYMBOL_NAMES = ("x", "y", "z", "t", "v", "u", "a", "b", "c", "d", "k", "m", "n", "p", "q", "r", "s")
_LOCAL = {name: sp.Symbol(name, real=True) for name in SYMBOL_NAMES}
_LOCAL.update({"pi": sp.pi, "sqrt": sp.sqrt, "abs": sp.Abs})
_FUNCTIONS = {"sqrt", "abs"}

_UNICODE = {
    "\u2212": "-", "\u2013": "-", "\u2014": "-",
    "\u00d7": "*", "\u00b7": "*", "\u22c5": "*",
    "\u00f7": "/", "\u221a": "sqrt",
    "\u00b2": "**2", "\u00b3": "**3", "\u2074": "**4",
    "\u2260": "!=", "\u00a0": " ",
}

_ALLOWED_CHARS = re.compile(r"^[0-9a-zA-Z+\-*/^().,=<>!\s]+$")
_BLOCKED = (
    "__", "import", "lambda", "eval", "exec", "open", "os.", "sys.",
    "globals", "locals", "getattr", "setattr",
)
_ALLOWED_OPS = {"+", "-", "*", "/", "**", "(", ")"}
_MAX_AST_NODES = 120
_MAX_INTEGER_DIGITS = 60
_MAX_VARIABLE_EXPONENT = 20
_MAX_CONSTANT_EXPONENT = 64


class ParseFailure(Exception):
    """Raised when input is outside the supported domain. Never swallowed silently."""


@dataclass
class ParsedLine:
    raw: str
    kind: str                      # "eq" | "expr"
    eq: sp.Basic | None = None     # Eq, or Or of Eqs for an answer set
    raw_eq: sp.Basic | None = None # unevaluated form for structural diffing
    expr: sp.Expr | None = None
    raw_expr: sp.Expr | None = None
    solutions: list[sp.Expr] = field(default_factory=list)
    set_kind: str = "finite"       # "finite" | "reals" | "empty" | "unparsed"
    note: str = ""


def normalise(text: str) -> str:
    if not isinstance(text, str):
        raise ParseFailure("input must be text")
    out = text.strip()
    for bad, good in _UNICODE.items():
        out = out.replace(bad, good)
    out = out.replace("^", "**")
    out = re.sub(r"\s+", " ", out)
    return out


def _guard(text: str) -> None:
    if not text:
        raise ParseFailure("empty")
    if len(text) > 400:
        raise ParseFailure("too long")
    if not _ALLOWED_CHARS.fullmatch(text):
        raise ParseFailure("unsupported character")
    low = text.lower()
    for token in _BLOCKED:
        if token in low:
            raise ParseFailure("unsupported construct")


def _explicit_multiplication(text: str) -> str:
    """Return a Python expression with juxtaposition replaced by ``*``.

    Tokenising before building the AST is important: ``2x`` and ``2(x + 1)``
    are not valid Python, while ``x.n()`` must remain visible as attribute
    access so that the AST validator can reject it.
    """
    try:
        tokens = tokenize.generate_tokens(io.StringIO(text).readline)
        significant = []
        for token in tokens:
            if token.type in {
                tokenize.ENCODING, tokenize.ENDMARKER, tokenize.NEWLINE,
                tokenize.NL, tokenize.INDENT, tokenize.DEDENT,
            }:
                continue
            if token.type not in {tokenize.NAME, tokenize.NUMBER, tokenize.OP}:
                raise ParseFailure("unsupported token")
            if token.type == tokenize.OP and token.string not in _ALLOWED_OPS:
                raise ParseFailure("unsupported operator")
            if token.type == tokenize.NAME and token.string not in _LOCAL:
                raise ParseFailure(f"unknown symbol '{token.string}'")
            if token.type == tokenize.NUMBER:
                if not re.fullmatch(r"(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?", token.string):
                    raise ParseFailure("only decimal numeric literals are supported")
                mantissa, _, exponent_text = token.string.lower().partition("e")
                if sum(char.isdigit() for char in mantissa) > _MAX_INTEGER_DIGITS:
                    raise ParseFailure("numeric literal has too many digits")
                if exponent_text and abs(int(exponent_text)) > _MAX_INTEGER_DIGITS:
                    raise ParseFailure("decimal exponent is too large")
            significant.append((token.type, token.string))
    except ParseFailure:
        raise
    except (tokenize.TokenError, SyntaxError, IndentationError) as exc:
        raise ParseFailure("unparseable tokens") from exc

    if not significant:
        raise ParseFailure("empty expression")

    output: list[str] = []
    previous: tuple[int, str] | None = None
    for current in significant:
        if previous is not None:
            prev_type, prev_text = previous
            curr_type, curr_text = current
            ends_value = prev_type in {tokenize.NAME, tokenize.NUMBER} or prev_text == ")"
            starts_value = curr_type in {tokenize.NAME, tokenize.NUMBER} or curr_text == "("
            is_function_call = prev_type == tokenize.NAME and prev_text in _FUNCTIONS and curr_text == "("
            if ends_value and starts_value and not is_function_call:
                output.append("*")
        output.append(current[1])
        previous = current
    return " ".join(output)


def _small_integer_exponent(node: ast.AST) -> int:
    sign = 1
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        sign = -1 if isinstance(node.op, ast.USub) else 1
        node = node.operand
    if not isinstance(node, ast.Constant) or isinstance(node.value, bool) or not isinstance(node.value, int):
        raise ParseFailure("exponent must be a small integer")
    return sign * node.value


def _validate_ast(node: ast.AST) -> None:
    """Recursively allow only numeric literals, names, arithmetic and sqrt/abs.

    The allowlist is explicit: attribute access, indexing/subscripts, imports,
    dunder names, collections, comprehensions, comparisons, booleans,
    conditionals, lambdas and every other construct are refused before anything
    gets near SymPy.  This module never calls :func:`eval` and never uses
    :func:`sympy.parsing.sympy_parser.parse_expr`; conversion to SymPy objects
    is a direct, syntax-directed walk of this validated AST.  Everything stays
    local -- there is no network access anywhere in this module.
    """
    if isinstance(node, ast.Expression):
        _validate_ast(node.body)
        return
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ParseFailure("only real numeric literals are supported")
        if isinstance(node.value, int) and len(str(abs(node.value))) > _MAX_INTEGER_DIGITS:
            raise ParseFailure("integer literal is too large")
        if isinstance(node.value, float) and not math.isfinite(node.value):
            raise ParseFailure("non-finite numeric literal")
        return
    if isinstance(node, ast.Name):
        if "__" in node.id:
            raise ParseFailure("dunder names are not allowed")
        if node.id not in _LOCAL or node.id in _FUNCTIONS:
            raise ParseFailure(f"unknown symbol '{node.id}'")
        return
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCTIONS:
            raise ParseFailure("unsupported function call")
        if node.keywords:
            raise ParseFailure("function keyword arguments are not allowed")
        if any(isinstance(arg, ast.Starred) for arg in node.args):
            raise ParseFailure("function argument unpacking is not allowed")
        if len(node.args) != 1:
            raise ParseFailure("functions take exactly one argument")
        _validate_ast(node.args[0])
        return
    if isinstance(node, ast.UnaryOp):
        if not isinstance(node.op, (ast.UAdd, ast.USub)):
            raise ParseFailure("unsupported unary operator")
        _validate_ast(node.operand)
        return
    if isinstance(node, ast.BinOp):
        if not isinstance(node.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)):
            raise ParseFailure("unsupported binary operator")
        if isinstance(node.op, ast.Pow):
            # Power towers and symbolic/fractional exponents are outside this
            # narrow parser.  Bounds also prevent tiny inputs from requesting
            # enormous integers or intractable high-degree solves.
            exponent = _small_integer_exponent(node.right)
            variable_base = any(
                isinstance(n, ast.Name) and n.id not in {"pi", *_FUNCTIONS}
                for n in ast.walk(node.left)
            )
            limit = _MAX_VARIABLE_EXPONENT if variable_base else _MAX_CONSTANT_EXPONENT
            if abs(exponent) > limit:
                raise ParseFailure("exponent is too large")
        _validate_ast(node.left)
        _validate_ast(node.right)
        return
    # Explicitly refused constructs.  Attribute access and indexing can never
    # reach SymPy or eval; they are hard failures here.
    if isinstance(node, (ast.Attribute, ast.Subscript)):
        raise ParseFailure("attribute access and indexing are not allowed")
    if isinstance(node, (ast.Index, ast.ExtSlice, ast.Slice, ast.Ellipsis)):
        raise ParseFailure("indexing is not allowed")
    if isinstance(node, ast.Compare):
        raise ParseFailure("comparisons are not allowed")
    if isinstance(node, ast.BoolOp):
        raise ParseFailure("boolean operators are not allowed")
    if isinstance(node, ast.IfExp):
        raise ParseFailure("conditional expressions are not allowed")
    if isinstance(node, (ast.List, ast.Tuple, ast.Set, ast.Dict)):
        raise ParseFailure("collections are not allowed")
    if isinstance(node, (ast.ListComp, ast.SetComp, ast.DictComp, ast.GeneratorExp)):
        raise ParseFailure("comprehensions are not allowed")
    if isinstance(node, (ast.Lambda, ast.Yield, ast.YieldFrom, ast.Await, ast.NamedExpr, ast.Starred)):
        raise ParseFailure(f"unsupported syntax '{type(node).__name__}'")
    raise ParseFailure(f"unsupported syntax '{type(node).__name__}'")


def _to_sympy(node: ast.AST, evaluate: bool, source: str) -> sp.Expr:
    if isinstance(node, ast.Expression):
        return _to_sympy(node.body, evaluate, source)
    if isinstance(node, ast.Constant):
        literal = ast.get_source_segment(source, node)
        if literal is None:
            raise ParseFailure("numeric literal has no source text")
        if isinstance(node.value, int):
            return sp.Integer(literal)
        # Use the original token, not the rounded Python float.  Every accepted
        # decimal/scientific literal therefore has an exact rational value.
        return sp.Rational(literal)
    if isinstance(node, ast.Name):
        value = _LOCAL[node.id]
        if isinstance(value, sp.Basic):
            return value
        raise ParseFailure("function name used as a value")
    if isinstance(node, ast.Call):
        arg = _to_sympy(node.args[0], evaluate, source)
        if node.func.id == "sqrt":  # type: ignore[union-attr]
            return sp.Pow(arg, sp.Rational(1, 2), evaluate=evaluate)
        return sp.Abs(arg, evaluate=evaluate)
    if isinstance(node, ast.UnaryOp):
        value = _to_sympy(node.operand, evaluate, source)
        if isinstance(node.op, ast.UAdd):
            return value
        return sp.Mul(sp.Integer(-1), value, evaluate=evaluate)
    if isinstance(node, ast.BinOp):
        left = _to_sympy(node.left, evaluate, source)
        right = _to_sympy(node.right, evaluate, source)
        if isinstance(node.op, ast.Add):
            return sp.Add(left, right, evaluate=evaluate)
        if isinstance(node.op, ast.Sub):
            return sp.Add(left, sp.Mul(sp.Integer(-1), right, evaluate=evaluate), evaluate=evaluate)
        if isinstance(node.op, ast.Mult):
            return sp.Mul(left, right, evaluate=evaluate)
        if isinstance(node.op, ast.Div):
            return sp.Mul(left, sp.Pow(right, sp.Integer(-1), evaluate=evaluate), evaluate=evaluate)
        if isinstance(node.op, ast.Pow):
            return sp.Pow(left, right, evaluate=evaluate)
    raise ParseFailure("unsupported expression")


def _parse_side(text: str, evaluate: bool = True) -> sp.Expr:
    _guard(text)
    explicit = _explicit_multiplication(text)
    try:
        tree = ast.parse(explicit, mode="eval")
    except (SyntaxError, ValueError, MemoryError, RecursionError) as exc:
        raise ParseFailure("unparseable expression") from exc
    if sum(1 for _ in ast.walk(tree)) > _MAX_AST_NODES:
        raise ParseFailure("expression is too complex")
    _validate_ast(tree)
    expr = _to_sympy(tree, evaluate, explicit)
    if evaluate and expr.has(sp.zoo, sp.nan, sp.oo, -sp.oo):
        raise ParseFailure("non-finite expression")
    return expr


def parse_expr_safe(text: str, evaluate: bool = True) -> sp.Expr:
    text = normalise(text)
    _guard(text)
    try:
        return _parse_side(text, evaluate)
    except ParseFailure:
        raise
    except Exception as exc:  # noqa: BLE001 - parser errors are refusals, not crashes
        raise ParseFailure(f"unparseable: {type(exc).__name__}") from exc


def parse_equation(text: str, evaluate: bool = True) -> sp.Eq:
    text = normalise(text)
    _guard(text)
    if text.count("=") != 1 or "==" in text:
        raise ParseFailure("expected exactly one '='")
    left, right = text.split("=")
    if not left.strip() or not right.strip():
        raise ParseFailure("empty side")
    # evaluate=False on the Eq wrapper keeps even x=x as an Equality object;
    # sp.Eq(x, x) would otherwise become BooleanTrue and lose .lhs/.rhs.
    return sp.Eq(
        _parse_side(left.strip(), evaluate),
        _parse_side(right.strip(), evaluate),
        evaluate=False,
    )


def split_answer_set(text: str) -> list[str]:
    """'x = 3 or x = -2' / 'x = 3, x = -2' -> ['x = 3', 'x = -2']."""
    parts = re.split(r"\s+or\s+|\s*;\s*|\s*,\s*(?=\s*[a-zA-Z]\s*=)", text, flags=re.IGNORECASE)
    return [p for p in (p.strip() for p in parts) if p]


def parse_student_line(text: str) -> ParsedLine:
    """Parse one line of a student's working. Never raises on user input."""
    try:
        raw = text.strip()
    except Exception:  # noqa: BLE001
        return ParsedLine(raw=str(text), kind="expr", set_kind="unparsed", note="input must be text")
    if not raw:
        return ParsedLine(raw=raw, kind="expr", set_kind="unparsed", note="empty line")

    # Keep every disjunct.  The old implementation built sp.Or and then
    # discarded it, returning only eqs[0], so x=3 or x=4 looked like x=3.
    parts = split_answer_set(raw)
    if len(parts) > 1:
        try:
            eqs = [parse_equation(part) for part in parts]
            raw_eqs = [parse_equation(part, evaluate=False) for part in parts]
        except ParseFailure:
            return ParsedLine(raw=raw, kind="expr", set_kind="unparsed", note="could not parse every answer alternative")
        return ParsedLine(
            raw=raw,
            kind="eq",
            eq=sp.Or(*eqs),
            raw_eq=sp.Or(*raw_eqs),
            note="answer set",
        )

    try:
        if "=" in raw:
            eq = parse_equation(raw)
            try:
                raw_eq = parse_equation(raw, evaluate=False)
            except Exception:  # noqa: BLE001
                raw_eq = eq
            return ParsedLine(raw=raw, kind="eq", eq=eq, raw_eq=raw_eq)
        expr = parse_expr_safe(raw)
        raw_expr = parse_expr_safe(raw, evaluate=False)
        return ParsedLine(raw=raw, kind="expr", expr=expr, raw_expr=raw_expr)
    except ParseFailure as exc:
        return ParsedLine(raw=raw, kind="expr", set_kind="unparsed", note=str(exc))
    except Exception as exc:  # noqa: BLE001
        return ParsedLine(raw=raw, kind="expr", set_kind="unparsed", note=type(exc).__name__)
