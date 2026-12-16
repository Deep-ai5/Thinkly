"""Deterministic Physics problem detector and SymPy verifier.

Covers Class 9-12 & JEE Foundation Physics:
  - 1D Kinematics: v = u + a*t, s = u*t + 0.5*a*t^2, v^2 = u^2 + 2*a*s
  - Newtonian Dynamics: F = m*a, W = m*g
  - Momentum & Kinetic Energy: p = m*v, KE = 0.5*m*v^2
  - Ohm's Law & Circuits: V = I*R, P = V*I (and P = I^2*R, P = V^2/R)

All unit normalizations to SI use exact SymPy Rationals.
No LLM, network, memory, or tutor imports.
"""
from __future__ import annotations

import ast
import io
import math
import re
import tokenize
from dataclasses import dataclass

import sympy as sp

from .classify import CODE_INFO

# ---------------------------------------------------------------------------
# Exact SI Unit Table: unit_key -> (exact_si_factor, si_unit, dimension)
# ---------------------------------------------------------------------------

_UNIT_TABLE: dict[str, tuple[sp.Expr, str, str]] = {
    # Velocity
    "m/s": (sp.Integer(1), "m/s", "velocity"),
    "m/sec": (sp.Integer(1), "m/s", "velocity"),
    "km/h": (sp.Rational(5, 18), "m/s", "velocity"),
    "kmph": (sp.Rational(5, 18), "m/s", "velocity"),
    "km/hr": (sp.Rational(5, 18), "m/s", "velocity"),
    "cm/s": (sp.Rational(1, 100), "m/s", "velocity"),
    # Acceleration
    "m/s^2": (sp.Integer(1), "m/s^2", "accel"),
    "m/s**2": (sp.Integer(1), "m/s^2", "accel"),
    "m/s2": (sp.Integer(1), "m/s^2", "accel"),
    "cm/s^2": (sp.Rational(1, 100), "m/s^2", "accel"),
    "cm/s2": (sp.Rational(1, 100), "m/s^2", "accel"),
    # Length
    "m": (sp.Integer(1), "m", "length"),
    "meter": (sp.Integer(1), "m", "length"),
    "meters": (sp.Integer(1), "m", "length"),
    "metre": (sp.Integer(1), "m", "length"),
    "metres": (sp.Integer(1), "m", "length"),
    "cm": (sp.Rational(1, 100), "m", "length"),
    "mm": (sp.Rational(1, 1000), "m", "length"),
    "km": (sp.Integer(1000), "m", "length"),
    # Time
    "s": (sp.Integer(1), "s", "time"),
    "sec": (sp.Integer(1), "s", "time"),
    "secs": (sp.Integer(1), "s", "time"),
    "second": (sp.Integer(1), "s", "time"),
    "seconds": (sp.Integer(1), "s", "time"),
    "ms": (sp.Rational(1, 1000), "s", "time"),
    "min": (sp.Integer(60), "s", "time"),
    "mins": (sp.Integer(60), "s", "time"),
    "minute": (sp.Integer(60), "s", "time"),
    "minutes": (sp.Integer(60), "s", "time"),
    "hr": (sp.Integer(3600), "s", "time"),
    "hrs": (sp.Integer(3600), "s", "time"),
    "h": (sp.Integer(3600), "s", "time"),
    "hour": (sp.Integer(3600), "s", "time"),
    "hours": (sp.Integer(3600), "s", "time"),
    # Mass
    "kg": (sp.Integer(1), "kg", "mass"),
    "kilogram": (sp.Integer(1), "kg", "mass"),
    "kilograms": (sp.Integer(1), "kg", "mass"),
    "g": (sp.Rational(1, 1000), "kg", "mass"),
    "gm": (sp.Rational(1, 1000), "kg", "mass"),
    "gms": (sp.Rational(1, 1000), "kg", "mass"),
    "gram": (sp.Rational(1, 1000), "kg", "mass"),
    "grams": (sp.Rational(1, 1000), "kg", "mass"),
    "mg": (sp.Rational(1, 1000000), "kg", "mass"),
    # Force
    "n": (sp.Integer(1), "N", "force"),
    "newton": (sp.Integer(1), "N", "force"),
    "newtons": (sp.Integer(1), "N", "force"),
    "kn": (sp.Integer(1000), "N", "force"),
    # Momentum
    "kg*m/s": (sp.Integer(1), "kg*m/s", "momentum"),
    "kgm/s": (sp.Integer(1), "kg*m/s", "momentum"),
    "n*s": (sp.Integer(1), "kg*m/s", "momentum"),
    "ns": (sp.Integer(1), "kg*m/s", "momentum"),
    # Energy
    "j": (sp.Integer(1), "J", "energy"),
    "joule": (sp.Integer(1), "J", "energy"),
    "joules": (sp.Integer(1), "J", "energy"),
    "kj": (sp.Integer(1000), "J", "energy"),
    # Voltage
    "v": (sp.Integer(1), "V", "voltage"),
    "volt": (sp.Integer(1), "V", "voltage"),
    "volts": (sp.Integer(1), "V", "voltage"),
    "kv": (sp.Integer(1000), "V", "voltage"),
    "mv": (sp.Rational(1, 1000), "V", "voltage"),
    # Current
    "a": (sp.Integer(1), "A", "current"),
    "amp": (sp.Integer(1), "A", "current"),
    "amps": (sp.Integer(1), "A", "current"),
    "ampere": (sp.Integer(1), "A", "current"),
    "amperes": (sp.Integer(1), "A", "current"),
    "ma": (sp.Rational(1, 1000), "A", "current"),
    "ka": (sp.Integer(1000), "A", "current"),
    # Resistance
    "ohm": (sp.Integer(1), "ohm", "resistance"),
    "ohms": (sp.Integer(1), "ohm", "resistance"),
    "\u03a9": (sp.Integer(1), "ohm", "resistance"),
    "kohm": (sp.Integer(1000), "ohm", "resistance"),
    "k\u03a9": (sp.Integer(1000), "ohm", "resistance"),
    # Power
    "w": (sp.Integer(1), "W", "power"),
    "watt": (sp.Integer(1), "W", "power"),
    "watts": (sp.Integer(1), "W", "power"),
    "kw": (sp.Integer(1000), "W", "power"),
    "mw": (sp.Rational(1, 1000), "W", "power"),
}

_VAR_DIMENSIONS: dict[str, str] = {
    "u": "velocity",
    "v": "velocity",
    "a": "accel",
    "g": "accel",
    "s": "length",
    "t": "time",
    "m": "mass",
    "F": "force",
    "W": "force",
    "p": "momentum",
    "KE": "energy",
    "V": "voltage",
    "I": "current",
    "R": "resistance",
    "P": "power",
}

_DEFAULT_SI_UNIT: dict[str, str] = {
    "u": "m/s",
    "v": "m/s",
    "a": "m/s^2",
    "g": "m/s^2",
    "s": "m",
    "t": "s",
    "m": "kg",
    "F": "N",
    "W": "N",
    "p": "kg*m/s",
    "KE": "J",
    "V": "V",
    "I": "A",
    "R": "ohm",
    "P": "W",
}

_PHYSICS_SYMBOLS = ("u", "v", "a", "t", "s", "F", "W", "m", "g", "p", "KE", "V", "I", "R", "P")
_SYM_MAP: dict[str, sp.Symbol] = {name: sp.Symbol(name, real=True) for name in _PHYSICS_SYMBOLS}
_FUNCTIONS = {"sqrt", "abs"}
_ALLOWED_OPS = {"+", "-", "*", "/", "**", "(", ")"}
_ALLOWED_CHARS = re.compile(r"^[0-9a-zA-Z+\-*/^().,=\s\u03a9]+$")

_MULTI_CHAR_UNITS = sorted(
    [k for k in _UNIT_TABLE if len(k) > 1],
    key=len,
    reverse=True,
)
_SINGLE_CHAR_UNITS = [k for k in _UNIT_TABLE if len(k) == 1]

