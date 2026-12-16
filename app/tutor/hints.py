"""The hint ladder: three rungs, deterministic copy, English and Hindi.

Rung 1 asks a question. Rung 2 names the concept. Rung 3 gives a worked example
with *different numbers*. The answer is never in this file — it cannot be, because
this module is not given the roots.
"""
from __future__ import annotations

from ..mathcore.classify import CODE_INFO

LADDER: dict[str, dict[str, list[str]]] = {
    "SIGN_MOVE": {
        "en": [
            "Look at line {n} and compare it with {p}. One term changed sides. Did its sign change with it?",
            "A term that crosses the equals sign must flip its sign: +3 on the left becomes −3 on the right. Check line {n} against that rule.",
            "Different numbers, same move: from 5x = 12 − 3 you carry −3 across and get 5x = 12 + 3. Now redo line {n} with that in mind.",
        ],
        "hi": [
            "पंक्ति {n} को {p} से मिलाइए। एक पद दूसरी ओर गया है। क्या उसका चिह्न भी बदला?",
            "जो पद '=' के पार जाता है, उसका चिह्न बदलना चाहिए: बाईं ओर +3 था तो दाईं ओर −3 होगा। पंक्ति {n} को इस नियम से जाँचिए।",
            "दूसरी संख्याओं के साथ: 5x = 12 − 3 में से −3 पार ले जाइए तो 5x = 12 + 3 बनेगा। अब पंक्ति {n} फिर से कीजिए।",
        ],
    },
    "DISTRIBUTION": {
        "en": [
            "Look at the bracket in {p}. Count the terms inside it. Now count how many of them received the factor outside.",
            "The factor outside a bracket multiplies every term inside it, not only the first one. Line {n} multiplied too few.",
            "Different numbers: 4(y + 3) becomes 4y + 12, never 4y + 3. Now rewrite line {n}.",
        ],
        "hi": [
            "{p} के ब्रैकेट को देखिए। अंदर कितने पद हैं? और बाहर का गुणक कितने पदों तक पहुँचा?",
            "ब्रैकेट के बाहर का गुणक अंदर के हर पद से गुणा होता है, केवल पहले से नहीं। पंक्ति {n} में यह अधूरा रह गया।",
            "दूसरी संख्याओं के साथ: 4(y + 3) = 4y + 12 होता है, 4y + 3 नहीं। अब पंक्ति {n} दोबारा लिखिए।",
        ],
    },
    "ROOT_LOSS": {
        "en": [
            "The line before had more solutions than line {n}. How many answers did you have, and how many are left?",
            "Dividing both sides by x throws away the solution x = 0. Factor the expression instead of dividing it.",
            "Different numbers: x² − 5x = 0 becomes x(x − 5) = 0, so x = 0 or x = 5. Dividing by x would have hidden x = 0.",
        ],
        "hi": [
            "पिछली पंक्ति में हल अधिक थे, पंक्ति {n} में कम। कितने उत्तर थे और अब कितने बचे?",
            "दोनों पक्षों को x से भाग देने पर हल x = 0 खो जाता है। भाग देने के बजाय गुणनखंड कीजिए।",
            "दूसरी संख्याओं के साथ: x² − 5x = 0 → x(x − 5) = 0 → x = 0 या x = 5। x से भाग देते तो x = 0 छूट जाता।",
        ],
    },
    "EXPONENT_LAW": {
        "en": [
            "Write the powers out in full. x³·x² means three x's multiplied by two more x's. How many x's altogether?",
            "Products of powers with the same base add their exponents. Powers of powers multiply them. Line {n} used the wrong one.",
            "Different numbers: x³·x² = x⁵, while (x²)³ = x⁶. Check which one line {n} needed.",
        ],
        "hi": [
            "घातों को खोलकर लिखिए। x³·x² का अर्थ है तीन x गुणा दो और x। कुल कितने x हुए?",
            "एक ही आधार वाली घातों का गुणा करने पर घातें जुड़ती हैं। घात पर घात होने पर घातें गुणा होती हैं। पंक्ति {n} में गलत नियम लगा।",
            "दूसरी संख्याओं के साथ: x³·x² = x⁵, जबकि (x²)³ = x⁶। देखिए पंक्ति {n} में कौन-सा चाहिए था।",
        ],
    },
    "ARITHMETIC": {
        "en": [
            "Your algebra is correct. The number on line {n} is not. Recompute it once, slowly.",
            "Only one calculation is wrong; the method is fine. Rewrite line {n} and keep the same structure.",
            "Different numbers, same shape: 17 − 5 = 12, not 22.",
        ],
        "hi": [
            "आपका बीजगणित सही है। पंक्ति {n} की संख्या सही नहीं है। उसे धीरे से एक बार फिर जोड़िए।",
            "केवल एक गणना गलत है; विधि ठीक है। पंक्ति {n} दोबारा लिखिए, ढाँचा वही रखिए।",
            "दूसरी संख्याओं के साथ: 17 − 5 = 12 होता है, 22 नहीं।",
        ],
    },
    "UNIT_SLIP": {
        "en": [
            "Look at line {n} and compare units with {p}: did the question give km/h, g, or mA while the formula expects SI units (m/s, kg, A)?",
            "Convert to SI before computing: divide km/h by 3.6 (or multiply by 5/18) for m/s, divide g by 1000 for kg, and divide mA by 1000 for A.",
            "Different numbers: 36 km/h = 10 m/s, 500 g = 0.5 kg, and 250 mA = 0.25 A. Convert first, then recompute line {n}.",
        ],
        "hi": [
            "पंक्ति {n} और {p} की इकाइयाँ मिलाइए: क्या प्रश्न में किमी/घंटा (km/h), ग्राम (g), या mA दिया है जबकि सूत्र SI इकाई (मी/से, किग्रा, A) माँगता है?",
            "गणना से पहले SI में बदलिए: km/h से m/s के लिए 3.6 से भाग (या 5/18 से गुणा), g से kg के लिए 1000 से भाग, और mA से A के लिए 1000 से भाग कीजिए।",
            "दूसरी संख्याओं के साथ: 36 km/h = 10 m/s, 500 g = 0.5 kg, और 250 mA = 0.25 A। पहले इकाई बदलकर पंक्ति {n} दोबारा कीजिए।",
        ],
    },
    "SIGN_BRACKET": {
        "en": [
            "Look at the minus sign right before the bracket in {p}. Did line {n} flip every term's sign inside the bracket?",
            "A negative sign outside a bracket multiplies every term inside by -1, so -(a - b) becomes -a + b, not -a - b.",
            "Different numbers: 10 - (y - 4) becomes 10 - y + 4, never 10 - y - 4. Now rewrite line {n}.",
        ],
        "hi": [
            "{p} में ब्रैकेट के ठीक पहले लगे ऋण (-) चिह्न को देखिए। क्या पंक्ति {n} में ब्रैकेट के अंदर के हर पद का चिह्न बदला?",
            "ब्रैकेट के बाहर का ऋण चिह्न अंदर के हर पद को -1 से गुणा करता है, इसलिए -(a - b) = -a + b होता है, -a - b नहीं।",
            "दूसरी संख्याओं के साथ: 10 - (y - 4) = 10 - y + 4 होता है, 10 - y - 4 नहीं। अब पंक्ति {n} दोबारा लिखिए।",
        ],
    },
    "LIKE_TERMS": {
        "en": [
            "Check the terms you combined on line {n} from {p}. Do they actually share the exact same power of the variable?",
            "Only like terms can be combined (for example 3x + 2x = 5x). A variable term and a plain constant cannot merge together.",
            "Different numbers: 4y + 3 stays 4y + 3, never 7y; keep variable terms and constants separate when rewriting line {n}.",
        ],
        "hi": [
            "{p} से पंक्ति {n} में आपने जिन पदों को जोड़ा है उन्हें जाँचिए। क्या उनमें चर की घात बिल्कुल समान है?",
            "केवल समान पद ही जुड़ सकते हैं (जैसे 3x + 2x = 5x)। चर वाले पद और अचर संख्या को आपस में नहीं जोड़ा जा सकता।",
            "दूसरी संख्याओं के साथ: 4y + 3 वही रहता है, 7y नहीं बनता; पंक्ति {n} में चर और अचर पदों को अलग रखिए।",
        ],
    },
    "FACTORIZATION": {
        "en": [
            "Multiply the factors you wrote on line {n} back out and compare with {p}. Do the middle term and constant sign both match?",
            "To factor x^2 + bx + c as (x + p)(x + q), the pair (p, q) must add to b and multiply to c with exact signs.",
            "Different numbers: x^2 - 5x + 6 = (x - 2)(x - 3) because (-2) + (-3) = -5 and (-2)*(-3) = +6. Re-check line {n}.",
        ],
        "hi": [
            "पंक्ति {n} के गुणनखंडों को वापस गुणा करके {p} से मिलाइए। क्या बीच वाला पद और अचर का चिह्न दोनों मेल खाते हैं?",
            "x^2 + bx + c = (x + p)(x + q) के लिए सही चिह्नों के साथ p + q = b और p * q = c होना चाहिए।",
            "दूसरी संख्याओं के साथ: x^2 - 5x + 6 = (x - 2)(x - 3), क्योंकि (-2)+(-3) = -5 और (-2)*(-3) = +6। अब पंक्ति {n} फिर जाँचिए।",
        ],
    },
    "QUAD_FORMULA_SIGN": {
        "en": [
            "Look at line {n} against {p}: check the signs of -b and b^2 - 4ac when substituting into the quadratic formula.",
            "If b is negative, -b turns positive (-(-b) = +b), and (-b)^2 is always positive. Also check whether 4ac is subtracted properly.",
            "Different numbers: for x^2 - 3x - 4 = 0, a = 1, b = -3, c = -4, so -b = +3 and b^2 - 4ac = 9 - (-16) = 25. Recompute line {n}.",
        ],
        "hi": [
            "{p} की तुलना में पंक्ति {n} देखिए: द्विघात सूत्र में मान रखते समय -b और b^2 - 4ac के चिह्नों की जाँच कीजिए।",
            "यदि b ऋणात्मक है, तो -b धनात्मक (-(-b) = +b) हो जाता है और (-b)^2 सदा धनात्मक होता है। साथ ही 4ac के घटाव का चिह्न जाँचिए।",
            "दूसरी संख्याओं के साथ: x^2 - 3x - 4 = 0 में a = 1, b = -3, c = -4, इसलिए -b = +3 और b^2 - 4ac = 9 - (-16) = 25। पंक्ति {n} फिर निकालिए।",
        ],
    },
    "ONE_SIDED_OP": {
        "en": [
            "Compare both sides of '=' in line {n} with {p}. Did you apply the operation to both sides or only one side?",
            "An equation stays true like a balance scale only when the same addition, subtraction, multiplication, or division hits both sides.",
            "Different numbers: from 3y + 4 = 19, subtracting 4 from both sides gives 3y = 15 (not 3y = 19). Rebalance line {n}.",
        ],
        "hi": [
            "पंक्ति {n} और {p} में '=' के दोनों पक्षों की तुलना कीजिए। क्या आपने संक्रिया दोनों ओर की या केवल एक तरफ?",
            "समीकरण तराजू की तरह तभी संतुलित रहता है जब जोड़, घटाव, गुणा या भाग दोनों पक्षों पर समान रूप से किया जाए।",
            "दूसरी संख्याओं के साथ: 3y + 4 = 19 में दोनों पक्षों से 4 घटाने पर 3y = 15 मिलता है (19 नहीं)। पंक्ति {n} को दोनों तरफ संतुलित कीजिए।",
        ],
    },
    "UNCLASSIFIED": {
        "en": [
            "Line {n} is not equivalent to {p}. They stop agreeing somewhere — find the smallest change between them.",
            "Take one number that makes the previous line true, and substitute it into this line by hand. One will hold and the other will not.",
            "Substitution is the test: if one value satisfies one line and not the other, the two lines are different problems.",
        ],
        "hi": [
            "पंक्ति {n} {p} के समतुल्य नहीं है। दोनों कहीं अलग हो जाती हैं — सबसे छोटा अंतर खोजिए।",
            "कोई एक ऐसी संख्या लीजिए जो पिछली पंक्ति को सही बनाती है, और उसे इस पंक्ति में हाथ से रखिए। एक सही उतरेगी, दूसरी नहीं।",
            "प्रतिस्थापन ही परीक्षा है: एक मान एक पंक्ति को संतुष्ट करे और दूसरी को नहीं, तो दोनों अलग प्रश्न हैं।",
        ],
    },
}

