"""Extended tests for Class 9-12 & JEE Math + Physics mathcore upgrades.

    python tests/test_mathcore_extended.py
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.mathcore.verify import analyze  # noqa: E402


def _assert(cond: bool, msg: str) -> None:
    if not cond:
        raise AssertionError(msg)


def test_physics_kinematics() -> None:
    # Correct unit-annotated chain: km/h -> m/s
    res = analyze(
        "u = 72 km/h, a = 2 m/s^2, t = 5 s, find v",
        ["u = 20 m/s", "v = 20 + 2*5", "v = 30 m/s"],
    )
    _assert(res["supported"] is True, f"expected supported: {res}")
    _assert(res["domain"] == "physics", f"expected physics domain: {res}")
    _assert(res["syllabus_tag"] == "Class 11 \u00b7 Kinematics", f"bad tag: {res['syllabus_tag']}")
    _assert(res["all_correct"] is True and res["concluded"] is True, f"expected concluded: {res}")
    _assert(res["break_index"] is None, f"unexpected break: {res}")

    # UNIT_SLIP when raw km/h is plugged directly
    slip = analyze(
        "u = 72 km/h, a = 2 m/s^2, t = 5 s, find v",
        ["v = 72 + 2*5"],
    )
    _assert(slip["break_index"] == 0, f"expected break at 0: {slip}")
    _assert(slip["code"] == "UNIT_SLIP", f"expected UNIT_SLIP, got {slip['code']}")
    _assert(slip["witness"] is not None and slip["witness"]["current"]["holds"] is False, "bad witness")
    cf = slip["counterfactual"]
    _assert(cf is not None and "30" not in cf["valid_line"], f"counterfactual leaked answer: {cf}")

    # s = u*t + 0.5*a*t^2 with min -> s conversion
    disp = analyze(
        "u = 18 km/h, a = 2 m/s^2, t = 1 min, find s",
        ["u = 5 m/s", "t = 60 s", "s = 5*60 + 0.5*2*60^2", "s = 3900 m"],
    )
    _assert(disp["all_correct"] is True and disp["concluded"] is True, f"disp failed: {disp}")

    # v^2 = u^2 + 2*a*s
    vsq = analyze(
        "u = 0 m/s, a = 2 m/s^2, s = 25 m, find v",
        ["v^2 = 0 + 2*2*25", "v = 10 m/s"],
    )
    _assert(vsq["all_correct"] is True and vsq["concluded"] is True, f"v^2 failed: {vsq}")

    # SIGN_MOVE in kinematics formula rearrangement
    sign_kin = analyze(
        "v = 30 m/s, u = 20 m/s, t = 5 s, find a",
        ["v = u + a*t", "a*t = v + u"],
    )
    _assert(sign_kin["break_index"] == 1 and sign_kin["code"] == "SIGN_MOVE", f"sign kin failed: {sign_kin}")

    # ARITHMETIC slip in kinematics
    arith_kin = analyze(
        "u = 72 km/h, a = 2 m/s^2, t = 5 s, find v",
        ["u = 20 m/s", "v = 20 + 2*5", "v = 35 m/s"],
    )
    _assert(arith_kin["break_index"] == 2 and arith_kin["code"] == "ARITHMETIC", f"arith kin failed: {arith_kin}")
    _assert("30" not in arith_kin["counterfactual"]["valid_line"], f"leaked answer: {arith_kin['counterfactual']}")

    # ROOT_LOSS in kinematics equation
    root_kin = analyze(
        "u = 0 m/s, a = 2 m/s^2, s = 25 m, find v",
        ["v^2 - 10*v = 0", "v - 10 = 0"],
    )
    _assert(root_kin["break_index"] == 1 and root_kin["code"] == "ROOT_LOSS", f"root loss kin failed: {root_kin}")


def test_physics_dynamics_energy_circuits() -> None:
    # F = m*a with g -> kg
    dyn_ok = analyze(
        "m = 500 g, a = 4 m/s^2, find F",
        ["m = 0.5 kg", "F = 0.5 * 4", "F = 2 N"],
    )
    _assert(dyn_ok["all_correct"] is True and dyn_ok["concluded"] is True, f"dyn ok failed: {dyn_ok}")
    _assert(dyn_ok["syllabus_tag"] == "Class 9 \u00b7 Laws of Motion", f"bad tag: {dyn_ok['syllabus_tag']}")

    dyn_slip = analyze("m = 500 g, a = 4 m/s^2, find F", ["F = 500 * 4"])
    _assert(dyn_slip["break_index"] == 0 and dyn_slip["code"] == "UNIT_SLIP", f"dyn slip failed: {dyn_slip}")

    # W = m*g
    wt_ok = analyze("m = 5 kg, g = 10 m/s^2, find W", ["W = 5 * 10", "W = 50 N"])
    _assert(wt_ok["all_correct"] is True and wt_ok["concluded"] is True, f"weight failed: {wt_ok}")

    # KE = 0.5*m*v^2 with km/h -> m/s
    ke_ok = analyze(
        "m = 2 kg, v = 36 km/h, find KE",
        ["v = 10 m/s", "KE = 0.5 * 2 * 10^2", "KE = 100 J"],
    )
    _assert(ke_ok["all_correct"] is True and ke_ok["concluded"] is True, f"KE failed: {ke_ok}")

    ke_slip = analyze("m = 2 kg, v = 36 km/h, find KE", ["KE = 0.5 * 2 * 36^2"])
    _assert(ke_slip["break_index"] == 0 and ke_slip["code"] == "UNIT_SLIP", f"KE slip failed: {ke_slip}")

    # p = m*v
    mom_ok = analyze("m = 4 kg, v = 5 m/s, find p", ["p = 4 * 5", "p = 20 kg*m/s"])
    _assert(mom_ok["all_correct"] is True and mom_ok["concluded"] is True, f"momentum failed: {mom_ok}")

    # Ohm's law V = I*R
    ohm_ok = analyze("V = 12 V, R = 4 ohm, find I", ["I = 12 / 4", "I = 3 A"])
    _assert(ohm_ok["all_correct"] is True and ohm_ok["concluded"] is True, f"ohm ok failed: {ohm_ok}")
    _assert(ohm_ok["syllabus_tag"] == "Class 10 \u00b7 Electricity", f"bad tag: {ohm_ok['syllabus_tag']}")

    # mA -> A
    ma_ok = analyze("I = 500 mA, R = 10 ohm, find V", ["I = 0.5 A", "V = 0.5 * 10", "V = 5 V"])
    _assert(ma_ok["all_correct"] is True and ma_ok["concluded"] is True, f"mA ok failed: {ma_ok}")

    ma_slip = analyze("I = 500 mA, R = 10 ohm, find V", ["V = 500 * 10"])
    _assert(ma_slip["break_index"] == 0 and ma_slip["code"] == "UNIT_SLIP", f"mA slip failed: {ma_slip}")

    # kV and kW in P = V*I
    pwr_ok = analyze("V = 2 kV, I = 3 A, find P", ["V = 2000 V", "P = 2000 * 3", "P = 6000 W"])
    _assert(pwr_ok["all_correct"] is True and pwr_ok["concluded"] is True, f"power ok failed: {pwr_ok}")

    kw_ok = analyze("P = 1 kW, V = 200 V, find I", ["P = 1000 W", "I = 1000 / 200", "I = 5 A"])
    _assert(kw_ok["all_correct"] is True and kw_ok["concluded"] is True, f"kW ok failed: {kw_ok}")


def test_linear_systems() -> None:
    # Full solution chain
    res = analyze("2x + y = 7; x - y = 2", ["3x = 9", "x = 3", "x = 3, y = 1"])
    _assert(res["supported"] is True and res["domain"] == "math", f"sys failed: {res}")
    _assert(res["syllabus_tag"] == "Class 10 \u00b7 Linear Systems", f"bad tag: {res['syllabus_tag']}")
    _assert(res["all_correct"] is True and res["concluded"] is True, f"expected concluded: {res}")
    _assert(all(line["status"] == "verified" for line in res["lines"]), f"bad statuses: {res['lines']}")

    # Partial 1-variable derivation ("x = 3" -> status verified, concluded=False)
    partial = analyze("2x + y = 7 and x - y = 2", ["3x = 9", "x = 3"])
    _assert(partial["all_correct"] is True and partial["concluded"] is False, f"partial failed: {partial}")
    _assert(partial["lines"][1]["status"] == "verified", f"expected verified: {partial['lines']}")

    # SIGN_MOVE on system
    sign_sys = analyze("2x + y = 7; x - y = 2", ["x = 2 - y"])
    _assert(sign_sys["break_index"] == 0 and sign_sys["code"] == "SIGN_MOVE", f"sign sys failed: {sign_sys}")
    cf = sign_sys["counterfactual"]
    _assert(cf is not None and "3" not in cf["valid_line"] and "1" not in cf["valid_line"], f"cf leaked: {cf}")

    # ARITHMETIC on system linear combination
    arith_sys = analyze("2x + y = 7; x - y = 2", ["3x = 10"])
    _assert(arith_sys["break_index"] == 0 and arith_sys["code"] == "ARITHMETIC", f"arith sys failed: {arith_sys}")
    _assert("x = 3" not in arith_sys["counterfactual"]["valid_line"], f"cf leaked: {arith_sys['counterfactual']}")


def test_new_misconceptions_and_counterfactuals() -> None:
    # SIGN_BRACKET
    sb1 = analyze("-(x - 3) = 5", ["-x - 3 = 5"])
    _assert(sb1["break_index"] == 0 and sb1["code"] == "SIGN_BRACKET", f"sb1 failed: {sb1}")
    _assert(sb1["counterfactual"] is not None, "missing counterfactual")

    sb2 = analyze("2 - (x - 4) = 5", ["2 - x - 4 = 5"])
    _assert(sb2["break_index"] == 0 and sb2["code"] == "SIGN_BRACKET", f"sb2 failed: {sb2}")

    # LIKE_TERMS
    lt1 = analyze("3x + 2 = 11", ["5x = 11"])
    _assert(lt1["break_index"] == 0 and lt1["code"] == "LIKE_TERMS", f"lt1 failed: {lt1}")
    _assert("3" not in lt1["counterfactual"]["valid_line"].replace("3x", ""), f"leaked root: {lt1['counterfactual']}")

    lt2 = analyze("x^2 + 3x = 10", ["4x^2 = 10"])
    _assert(lt2["break_index"] == 0 and lt2["code"] == "LIKE_TERMS", f"lt2 failed: {lt2}")

    # FACTORIZATION (equation and bare expression)
    fac_eq = analyze("x^2 - x - 6 = 0", ["(x - 2)(x + 3) = 0"])
    _assert(fac_eq["break_index"] == 0 and fac_eq["code"] == "FACTORIZATION", f"fac_eq failed: {fac_eq}")
    _assert("(x - 3)" not in fac_eq["counterfactual"]["valid_line"], f"leaked factors: {fac_eq['counterfactual']}")

    fac_bare = analyze("x^2 - x - 6 = 0", ["(x - 2)(x + 3)"])
    _assert(fac_bare["break_index"] == 0 and fac_bare["code"] == "FACTORIZATION", f"fac_bare failed: {fac_bare}")

    # Valid bare factored intermediate expression inside equation proof
    fac_valid = analyze("x^2 - x - 6 = 0", ["(x - 3)(x + 2)", "(x - 3)(x + 2) = 0", "x = 3 or x = -2"])
    _assert(fac_valid["all_correct"] is True and fac_valid["concluded"] is True, f"fac_valid failed: {fac_valid}")

    # QUAD_FORMULA_SIGN (+b and +4ac slips)
    qf1 = analyze("x^2 - x - 6 = 0", ["x = (-1 + sqrt(1 + 24)) / 2"])
    _assert(qf1["break_index"] == 0 and qf1["code"] == "QUAD_FORMULA_SIGN", f"qf1 failed: {qf1}")

    qf2 = analyze("x^2 - x - 6 = 0", ["x = (1 + sqrt(1 - 24)) / 2"])
    _assert(qf2["break_index"] == 0 and qf2["code"] == "QUAD_FORMULA_SIGN", f"qf2 failed: {qf2}")

    # ONE_SIDED_OP
    oso1 = analyze("2x + 5 = 17", ["2x = 17"])
    _assert(oso1["break_index"] == 0 and oso1["code"] == "ONE_SIDED_OP", f"oso1 failed: {oso1}")
    _assert("6" not in oso1["counterfactual"]["valid_line"], f"leaked root: {oso1['counterfactual']}")

    oso2 = analyze("2x = 12", ["x = 12"])
    _assert(oso2["break_index"] == 0 and oso2["code"] == "ONE_SIDED_OP", f"oso2 failed: {oso2}")
    _assert("6" not in oso2["counterfactual"]["valid_line"], f"leaked root: {oso2['counterfactual']}")

    # Counterfactual Answer-Lock safety checks from spec
    cf_quad = analyze("x^2 - x - 6 = 0", ["x^2 - x = 6", "x^2 = 6 - x"])
    _assert(cf_quad["code"] == "SIGN_MOVE", f"unexpected code: {cf_quad}")
    _assert("6 + x" in cf_quad["counterfactual"]["valid_line"] or "x + 6" in cf_quad["counterfactual"]["valid_line"],
            f"unexpected valid_line: {cf_quad['counterfactual']}")

    cf_dist = analyze("3(x + 2) = 15", ["3(x + 2) = 15", "3x + 2 = 15"])
    _assert(cf_dist["code"] == "DISTRIBUTION", f"unexpected code: {cf_dist}")
    _assert(cf_dist["counterfactual"]["valid_line"] == "3x + 6 = 15",
            f"unexpected valid_line: {cf_dist['counterfactual']}")

    cf_lin = analyze("x + 5 = 17", ["x = 17 + 5"])
    _assert(cf_lin["code"] == "SIGN_MOVE", f"unexpected code: {cf_lin}")
    _assert("12" not in cf_lin["counterfactual"]["valid_line"], f"leaked root 12: {cf_lin['counterfactual']}")
    _assert(cf_lin["counterfactual"]["valid_line"] == "x = 17 - 5",
            f"unexpected valid_line: {cf_lin['counterfactual']}")

    # Domain & syllabus_tag checks
    _assert(cf_quad["domain"] == "math" and cf_quad["syllabus_tag"] == "Class 10 \u00b7 Quadratic Equations", "bad quad meta")
    _assert(cf_lin["domain"] == "math" and cf_lin["syllabus_tag"] == "Class 9 \u00b7 Linear Equations", "bad lin meta")

    # Unsupported trig/exp remain unsupported
    trig = analyze("sin(x) = 0.5", ["x = 10"])
    exp_eq = analyze("2^x = 8", ["x = 4"])
    _assert(trig["supported"] is False and trig.get("anchored", False) is False, f"trig failed: {trig}")
    _assert(exp_eq["supported"] is False and exp_eq.get("anchored", False) is False, f"exp failed: {exp_eq}")


def main() -> int:
    tests = [
        ("physics_kinematics", test_physics_kinematics),
        ("physics_dynamics_energy_circuits", test_physics_dynamics_energy_circuits),
        ("linear_systems", test_linear_systems),
        ("new_misconceptions_and_counterfactuals", test_new_misconceptions_and_counterfactuals),
    ]
    for name, fn in tests:
        fn()
        print(f"ok    {name}")
    print(f"\n{len(tests)}/{len(tests)} extended test groups passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