_TRAILING_MULTI_UNIT_RE = re.compile(
    r"(?:(?<=[\d)])|(?<=\s))("
    + "|".join(re.escape(u) for u in _MULTI_CHAR_UNITS)
    + r")\s*$",
    re.IGNORECASE,
)
_TRAILING_SINGLE_UNIT_RE = re.compile(
    r"(?<=\s)(" + "|".join(re.escape(u) for u in _SINGLE_CHAR_UNITS) + r")\s*$",
    re.IGNORECASE,
)

_CIRCUIT_UNITS = {"v", "kv", "mv", "volt", "volts", "a", "ma", "ka", "amp", "amps",
                  "ampere", "amperes", "ohm", "ohms", "\u03a9", "kohm", "k\u03a9", "w", "kw", "mw", "watt", "watts"}


@dataclass
class UnitSpec:
    raw_value: sp.Expr
    raw_text: str
    raw_unit: str
    si_value: sp.Expr
    si_unit: str
    dimension: str


@dataclass
class PhysicsProblem:
    family: str            # "kinematics" | "dynamics" | "energy_momentum" | "circuits"
    syllabus_tag: str
    target_var: str
    target_unit: str
    target_dim: str
    expected: sp.Expr
    formula_text: str
    formula_eq: sp.Eq
    knowns_si: dict[str, sp.Expr]
    raw_knowns: dict[str, sp.Expr]
    unit_specs: dict[str, UnitSpec]
    allowed_vars: tuple[str, ...]


class PhysicsParseError(Exception):
    """Raised when a physics expression cannot be parsed safely."""


def _normalise_text(text: str) -> str:
    out = text.strip()
    for bad, good in (
        ("\u2212", "-"), ("\u2013", "-"), ("\u2014", "-"),
        ("\u00d7", "*"), ("\u00b7", "*"), ("\u22c5", "*"),
        ("\u00f7", "/"), ("\u221a", "sqrt"),
        ("\u00b2", "**2"), ("\u00b3", "**3"),
        ("\u00a0", " "),
    ):
        out = out.replace(bad, good)
    out = out.replace("^", "**")
    return re.sub(r"\s+", " ", out)


def _lookup_unit(unit_text: str | None, expected_dim: str | None = None) -> tuple[sp.Expr, str, str] | None:
    if not unit_text:
        return None
    key = unit_text.strip().lower().replace("**", "^")
    if key in _UNIT_TABLE:
        factor, si_u, dim = _UNIT_TABLE[key]
        if expected_dim and dim != expected_dim:
            # Handle ambiguous 'm' (minutes vs meters? no, 'm' is meters, 'min' is minutes)
            # or 'mW' vs 'MW' (not present)
            return factor, si_u, dim
        return factor, si_u, dim
    return None


def _strip_trailing_unit(raw_rhs: str) -> tuple[str, str | None, tuple[sp.Expr, str, str] | None]:
    """Strip a trailing physical unit from an RHS expression if structurally valid."""
    text = raw_rhs.strip()
    # Normalize ^ for unit matching (e.g. m/s^2 vs m/s**2)
    text_for_match = text.replace("**", "^")
    m = _TRAILING_MULTI_UNIT_RE.search(text_for_match)
    if m:
        prefix = text_for_match[: m.start()].rstrip()
        if prefix and prefix[-1] not in "+-*/^(=":
            u_info = _lookup_unit(m.group(1))
            if u_info is not None:
                return prefix, m.group(1), u_info
    m2 = _TRAILING_SINGLE_UNIT_RE.search(text_for_match)
    if m2:
        prefix = text_for_match[: m2.start()].rstrip()
        if prefix and prefix[-1] not in "+-*/^(=":
            u_info = _lookup_unit(m2.group(1))
            if u_info is not None:
                return prefix, m2.group(1), u_info
    return text, None, None


def _resolve_symbol_map(allowed_vars: tuple[str, ...] | None) -> dict[str, sp.Symbol]:
    if not allowed_vars:
        return dict(_SYM_MAP)
    mapping: dict[str, sp.Symbol] = {}
    for var in allowed_vars:
        mapping[var] = _SYM_MAP[var]
        lower = var.lower()
        if lower not in mapping and lower not in allowed_vars:
            mapping[lower] = _SYM_MAP[var]
    return mapping


def _parse_physics_expr(text: str, allowed_vars: tuple[str, ...] | None = None) -> sp.Expr:
    norm = _normalise_text(text)
    if not norm or len(norm) > 300:
        raise PhysicsParseError("empty or too long")
    if not _ALLOWED_CHARS.fullmatch(norm):
        raise PhysicsParseError("unsupported character")

    sym_map = _resolve_symbol_map(allowed_vars)
    local_names = set(sym_map.keys()) | _FUNCTIONS | {"pi"}

    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(norm).readline))
    except (tokenize.TokenError, SyntaxError, IndentationError) as exc:
        raise PhysicsParseError("unparseable tokens") from exc

    significant: list[tuple[int, str]] = []
    for tok in tokens:
        if tok.type in {tokenize.ENCODING, tokenize.ENDMARKER, tokenize.NEWLINE,
                        tokenize.NL, tokenize.INDENT, tokenize.DEDENT}:
            continue
        if tok.type not in {tokenize.NAME, tokenize.NUMBER, tokenize.OP}:
            raise PhysicsParseError("unsupported token")
        if tok.type == tokenize.OP and tok.string not in _ALLOWED_OPS:
            raise PhysicsParseError("unsupported operator")
        if tok.type == tokenize.NAME and tok.string not in local_names:
            raise PhysicsParseError(f"unknown symbol {tok.string}")
        significant.append((tok.type, tok.string))

    if not significant:
        raise PhysicsParseError("empty")

    out: list[str] = []
    prev: tuple[int, str] | None = None
    for curr in significant:
        if prev is not None:
            pt, ps = prev
            ct, cs = curr
            ends_val = pt in {tokenize.NAME, tokenize.NUMBER} or ps == ")"
            starts_val = ct in {tokenize.NAME, tokenize.NUMBER} or cs == "("
            is_call = pt == tokenize.NAME and ps in _FUNCTIONS and cs == "("
            if ends_val and starts_val and not is_call:
                out.append("*")
        out.append(curr[1])
        prev = curr

    explicit = " ".join(out)
    try:
        tree = ast.parse(explicit, mode="eval")
    except SyntaxError as exc:
        raise PhysicsParseError("syntax error") from exc

    if sum(1 for _ in ast.walk(tree)) > 120:
        raise PhysicsParseError("too complex")

    return _ast_to_sympy(tree, explicit, sym_map)


def _ast_to_sympy(node: ast.AST, source: str, sym_map: dict[str, sp.Symbol]) -> sp.Expr:
    if isinstance(node, ast.Expression):
        return _ast_to_sympy(node.body, source, sym_map)
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise PhysicsParseError("bad constant")
        if isinstance(node.value, float) and not math.isfinite(node.value):
            raise PhysicsParseError("non-finite")
        seg = ast.get_source_segment(source, node)
        if seg is None:
            raise PhysicsParseError("missing literal")
        return sp.Integer(seg) if isinstance(node.value, int) else sp.Rational(seg)
    if isinstance(node, ast.Name):
        if node.id == "pi":
            return sp.pi
        if node.id in sym_map:
            return sym_map[node.id]
        raise PhysicsParseError(f"bad name {node.id}")
    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCTIONS:
            raise PhysicsParseError("bad call")
        if node.keywords or len(node.args) != 1 or any(isinstance(a, ast.Starred) for a in node.args):
            raise PhysicsParseError("bad call args")
        arg = _ast_to_sympy(node.args[0], source, sym_map)
        return sp.sqrt(arg) if node.func.id == "sqrt" else sp.Abs(arg)
    if isinstance(node, ast.UnaryOp):
        val = _ast_to_sympy(node.operand, source, sym_map)
        if isinstance(node.op, ast.UAdd):
            return val
        if isinstance(node.op, ast.USub):
            return -val
        raise PhysicsParseError("bad unary")
    if isinstance(node, ast.BinOp):
        left = _ast_to_sympy(node.left, source, sym_map)
        right = _ast_to_sympy(node.right, source, sym_map)
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return left / right
        if isinstance(node.op, ast.Pow):
            if right.free_symbols or not right.is_number:
                raise PhysicsParseError("symbolic exponent")
            if abs(float(sp.N(right))) > 20:
                raise PhysicsParseError("exponent too large")
            return left ** right
    raise PhysicsParseError(f"disallowed AST {type(node).__name__}")