STICKY_PREFIX = {
    "en": "You have lost a sign here {count} times before. Slow down on this one.",
    "hi": "यहाँ आप {count} बार चिह्न की गलती कर चुके हैं। इस बार धीरे चलिए।",
}


def build_hint(code: str, rung: int, break_index: int | None, lang: str = "en",
               sticky_count: int = 0) -> dict:
    """Return one rung of the ladder. ``rung`` is 1-based and clamped to 1..3."""
    ladder = LADDER.get(code, LADDER["UNCLASSIFIED"])
    lines = ladder.get(lang, ladder["en"])
    rung = max(1, min(3, rung))
    # No witness value is ever formatted into a hint: the one number that
    # distinguishes two non-equivalent lines is a root, and a hint that names
    # it is a slower answer.
    if break_index is None:
        previous = "?"
    elif break_index == 0:
        previous = "the problem statement" if lang == "en" else "मूल प्रश्न"
    else:
        previous = f"line {break_index}" if lang == "en" else f"पंक्ति {break_index}"
    text = lines[rung - 1].format(
        n=(break_index + 1) if break_index is not None else "?",
        p=previous,
    )
    prefix = ""
    if sticky_count >= 2 and rung >= 2 and code == "SIGN_MOVE":
        prefix = STICKY_PREFIX.get(lang, STICKY_PREFIX["en"]).format(count=sticky_count)

    return {
        "code": code,
        "rung": rung,
        "of": 3,
        "title": CODE_INFO.get(code, CODE_INFO["UNCLASSIFIED"])["en" if lang == "en" else "hi"],
        "text": text,
        "prefix": prefix,
        "concept": CODE_INFO.get(code, CODE_INFO["UNCLASSIFIED"])["concept_" + (lang if lang in ("en", "hi") else "en")],
        "answer_withheld": True,
    }