def _fmt_sympy(expr: sp.Expr) -> str:
    if expr.is_Rational and not expr.is_Integer:
        # Keep readable exact decimal if terminating, otherwise fraction
        f = float(sp.N(expr, 15))
        if abs(f - round(f, 6)) < 1e-12:
            txt = f"{f:.6f}".rstrip("0").rstrip(".")
            return txt
    return str(expr).replace("**", "^")


# ---------------------------------------------------------------------------
# Problem Detection
# ---------------------------------------------------------------------------

_ASSIGN_RE = re.compile(
    r"\b(KE|[uvatsFWmgpVIRP]|ke)\s*=\s*"
    r"([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:/\d+)?)"
    r"(?:\s*(km/h|kmph|km/hr|m/s\^2|m/s\*\*2|m/s2|cm/s\^2|cm/s2|m/sec|m/s|cm/s|"
    r"kg\*m/s|kgm/s|N\*s|Ns|mA|kA|kV|mV|kW|mW|kJ|kN|kohm|k\u03a9|ohms|ohm|\u03a9|"
    r"kilograms|kilogram|kg|grams|gram|gms|gm|mg|newtons|newton|joules|joule|"
    r"watts|watt|volts|volt|amperes|ampere|amps|amp|"
    r"minutes|minute|mins|min|hours|hour|hrs|hr|seconds|second|secs|sec|"
    r"metres|metre|meters|meter|cm|km|mm|N|J|V|A|W|g|m|s|h))?(?=\s|$|[,;])",
)


def _canonical_var(raw_var: str, has_circuit_cue: bool) -> str:
    if raw_var.upper() == "KE":
        return "KE"
    if raw_var in _VAR_DIMENSIONS:
        if raw_var == "v" and has_circuit_cue:
            return "V"
        return raw_var
    upper = raw_var.upper()
    if upper in {"F", "W", "V", "I", "R", "P"}:
        return upper
    return raw_var.lower()


def detect_physics_problem(problem: str) -> PhysicsProblem | None:
    """Detect and solve a supported Class 9-12 physics problem, or return None."""
    if not isinstance(problem, str) or not problem.strip():
        return None
    low = problem.lower()
    if re.search(r"\b(sin|cos|tan|log|ln|lim|integral|integrate|differentiate|derivative)\b", low):
        return None

    norm = _normalise_text(problem)
    assign_matches = list(_ASSIGN_RE.finditer(norm))
    parsed_units_lower = {(m.group(3) or "").lower() for m in assign_matches if m.group(3)}
    has_circuit_cue = bool(
        re.search(
            r"\b(ohm|ohms|volt|volts|amp|amps|ampere|amperes|watt|watts|circuit|current|resistance|voltage|power)\b"
            r"|\u03a9|\b[VIRP]\s*=|\bfind\s+[VIRP]\b",
            problem,
        )
        or (parsed_units_lower & _CIRCUIT_UNITS)
    )

    knowns_si: dict[str, sp.Expr] = {}
    raw_knowns: dict[str, sp.Expr] = {}
    unit_specs: dict[str, UnitSpec] = {}
    has_explicit_unit = False

    for match in assign_matches:
        raw_var, num_txt, unit_txt = match.group(1), match.group(2), match.group(3)
        var = _canonical_var(raw_var, has_circuit_cue)
        if "/" in num_txt:
            num_s, den_s = num_txt.split("/", 1)
            raw_val = sp.Rational(num_s) / sp.Rational(den_s)
        else:
            raw_val = sp.Rational(num_txt)

        dim = _VAR_DIMENSIONS.get(var, "")
        default_si = _DEFAULT_SI_UNIT.get(var, "")
        if unit_txt:
            has_explicit_unit = True
            u_info = _lookup_unit(unit_txt, dim)
            if u_info is None:
                return None
            factor, si_u, u_dim = u_info
            # Disambiguate V vs v if unit indicates voltage
            if var == "v" and u_dim == "voltage":
                var = "V"
                dim = "voltage"
                default_si = "V"
            if dim and u_dim != dim:
                return None
            si_val = raw_val * factor
            raw_u = unit_txt
        else:
            si_val = raw_val
            si_u = default_si
            raw_u = default_si

        knowns_si[var] = si_val
        raw_knowns[var] = raw_val
        unit_specs[var] = UnitSpec(
            raw_value=raw_val,
            raw_text=num_txt,
            raw_unit=raw_u,
            si_value=si_val,
            si_unit=si_u,
            dimension=dim,
        )

    if not knowns_si:
        return None

    target_var: str | None = None
    find_match = re.search(
        r"(?:find|calculate|determine|compute|what\s+is|solve\s+for)\s+(KE|[uvatsFWmgpVIRP]|ke)\b"
        r"|(KE|[uvatsFWmgpVIRP])\s*=\s*\?",
        norm,
        re.IGNORECASE,
    )
    if find_match:
        raw_t = find_match.group(1) or find_match.group(2)
        target_var = _canonical_var(raw_t, has_circuit_cue)
    elif re.search(r"\bfinal\s+velocity\b", low) and "v" not in knowns_si:
        target_var = "v"
    elif re.search(r"\binitial\s+velocity\b", low) and "u" not in knowns_si:
        target_var = "u"
    elif re.search(r"\b(distance|displacement)\b", low) and "s" not in knowns_si:
        target_var = "s"
    elif re.search(r"\bacceleration\b", low) and "a" not in knowns_si:
        target_var = "a"
    elif re.search(r"\btime\b", low) and "t" not in knowns_si:
        target_var = "t"
    elif re.search(r"\bforce\b", low) and "F" not in knowns_si:
        target_var = "F"
    elif re.search(r"\bweight\b", low) and "W" not in knowns_si:
        target_var = "W"
    elif re.search(r"\bmass\b", low) and "m" not in knowns_si:
        target_var = "m"
    elif re.search(r"\bmomentum\b", low) and "p" not in knowns_si:
        target_var = "p"
    elif re.search(r"\bkinetic\s+energy\b", low) and "KE" not in knowns_si:
        target_var = "KE"
    elif re.search(r"\b(voltage|potential\s+difference)\b", low) and "V" not in knowns_si:
        target_var = "V"
    elif re.search(r"\bcurrent\b", low) and "I" not in knowns_si:
        target_var = "I"
    elif re.search(r"\bresistance\b", low) and "R" not in knowns_si:
        target_var = "R"
    elif re.search(r"\bpower\b", low) and "P" not in knowns_si:
        target_var = "P"

    if not target_var or target_var in knowns_si:
        return None

    # Require at least 2 known quantities (unless W = m*g with implicit g)
    if len(knowns_si) < 2 and not (target_var == "W" and "m" in knowns_si and has_explicit_unit):
        return None

    return _solve_physics_family(target_var, knowns_si, raw_knowns, unit_specs, has_explicit_unit)


def _solve_physics_family(
    target: str,
    knowns: dict[str, sp.Expr],
    raw_knowns: dict[str, sp.Expr],
    unit_specs: dict[str, UnitSpec],
    has_explicit_unit: bool,
) -> PhysicsProblem | None:
    has = knowns.__contains__
    S = _SYM_MAP

    # 1. Ohm's Law & Circuits
    if target in {"V", "I", "R", "P"} and set(knowns.keys()).issubset({"V", "I", "R", "P"}):
        if target == "V" and has("I") and has("R"):
            eq = sp.Eq(S["V"], S["I"] * S["R"], evaluate=False)
            return PhysicsProblem("circuits", "Class 10 \u00b7 Electricity", "V", "V", "voltage",
                                  knowns["I"] * knowns["R"], "V = I * R", eq,
                                  knowns, raw_knowns, unit_specs, ("V", "I", "R", "P"))
        if target == "I" and has("V") and has("R") and knowns["R"] != 0:
            eq = sp.Eq(S["V"], S["I"] * S["R"], evaluate=False)
            return PhysicsProblem("circuits", "Class 10 \u00b7 Electricity", "I", "A", "current",
                                  knowns["V"] / knowns["R"], "V = I * R", eq,
                                  knowns, raw_knowns, unit_specs, ("V", "I", "R", "P"))
        if target == "R" and has("V") and has("I") and knowns["I"] != 0:
            eq = sp.Eq(S["V"], S["I"] * S["R"], evaluate=False)
            return PhysicsProblem("circuits", "Class 10 \u00b7 Electricity", "R", "ohm", "resistance",
                                  knowns["V"] / knowns["I"], "V = I * R", eq,
                                  knowns, raw_knowns, unit_specs, ("V", "I", "R", "P"))
        if target == "P" and has("V") and has("I"):
            eq = sp.Eq(S["P"], S["V"] * S["I"], evaluate=False)
            return PhysicsProblem("circuits", "Class 10 \u00b7 Electricity", "P", "W", "power",
                                  knowns["V"] * knowns["I"], "P = V * I", eq,
                                  knowns, raw_knowns, unit_specs, ("V", "I", "R", "P"))
        if target == "P" and has("I") and has("R"):
            eq = sp.Eq(S["P"], S["I"] ** 2 * S["R"], evaluate=False)
            return PhysicsProblem("circuits", "Class 10 \u00b7 Electricity", "P", "W", "power",
                                  (knowns["I"] ** 2) * knowns["R"], "P = I^2 * R", eq,
                                  knowns, raw_knowns, unit_specs, ("V", "I", "R", "P"))
        if target == "P" and has("V") and has("R") and knowns["R"] != 0:
            eq = sp.Eq(S["P"], S["V"] ** 2 / S["R"], evaluate=False)
            return PhysicsProblem("circuits", "Class 10 \u00b7 Electricity", "P", "W", "power",
                                  (knowns["V"] ** 2) / knowns["R"], "P = V^2 / R", eq,
                                  knowns, raw_knowns, unit_specs, ("V", "I", "R", "P"))
        if target == "V" and has("P") and has("I") and knowns["I"] != 0:
            eq = sp.Eq(S["P"], S["V"] * S["I"], evaluate=False)
            return PhysicsProblem("circuits", "Class 10 \u00b7 Electricity", "V", "V", "voltage",
                                  knowns["P"] / knowns["I"], "P = V * I", eq,
                                  knowns, raw_knowns, unit_specs, ("V", "I", "R", "P"))
        if target == "I" and has("P") and has("V") and knowns["V"] != 0:
            eq = sp.Eq(S["P"], S["V"] * S["I"], evaluate=False)
            return PhysicsProblem("circuits", "Class 10 \u00b7 Electricity", "I", "A", "current",
                                  knowns["P"] / knowns["V"], "P = V * I", eq,
                                  knowns, raw_knowns, unit_specs, ("V", "I", "R", "P"))

    # 2. Momentum & Kinetic Energy
    if target in {"p", "KE", "m", "v"} and set(knowns.keys()).issubset({"p", "KE", "m", "v"}):
        if target == "p" and has("m") and has("v"):
            eq = sp.Eq(S["p"], S["m"] * S["v"], evaluate=False)
            return PhysicsProblem("energy_momentum", "Class 9 \u00b7 Laws of Motion", "p", "kg*m/s", "momentum",
                                  knowns["m"] * knowns["v"], "p = m * v", eq,
                                  knowns, raw_knowns, unit_specs, ("p", "m", "v"))
        if target == "KE" and has("m") and has("v"):
            eq = sp.Eq(S["KE"], sp.Rational(1, 2) * S["m"] * S["v"] ** 2, evaluate=False)
            return PhysicsProblem("energy_momentum", "Class 9 \u00b7 Work & Energy", "KE", "J", "energy",
                                  sp.Rational(1, 2) * knowns["m"] * (knowns["v"] ** 2), "KE = 0.5 * m * v^2", eq,
                                  knowns, raw_knowns, unit_specs, ("KE", "m", "v"))
        if target == "m" and has("KE") and has("v") and knowns["v"] != 0:
            eq = sp.Eq(S["KE"], sp.Rational(1, 2) * S["m"] * S["v"] ** 2, evaluate=False)
            return PhysicsProblem("energy_momentum", "Class 9 \u00b7 Work & Energy", "m", "kg", "mass",
                                  2 * knowns["KE"] / (knowns["v"] ** 2), "KE = 0.5 * m * v^2", eq,
                                  knowns, raw_knowns, unit_specs, ("KE", "m", "v"))
        if target == "v" and has("KE") and has("m") and knowns["m"] > 0 and knowns["KE"] >= 0:
            eq = sp.Eq(S["KE"], sp.Rational(1, 2) * S["m"] * S["v"] ** 2, evaluate=False)
            return PhysicsProblem("energy_momentum", "Class 9 \u00b7 Work & Energy", "v", "m/s", "velocity",
                                  sp.sqrt(2 * knowns["KE"] / knowns["m"]), "KE = 0.5 * m * v^2", eq,
                                  knowns, raw_knowns, unit_specs, ("KE", "m", "v"))
        if target == "m" and has("p") and has("v") and knowns["v"] != 0:
            eq = sp.Eq(S["p"], S["m"] * S["v"], evaluate=False)
            return PhysicsProblem("energy_momentum", "Class 9 \u00b7 Laws of Motion", "m", "kg", "mass",
                                  knowns["p"] / knowns["v"], "p = m * v", eq,
                                  knowns, raw_knowns, unit_specs, ("p", "m", "v"))
        if target == "v" and has("p") and has("m") and knowns["m"] != 0:
            eq = sp.Eq(S["p"], S["m"] * S["v"], evaluate=False)
            return PhysicsProblem("energy_momentum", "Class 9 \u00b7 Laws of Motion", "v", "m/s", "velocity",
                                  knowns["p"] / knowns["m"], "p = m * v", eq,
                                  knowns, raw_knowns, unit_specs, ("p", "m", "v"))

    # 3. Newtonian Dynamics
    if target in {"F", "W", "m", "a", "g"} and set(knowns.keys()).issubset({"F", "W", "m", "a", "g"}):
        if target == "F" and has("m") and has("a"):
            eq = sp.Eq(S["F"], S["m"] * S["a"], evaluate=False)
            return PhysicsProblem("dynamics", "Class 9 \u00b7 Laws of Motion", "F", "N", "force",
                                  knowns["m"] * knowns["a"], "F = m * a", eq,
                                  knowns, raw_knowns, unit_specs, ("F", "m", "a"))
        if target == "a" and has("F") and has("m") and knowns["m"] != 0:
            eq = sp.Eq(S["F"], S["m"] * S["a"], evaluate=False)
            return PhysicsProblem("dynamics", "Class 9 \u00b7 Laws of Motion", "a", "m/s^2", "accel",
                                  knowns["F"] / knowns["m"], "F = m * a", eq,
                                  knowns, raw_knowns, unit_specs, ("F", "m", "a"))
        if target == "m" and has("F") and has("a") and knowns["a"] != 0:
            eq = sp.Eq(S["F"], S["m"] * S["a"], evaluate=False)
            return PhysicsProblem("dynamics", "Class 9 \u00b7 Laws of Motion", "m", "kg", "mass",
                                  knowns["F"] / knowns["a"], "F = m * a", eq,
                                  knowns, raw_knowns, unit_specs, ("F", "m", "a"))
        if target == "W" and has("m"):
            g_val = knowns.get("g", sp.Rational(49, 5))
            if "g" not in knowns and not has_explicit_unit:
                return None
            eq = sp.Eq(S["W"], S["m"] * S["g"], evaluate=False)
            k_full = dict(knowns)
            r_full = dict(raw_knowns)
            k_full.setdefault("g", g_val)
            r_full.setdefault("g", g_val)
            return PhysicsProblem("dynamics", "Class 9 \u00b7 Laws of Motion", "W", "N", "force",
                                  knowns["m"] * g_val, "W = m * g", eq,
                                  k_full, r_full, unit_specs, ("W", "m", "g"))
        if target == "m" and has("W") and has("g") and knowns["g"] != 0:
            eq = sp.Eq(S["W"], S["m"] * S["g"], evaluate=False)
            return PhysicsProblem("dynamics", "Class 9 \u00b7 Laws of Motion", "m", "kg", "mass",
                                  knowns["W"] / knowns["g"], "W = m * g", eq,
                                  knowns, raw_knowns, unit_specs, ("W", "m", "g"))

    # 4. 1D Kinematics (requires at least 3 knowns)
    if len(knowns) >= 3 and target in {"u", "v", "a", "t", "s"} and set(knowns.keys()).issubset({"u", "v", "a", "t", "s"}):
        # v = u + a*t
        if {"u", "a", "t"}.issubset(knowns) and target == "v":
            eq = sp.Eq(S["v"], S["u"] + S["a"] * S["t"], evaluate=False)
            return PhysicsProblem("kinematics", "Class 11 \u00b7 Kinematics", "v", "m/s", "velocity",
                                  knowns["u"] + knowns["a"] * knowns["t"], "v = u + a*t", eq,
                                  knowns, raw_knowns, unit_specs, ("u", "v", "a", "t", "s"))
        if {"v", "a", "t"}.issubset(knowns) and target == "u":
            eq = sp.Eq(S["v"], S["u"] + S["a"] * S["t"], evaluate=False)
            return PhysicsProblem("kinematics", "Class 11 \u00b7 Kinematics", "u", "m/s", "velocity",
                                  knowns["v"] - knowns["a"] * knowns["t"], "v = u + a*t", eq,
                                  knowns, raw_knowns, unit_specs, ("u", "v", "a", "t", "s"))
        if {"v", "u", "t"}.issubset(knowns) and target == "a" and knowns["t"] != 0:
            eq = sp.Eq(S["v"], S["u"] + S["a"] * S["t"], evaluate=False)
            return PhysicsProblem("kinematics", "Class 11 \u00b7 Kinematics", "a", "m/s^2", "accel",
                                  (knowns["v"] - knowns["u"]) / knowns["t"], "v = u + a*t", eq,
                                  knowns, raw_knowns, unit_specs, ("u", "v", "a", "t", "s"))
        if {"v", "u", "a"}.issubset(knowns) and target == "t" and knowns["a"] != 0:
            eq = sp.Eq(S["v"], S["u"] + S["a"] * S["t"], evaluate=False)
            return PhysicsProblem("kinematics", "Class 11 \u00b7 Kinematics", "t", "s", "time",
                                  (knowns["v"] - knowns["u"]) / knowns["a"], "v = u + a*t", eq,
                                  knowns, raw_knowns, unit_specs, ("u", "v", "a", "t", "s"))
        # s = u*t + 0.5*a*t^2
        if {"u", "a", "t"}.issubset(knowns) and target == "s":
            eq = sp.Eq(S["s"], S["u"] * S["t"] + sp.Rational(1, 2) * S["a"] * S["t"] ** 2, evaluate=False)
            val = knowns["u"] * knowns["t"] + sp.Rational(1, 2) * knowns["a"] * (knowns["t"] ** 2)
            return PhysicsProblem("kinematics", "Class 11 \u00b7 Kinematics", "s", "m", "length",
                                  val, "s = u*t + 0.5*a*t^2", eq,
                                  knowns, raw_knowns, unit_specs, ("u", "v", "a", "t", "s"))
        if {"s", "a", "t"}.issubset(knowns) and target == "u" and knowns["t"] != 0:
            eq = sp.Eq(S["s"], S["u"] * S["t"] + sp.Rational(1, 2) * S["a"] * S["t"] ** 2, evaluate=False)
            val = (knowns["s"] - sp.Rational(1, 2) * knowns["a"] * (knowns["t"] ** 2)) / knowns["t"]
            return PhysicsProblem("kinematics", "Class 11 \u00b7 Kinematics", "u", "m/s", "velocity",
                                  val, "s = u*t + 0.5*a*t^2", eq,
                                  knowns, raw_knowns, unit_specs, ("u", "v", "a", "t", "s"))
        if {"s", "u", "t"}.issubset(knowns) and target == "a" and knowns["t"] != 0:
            eq = sp.Eq(S["s"], S["u"] * S["t"] + sp.Rational(1, 2) * S["a"] * S["t"] ** 2, evaluate=False)
            val = 2 * (knowns["s"] - knowns["u"] * knowns["t"]) / (knowns["t"] ** 2)
            return PhysicsProblem("kinematics", "Class 11 \u00b7 Kinematics", "a", "m/s^2", "accel",
                                  val, "s = u*t + 0.5*a*t^2", eq,
                                  knowns, raw_knowns, unit_specs, ("u", "v", "a", "t", "s"))
        # v^2 = u^2 + 2*a*s
        if {"u", "a", "s"}.issubset(knowns) and target == "v":
            v_sq = knowns["u"] ** 2 + 2 * knowns["a"] * knowns["s"]
            if v_sq >= 0:
                eq = sp.Eq(S["v"] ** 2, S["u"] ** 2 + 2 * S["a"] * S["s"], evaluate=False)
                return PhysicsProblem("kinematics", "Class 11 \u00b7 Kinematics", "v", "m/s", "velocity",
                                      sp.sqrt(v_sq), "v^2 = u^2 + 2*a*s", eq,
                                      knowns, raw_knowns, unit_specs, ("u", "v", "a", "t", "s"))
        if {"v", "a", "s"}.issubset(knowns) and target == "u":
            u_sq = knowns["v"] ** 2 - 2 * knowns["a"] * knowns["s"]
            if u_sq >= 0:
                eq = sp.Eq(S["v"] ** 2, S["u"] ** 2 + 2 * S["a"] * S["s"], evaluate=False)
                return PhysicsProblem("kinematics", "Class 11 \u00b7 Kinematics", "u", "m/s", "velocity",
                                      sp.sqrt(u_sq), "v^2 = u^2 + 2*a*s", eq,
                                      knowns, raw_knowns, unit_specs, ("u", "v", "a", "t", "s"))
        if {"v", "u", "s"}.issubset(knowns) and target == "a" and knowns["s"] != 0:
            eq = sp.Eq(S["v"] ** 2, S["u"] ** 2 + 2 * S["a"] * S["s"], evaluate=False)
            return PhysicsProblem("kinematics", "Class 11 \u00b7 Kinematics", "a", "m/s^2", "accel",
                                  (knowns["v"] ** 2 - knowns["u"] ** 2) / (2 * knowns["s"]), "v^2 = u^2 + 2*a*s", eq,
                                  knowns, raw_knowns, unit_specs, ("u", "v", "a", "t", "s"))
        if {"v", "u", "a"}.issubset(knowns) and target == "s" and knowns["a"] != 0:
            eq = sp.Eq(S["v"] ** 2, S["u"] ** 2 + 2 * S["a"] * S["s"], evaluate=False)
            return PhysicsProblem("kinematics", "Class 11 \u00b7 Kinematics", "s", "m", "length",
                                  (knowns["v"] ** 2 - knowns["u"] ** 2) / (2 * knowns["a"]), "v^2 = u^2 + 2*a*s", eq,
                                  knowns, raw_knowns, unit_specs, ("u", "v", "a", "t", "s"))
        if {"u", "v", "t"}.issubset(knowns) and target == "s":
            eq = sp.Eq(S["s"], sp.Rational(1, 2) * (S["u"] + S["v"]) * S["t"], evaluate=False)
            return PhysicsProblem("kinematics", "Class 11 \u00b7 Kinematics", "s", "m", "length",
                                  sp.Rational(1, 2) * (knowns["u"] + knowns["v"]) * knowns["t"], "s = 0.5*(u + v)*t", eq,
                                  knowns, raw_knowns, unit_specs, ("u", "v", "a", "t", "s"))

    return None