def closing_hint(lang: str = "en") -> str:
    return {
        "en": "That is the last hint. Read line {n} once more and submit what you think is right.",
        "hi": "यह अंतिम संकेत है। पंक्ति {n} को एक बार फिर पढ़िए और अपना उत्तर भेजिए।",
    }.get(lang, "That is the last hint.")


def no_break_hint(lang: str = "en", concluded: bool = True) -> dict:
    """There is no arithmetic mistake to coach. Say so, and point at what is next."""
    if concluded:
        text_en = (
            "Every line is equivalent to the one before it, and your final line states "
            "the verified root. Nothing to correct here. Take the transfer check and try "
            "a fresh problem with the same idea."
        )
        text_hi = (
            "हर पंक्ति अपने पिछली पंक्ति के समतुल्य है, और आपकी अंतिम पंक्ति सत्यापित मूल "
            "बताती है। यहाँ सुधारने को कुछ नहीं है। अब उसी विचार वाला नया प्रश्न कीजिए।"
        )
        title_en, title_hi = "No break found", "कोई गलती नहीं मिली"
        concept_en = "verified by substitution, not by a model"
        concept_hi = "प्रतिस्थापन से सत्यापित, किसी मॉडल से नहीं"
    else:
        text_en = (
            "Every line you wrote is equivalent to the one before it, so the algebra is "
            "sound so far. Finish it: write the solution as x = ... and submit that line."
        )
        text_hi = (
            "आपकी हर पंक्ति अपने पिछली पंक्ति के समतुल्य है, इसलिए बीजगणित अब तक सही है। "
            "अब अंतिम पंक्ति x = ... के रूप में लिखकर भेजिए।"
        )
        title_en, title_hi = "No break - not finished", "कोई गलती नहीं - अधूरा"
        concept_en = "the next line has to state the value"
        concept_hi = "अगली पंक्ति में मान लिखना है"

    return {
        "code": "NONE",
        "rung": 3,
        "of": 3,
        "title": title_en if lang == "en" else title_hi,
        "text": text_en if lang == "en" else text_hi,
        "prefix": "",
        "concept": concept_en if lang == "en" else concept_hi,
        "answer_withheld": True,
        "narrator": {"text": "", "source": "template", "llm": False},
    }