# ---------------------------------------------------------------------------
# Misconception & Counterfactual Helpers for Physics
# ---------------------------------------------------------------------------

def _expected_from_raw(prob: PhysicsProblem) -> sp.Expr | None:
    """Evaluate the target formula using raw (unconverted) numbers."""
    try:
        subs = {_SYM_MAP[k]: v for k, v in prob.raw_knowns.items()}
        t_sym = _SYM_MAP[prob.target_var]
        sols = sp.solve(prob.formula_eq.subs(subs), t_sym)
        if not sols:
            return None
        # Pick positive root when multiple (e.g. v^2 = ...)
        real_sols = [s for s in sols if s.is_real is not False]
        if not real_sols:
            return None
        nonneg = [s for s in real_sols if sp.N(s) >= 0]
        return nonneg[0] if nonneg else real_sols[0]
    except Exception:  # noqa: BLE001
        return None


def _has_non_si_input(prob: PhysicsProblem) -> bool:
    return any(
        spec.raw_unit != spec.si_unit and spec.raw_value != spec.si_value
        for spec in prob.unit_specs.values()
    )


def _uses_raw_value_directly(expr: sp.Expr, prob: PhysicsProblem) -> bool:
    for var, spec in prob.unit_specs.items():
        if spec.raw_unit == spec.si_unit or spec.raw_value == spec.si_value:
            continue
        raw_num = spec.raw_value
        # Check if raw numeric literal appears in expr without conversion
        for atom in expr.atoms(sp.Number):
            if sp.simplify(atom - raw_num) == 0:
                return True
    return False


def _classify_physics_break(
    prob: PhysicsProblem,
    lhs_sym: str | None,
    rhs_expr: sp.Expr,
    rhs_val: sp.Expr | None,
    unit_info: tuple[sp.Expr, str, str] | None,
    unit_raw: str | None,
    prev_eq: sp.Eq | None,
    curr_eq: sp.Eq | None,
) -> tuple[str, float, str]:
    target_sym = _SYM_MAP[prob.target_var]

    # 1. UNIT_SLIP
    if _has_non_si_input(prob):
        raw_expected = _expected_from_raw(prob)
        if rhs_val is not None and raw_expected is not None and sp.simplify(rhs_val - raw_expected) == 0:
            return "UNIT_SLIP", 0.95, "substituted raw non-SI value without converting to SI"
        if _uses_raw_value_directly(rhs_expr, prob) and not rhs_expr.has(sp.Rational(5, 18), sp.Rational(1, 1000), sp.Rational(1, 100)):
            return "UNIT_SLIP", 0.9, "used unconverted non-SI quantity directly in SI formula"
    if unit_info is not None and lhs_sym in _VAR_DIMENSIONS:
        _, si_u, dim = unit_info
        expected_val = prob.knowns_si[lhs_sym] if lhs_sym in prob.knowns_si else prob.expected
        if dim != _VAR_DIMENSIONS[lhs_sym]:
            return "UNIT_SLIP", 0.9, f"unit '{unit_raw}' does not match dimension of {lhs_sym}"
        # e.g. student solved SI value 30 but wrote '30 km/h'
        rhs_only = rhs_expr.subs({_SYM_MAP[k]: v for k, v in prob.knowns_si.items()})
        if not rhs_only.free_symbols and sp.simplify(rhs_only - expected_val) == 0 and unit_info[0] != 1:
            return "UNIT_SLIP", 0.92, f"numerical SI value paired with non-SI unit '{unit_raw}'"
    if lhs_sym and lhs_sym in prob.unit_specs:
        spec = prob.unit_specs[lhs_sym]
        if spec.raw_unit != spec.si_unit and rhs_val is not None and sp.simplify(rhs_val - spec.raw_value) == 0:
            return "UNIT_SLIP", 0.92, f"{lhs_sym} was not converted from {spec.raw_unit} to {spec.si_unit}"

    # 2. ROOT_LOSS (when an explicit multi-root equation lost a root and isn't the valid physical answer)
    if prev_eq is not None and curr_eq is not None:
        try:
            prev_subs = prev_eq.subs({_SYM_MAP[k]: v for k, v in prob.knowns_si.items()})
            curr_subs = curr_eq.subs({_SYM_MAP[k]: v for k, v in prob.knowns_si.items()})
            p_set = sp.solveset(prev_subs, target_sym, domain=sp.S.Reals)
            c_set = sp.solveset(curr_subs, target_sym, domain=sp.S.Reals)
            if p_set.is_FiniteSet and c_set.is_FiniteSet and len(c_set) < len(p_set) and c_set.issubset(p_set):
                return "ROOT_LOSS", 0.85, "a solution disappeared between steps"
        except Exception:  # noqa: BLE001
            pass

    # 3. SIGN_MOVE
    if rhs_val is not None:
        ref_val = prob.knowns_si[lhs_sym] if lhs_sym in prob.knowns_si else prob.expected
        if ref_val != 0 and sp.simplify(rhs_val + ref_val) == 0:
            return "SIGN_MOVE", 0.88, "sign is flipped relative to the expected SI quantity"
    if prev_eq is not None and curr_eq is not None:
        try:
            delta_l = sp.expand(prev_eq.lhs - curr_eq.lhs)
            if delta_l != 0 and sp.simplify(curr_eq.rhs - delta_l - prev_eq.rhs) == 0:
                return "SIGN_MOVE", 0.9, "a term crossed the equals sign without flipping"
            delta_r = sp.expand(prev_eq.rhs - curr_eq.rhs)
            if delta_r != 0 and sp.simplify(curr_eq.lhs - delta_r - prev_eq.lhs) == 0:
                return "SIGN_MOVE", 0.9, "a term crossed the equals sign without flipping"
        except Exception:  # noqa: BLE001
            pass
    # Also check formula rearrangement sign flip on knowns (e.g. a = (v + u)/t instead of (v - u)/t)
    if lhs_sym == prob.target_var and not rhs_expr.free_symbols and prev_eq is None:
        # Check if rhs_expr matches a sign-flipped evaluation of formula_eq
        try:
            subs = {_SYM_MAP[k]: v for k, v in prob.knowns_si.items()}
            # Flip sign of each known variable one at a time
            for k in prob.knowns_si:
                flipped = dict(subs)
                flipped[_SYM_MAP[k]] = -subs[_SYM_MAP[k]]
                sols = sp.solve(prob.formula_eq.subs(flipped), target_sym)
                if any(sp.simplify(s - rhs_val) == 0 for s in sols if rhs_val is not None):
                    return "SIGN_MOVE", 0.85, "sign error in formula substitution or transposition"
        except Exception:  # noqa: BLE001
            pass

    # 4. ARITHMETIC
    if rhs_val is not None and not rhs_expr.free_symbols:
        # Pure numeric slip (not matched by unit slip or sign move)
        return "ARITHMETIC", 0.7, "constant calculation does not match the SI value"
    if prev_eq is not None and curr_eq is not None:
        try:
            p_diff = sp.expand(prev_eq.lhs - prev_eq.rhs).subs({_SYM_MAP[k]: v for k, v in prob.knowns_si.items()})
            c_diff = sp.expand(curr_eq.lhs - curr_eq.rhs).subs({_SYM_MAP[k]: v for k, v in prob.knowns_si.items()})
            if sp.simplify(sp.Poly(p_diff, target_sym).LC() - sp.Poly(c_diff, target_sym).LC()) == 0:
                p_deg = sp.Poly(p_diff, target_sym).degree()
                c_deg = sp.Poly(c_diff, target_sym).degree()
                if p_deg == c_deg and p_deg >= 1:
                    return "ARITHMETIC", 0.65, "only a constant changed"
        except Exception:  # noqa: BLE001
            pass

    return "UNCLASSIFIED", 0.5, "does not match the verified SI physics relationship"


def _physics_counterfactual(prob: PhysicsProblem, code: str, student_line: str) -> dict:
    """Build an Answer-Lock-safe counterfactual twin (never reveals solved target!)."""
    if code == "UNIT_SLIP":
        non_si = [
            (var, spec) for var, spec in prob.unit_specs.items()
            if spec.raw_unit != spec.si_unit and spec.raw_value != spec.si_value
        ]
        if non_si:
            var, spec = non_si[0]
            raw_s = _fmt_sympy(spec.raw_value)
            si_s = _fmt_sympy(spec.si_value)
            return {
                "student_line": student_line,
                "valid_line": f"{var} = {si_s} {spec.si_unit} (then apply {prob.formula_text})",
                "delta_en": f"Convert {var} from {raw_s} {spec.raw_unit} to {si_s} {spec.si_unit} before substituting into {prob.formula_text}.",
                "delta_hi": f"{prob.formula_text} में मान रखने से पहले {var} को {raw_s} {spec.raw_unit} से {si_s} {spec.si_unit} में बदलें।",
            }
        return {
            "student_line": student_line,
            "valid_line": f"Use consistent SI units ({prob.target_unit}) in {prob.formula_text}",
            "delta_en": f"Ensure both value and unit match SI ({prob.target_unit}) when applying {prob.formula_text}.",
            "delta_hi": f"{prob.formula_text} लगाते समय मान और इकाई दोनों SI ({prob.target_unit}) में रखें।",
        }
    if code == "SIGN_MOVE":
        return {
            "student_line": student_line,
            "valid_line": f"Rearrange {prob.formula_text} flipping the sign of moved terms",
            "delta_en": f"Check the sign when rearranging {prob.formula_text} or substituting signed quantities.",
            "delta_hi": f"{prob.formula_text} को पुनर्व्यवस्थित करते या मान रखते समय चिह्न की जाँच करें।",
        }
    if code == "ROOT_LOSS":
        return {
            "student_line": student_line,
            "valid_line": f"Keep all factors when solving {prob.formula_text}",
            "delta_en": "Do not divide both sides by a variable factor; keep all valid roots.",
            "delta_hi": "दोनों पक्षों को चर से भाग न दें; सभी वैध मूल सुरक्षित रखें।",
        }
    if code == "ARITHMETIC":
        return {
            "student_line": student_line,
            "valid_line": f"Recompute the SI arithmetic in {prob.formula_text}",
            "delta_en": f"Formula structure fits {prob.formula_text}, but the numerical evaluation has an arithmetic slip.",
            "delta_hi": f"सूत्र {prob.formula_text} सही है, पर अंकगणितीय गणना में त्रुटि है।",
        }
    return {
        "student_line": student_line,
        "valid_line": f"Substitute SI values into {prob.formula_text}",
        "delta_en": f"Step diverges from the SI physics relationship {prob.formula_text}.",
        "delta_hi": f"यह चरण SI भौतिकी सूत्र {prob.formula_text} से मेल नहीं खाता।",
    }


# ---------------------------------------------------------------------------
# Step-by-step Verification
# ---------------------------------------------------------------------------

def verify_physics(prob: PhysicsProblem, lines: list[str]) -> dict:
    """Verify student working lines against a detected PhysicsProblem."""
    if not lines:
        return {
            "supported": False,
            "reason": "no working was submitted",
            "break_index": None,
            "code": "UNCLASSIFIED",
            "code_label": CODE_INFO["UNCLASSIFIED"]["en"],
            "confidence": 0.0,
            "witness": None,
            "counterfactual": None,
            "lines": [],
            "anchor_solutions": [f"{prob.target_var} = {_fmt_sympy(prob.expected)} {prob.target_unit}"],
            "method": "nothing to verify",
            "concluded": False,
            "domain": "physics",
            "syllabus_tag": prob.syllabus_tag,
        }

    knowns_sym_subs = {_SYM_MAP[k]: v for k, v in prob.knowns_si.items()}
    target_sym = _SYM_MAP[prob.target_var]
    anchor_sol_str = f"{prob.target_var} = {_fmt_sympy(prob.expected)} {prob.target_unit}"

    results: list[dict] = []
    break_index: int | None = None
    code = "UNCLASSIFIED"
    confidence = 0.0
    witness = None
    counterfactual = None
    trusted = True
    prev_eq: sp.Eq | None = None
    concluded_on_last = False

    for i, raw in enumerate(lines):
        if break_index is not None:
            results.append({
                "index": i,
                "raw": raw,
                "status": "skipped" if "=" in raw else "unverified",
                "note": "after the first break, not judged",
                "solutions": [],
            })
            continue
        if not trusted:
            results.append({
                "index": i,
                "raw": raw,
                "status": "unverified",
                "note": "after an unverified line, the chain cannot be checked",
                "solutions": [],
            })
            continue

        norm = _normalise_text(raw)
        if "=" not in norm:
            # Bare expression or bare value with optional unit
            expr_txt, unit_raw, u_info = _strip_trailing_unit(norm)
            try:
                expr = _parse_physics_expr(expr_txt, prob.allowed_vars)
            except PhysicsParseError as exc:
                results.append({"index": i, "raw": raw, "status": "unverified", "note": str(exc), "solutions": []})
                trusted = False
                continue

            subbed = sp.simplify(expr.subs(knowns_sym_subs))
            factor = u_info[0] if u_info is not None else sp.Integer(1)
            dim_ok = u_info is None or u_info[2] == prob.target_dim
            if not subbed.free_symbols and dim_ok and sp.simplify(subbed * factor - prob.expected) == 0:
                results.append({
                    "index": i,
                    "raw": raw,
                    "status": "verified",
                    "note": "matches the SI target quantity",
                    "solutions": [anchor_sol_str] if not expr.free_symbols else [],
                })
                concluded_on_last = not expr.free_symbols
                continue

            break_index = i
            rhs_val = subbed * factor if not subbed.free_symbols else None
            code, confidence, evidence = _classify_physics_break(
                prob, prob.target_var, expr, rhs_val, u_info, unit_raw, prev_eq, None,
            )
            witness = {
                "at": ", ".join(f"{k}={_fmt_sympy(v)}" for k, v in prob.knowns_si.items()),
                "previous": {"holds": True, "lhs": prob.target_var, "rhs": _fmt_sympy(prob.expected)},
                "current": {
                    "holds": False,
                    "lhs": prob.target_var,
                    "rhs": _fmt_sympy(rhs_val) if rhs_val is not None else expr_txt,
                },
                "previous_solutions": [anchor_sol_str],
                "current_solutions": [_fmt_sympy(rhs_val)] if rhs_val is not None else [],
                "evidence": evidence,
            }
            counterfactual = _physics_counterfactual(prob, code, raw)
            results.append({
                "index": i,
                "raw": raw,
                "status": "incorrect",
                "note": "does not match the verified SI physics value",
                "solutions": [],
            })
            continue

        # Contains one or more '=' (e.g. "v = 20 + 2*5 = 30 m/s")
        eq_parts = [p.strip() for p in norm.split("=")]
        if any(not p for p in eq_parts):
            results.append({"index": i, "raw": raw, "status": "unverified", "note": "empty side", "solutions": []})
            trusted = False
            continue

        try:
            lhs_expr = _parse_physics_expr(eq_parts[0], prob.allowed_vars)
            parsed_rhs_list: list[tuple[sp.Expr, str | None, tuple[sp.Expr, str, str] | None, str]] = []
            for part in eq_parts[1:]:
                p_txt, u_raw, u_info = _strip_trailing_unit(part)
                r_expr = _parse_physics_expr(p_txt, prob.allowed_vars)
                parsed_rhs_list.append((r_expr, u_raw, u_info, p_txt))
        except PhysicsParseError as exc:
            results.append({"index": i, "raw": raw, "status": "unverified", "note": str(exc), "solutions": []})
            trusted = False
            continue

        # Resolve LHS symbol if single variable
        lhs_name: str | None = lhs_expr.name if isinstance(lhs_expr, sp.Symbol) else None

        # Evaluate each chained RHS against LHS
        line_ok = True
        line_is_numeric_target = False
        fail_info: tuple[str, float, str, dict] | None = None
        last_curr_eq: sp.Eq | None = None

        for r_expr, u_raw, u_info, r_txt in parsed_rhs_list:
            factor = u_info[0] if u_info is not None else sp.Integer(1)
            if lhs_name and lhs_name in prob.knowns_si and target_sym not in r_expr.free_symbols:
                dim_ok = u_info is None or u_info[2] == _VAR_DIMENSIONS[lhs_name]
                subbed = sp.simplify(r_expr.subs(knowns_sym_subs))
                if not subbed.free_symbols and dim_ok and sp.simplify(subbed * factor - prob.knowns_si[lhs_name]) == 0:
                    last_curr_eq = sp.Eq(lhs_expr, r_expr * factor, evaluate=False)
                    continue
                line_ok = False
                rhs_val = subbed * factor if not subbed.free_symbols else None
                c_code, c_conf, c_ev = _classify_physics_break(
                    prob, lhs_name, r_expr, rhs_val, u_info, u_raw, prev_eq, None,
                )
                fail_info = (c_code, c_conf, c_ev, {
                    "at": f"{lhs_name}={_fmt_sympy(prob.knowns_si[lhs_name])}",
                    "previous": {"holds": True, "lhs": lhs_name, "rhs": _fmt_sympy(prob.knowns_si[lhs_name])},
                    "current": {"holds": False, "lhs": lhs_name, "rhs": _fmt_sympy(rhs_val) if rhs_val is not None else r_txt},
                    "previous_solutions": [anchor_sol_str],
                    "current_solutions": [],
                    "evidence": c_ev,
                })
                break

            if lhs_name == prob.target_var:
                dim_ok = u_info is None or u_info[2] == prob.target_dim
                subbed = sp.simplify(r_expr.subs(knowns_sym_subs))
                if not subbed.free_symbols and dim_ok and sp.simplify(subbed * factor - prob.expected) == 0:
                    last_curr_eq = sp.Eq(lhs_expr, r_expr * factor, evaluate=False)
                    if not r_expr.free_symbols:
                        line_is_numeric_target = True
                    continue
                line_ok = False
                rhs_val = subbed * factor if not subbed.free_symbols else None
                curr_eq = sp.Eq(lhs_expr, r_expr, evaluate=False)
                c_code, c_conf, c_ev = _classify_physics_break(
                    prob, lhs_name, r_expr, rhs_val, u_info, u_raw, prev_eq, curr_eq,
                )
                fail_info = (c_code, c_conf, c_ev, {
                    "at": ", ".join(f"{k}={_fmt_sympy(v)}" for k, v in prob.knowns_si.items()),
                    "previous": {"holds": True, "lhs": prob.target_var, "rhs": _fmt_sympy(prob.expected)},
                    "current": {"holds": False, "lhs": prob.target_var, "rhs": _fmt_sympy(rhs_val) if rhs_val is not None else r_txt},
                    "previous_solutions": [anchor_sol_str],
                    "current_solutions": [_fmt_sympy(rhs_val)] if rhs_val is not None else [],
                    "evidence": c_ev,
                })
                break

            # General physics equation (e.g. v^2 = u^2 + 2*a*s, 2*a*s = v^2 - u^2, t^2 - 5*t = 0)
            curr_eq = sp.Eq(lhs_expr, r_expr * factor, evaluate=False)
            diff_known = sp.simplify((lhs_expr - r_expr * factor).subs(knowns_sym_subs))
            # Reject tautologies like 0 = 0
            if sp.simplify(diff_known) == 0:
                line_ok = False
                fail_info = ("UNCLASSIFIED", 0.5, "trivial identity does not constrain the target variable", {
                    "at": f"{prob.target_var}={_fmt_sympy(prob.expected)}",
                    "previous": {"holds": True, "lhs": _fmt_sympy(prob.formula_eq.lhs), "rhs": _fmt_sympy(prob.formula_eq.rhs)},
                    "current": {"holds": False, "lhs": "0", "rhs": "0"},
                    "previous_solutions": [anchor_sol_str],
                    "current_solutions": [],
                    "evidence": "trivial identity does not constrain the target variable",
                })
                break

            at_expected = sp.simplify(diff_known.subs(target_sym, prob.expected))
            # Check ROOT_LOSS if prev_eq was an equation with strictly more real roots in target_sym
            root_lost = False
            if prev_eq is not None:
                try:
                    p_sub = prev_eq.subs(knowns_sym_subs)
                    c_sub = curr_eq.subs(knowns_sym_subs)
                    ps = sp.solveset(p_sub, target_sym, domain=sp.S.Reals)
                    cs = sp.solveset(c_sub, target_sym, domain=sp.S.Reals)
                    if ps.is_FiniteSet and cs.is_FiniteSet and len(cs) < len(ps) and cs.issubset(ps):
                        root_lost = True
                except Exception:  # noqa: BLE001
                    pass

            if at_expected == 0 and not root_lost:
                last_curr_eq = curr_eq
                continue

            line_ok = False
            c_code, c_conf, c_ev = _classify_physics_break(
                prob, None, r_expr, None, u_info, u_raw, prev_eq, curr_eq,
            )
            lhs_eval = sp.simplify(lhs_expr.subs(knowns_sym_subs).subs(target_sym, prob.expected))
            rhs_eval = sp.simplify((r_expr * factor).subs(knowns_sym_subs).subs(target_sym, prob.expected))
            fail_info = (c_code, c_conf, c_ev, {
                "at": f"{prob.target_var}={_fmt_sympy(prob.expected)}",
                "previous": {"holds": True, "lhs": _fmt_sympy(prob.expected), "rhs": _fmt_sympy(prob.expected)},
                "current": {"holds": False, "lhs": _fmt_sympy(lhs_eval), "rhs": _fmt_sympy(rhs_eval)},
                "previous_solutions": [anchor_sol_str],
                "current_solutions": [],
                "evidence": c_ev,
            })
            break

        if line_ok:
            if last_curr_eq is not None:
                prev_eq = last_curr_eq
            results.append({
                "index": i,
                "raw": raw,
                "status": "verified",
                "note": "verified SI physics step",
                "solutions": [anchor_sol_str] if line_is_numeric_target else [],
            })
            concluded_on_last = line_is_numeric_target
        else:
            break_index = i
            code, confidence, _, witness = fail_info  # type: ignore[misc]
            counterfactual = _physics_counterfactual(prob, code, raw)
            concluded_on_last = False
            results.append({
                "index": i,
                "raw": raw,
                "status": "incorrect",
                "note": "does not hold for the SI physics quantities",
                "solutions": [],
            })

    all_correct = break_index is None and bool(results) and all(
        r["status"] == "verified" for r in results
    )
    concluded = bool(all_correct and concluded_on_last)
    return {
        "supported": True,
        "reason": "",
        "break_index": break_index,
        "code": code,
        "code_label": CODE_INFO[code]["en"],
        "confidence": confidence,
        "witness": witness,
        "counterfactual": counterfactual,
        "lines": results,
        "anchor_solutions": [anchor_sol_str],
        "method": f"SI unit normalization and symbolic substitution ({prob.formula_text})",
        "all_correct": all_correct,
        "concluded": concluded,
        "anchored": False,
        "domain": "physics",
        "syllabus_tag": prob.syllabus_tag,
    }
