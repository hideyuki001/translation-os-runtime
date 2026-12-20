"""Exact-pair admission and a small, offline annotation comparator."""
from datetime import date
import hashlib
import json
from pathlib import Path
import re

DATA = Path(__file__).with_name("pairs.json")
PIN = "ab63e682d50c2d4b7ae0092cf86f142387a806837109a5e55d706ac5cbfc97f4"

# Closed vocabulary for manually selected spans. No sentence analysis.
LEXICON = {
    "modality": {"may": "possible", "可能性がある": "possible", "再点灯する": "asserted"},
    "polarity": {"not": "negative", "開いている": "positive", "開いていない": "negative"},
    "reference": {"they": "unresolved", "彼": "masculine singular"},
    "roles": {"Nadia": "Nadia", "ナディア": "Nadia", "Leo": "Leo", "レオ": "Leo"},
    "coverage": {"light levels": "light", "光量": "light", "pressure": "pressure",
                 "圧力": "pressure", "sketch": "sketch", "写生画": "sketch",
                 "昨日": "yesterday", "yesterday": "yesterday"},
}


def span(text, token):
    if not isinstance(token, str) or not token.strip() or text.find(token) < 0 or text.find(token) != text.rfind(token):
        raise ValueError("Missing or ambiguous anchor")
    start = text.index(token)
    return dict(status="EXACT_SPAN", text=token, start=start, end=start + len(token))


def normalize(kind, token):
    if kind == "percent":
        if not re.fullmatch(r"[0-9]+[%％]", token):
            raise ValueError("Invalid percentage")
        return int(token[:-1])
    if kind == "date":
        if not re.fullmatch(r"[0-9]{4}(?:-[0-9]{2}-[0-9]{2}|年[0-9]{1,2}月[0-9]{1,2}日)", token):
            raise ValueError("Invalid date")
        return date(*map(int, re.findall(r"[0-9]+", token))).isoformat()
    return LEXICON[kind][token]


def compare(row):
    """Compare a trusted annotation. Only verify() admits user input."""
    kind = row["kind"]
    left, right = row["source"], row["target"]
    src, tgt = row["source_text"], row["target_text"]
    checks = []

    def record(rule, a, b, x, y, mismatch):
        decision = "PASS" if x == y else "REJECT"
        if rule == "reference" and x == "unresolved":
            decision = "HOLD"
        checks.append(dict(
            issue_id=rule, category=rule, title=decision,
            explanation="The annotated values agree." if decision == "PASS" else mismatch,
            source_evidence=span(src, a) if a is not None else dict(status="NO_SOURCE_CORRESPONDENCE"),
            target_evidence=span(tgt, b) if b is not None else dict(status="NO_TARGET_REALIZATION"),
            technical_evidence=dict(rule_id=rule, source_value=x, target_value=y)))

    if kind == "coverage":
        def concepts(tokens):
            if not isinstance(tokens, list) or not tokens:
                raise ValueError("Missing concepts")
            mapping = {normalize(kind, t): t for t in tokens}
            if len(mapping) != len(tokens):
                raise ValueError("Duplicate concept")
            return mapping

        source, target = concepts(left), concepts(right)
        for key in sorted(source.keys() | target.keys()):
            rule = "addition" if key not in source else "omission" if key not in target else "coverage"
            record(rule, source.get(key), target.get(key),
                   key if key in source else None, key if key in target else None,
                   "No source support for this detail." if key not in source else "A source detail is missing.")
    elif kind in ("roles", "quantity"):
        fields = ("sender", "recipient") if kind == "roles" else ("percent", "date")
        for side in (left, right):
            if not isinstance(side, dict) or set(side) != set(fields):
                raise ValueError("Incomplete fields")
            if kind == "roles" and len({normalize(kind, t) for t in side.values()}) != 2:
                raise ValueError("Overlapping participants")
        for field in fields:
            key = kind if kind == "roles" else field
            a, b = left[field], right[field]
            record(field, a, b, normalize(key, a), normalize(key, b), f"The {field} changed.")
    else:
        reason = {
            "modality": "The source allows a possibility. The translation asserts the event.",
            "polarity": "The translation changes the polarity of the statement.",
            "reference": "The source leaves the referent unresolved. A human must review the pronoun choice.",
        }[kind]
        record(kind, left, right, normalize(kind, left), normalize(kind, right), reason)
    return checks


def result(reason, checks=()):
    statuses = [c["title"] for c in checks]
    decision = next((d for d in ("REJECT", "HOLD", "PASS") if d in statuses), "NOT_VERIFIED")
    summary = {
        "PASS": "No issue found within the displayed checks. Other aspects remain unchecked.",
        "REJECT": "A material discrepancy was found within the displayed checks.",
        "HOLD": "Human interpretation is required. No approval has been recorded.",
        "NOT_VERIFIED": reason,
    }[decision]
    return dict(decision=decision, decision_label=decision.replace("_", " "), summary=summary,
                issue_count=sum(s != "PASS" for s in statuses) if checks else None,
                checks=list(checks), technical_metadata=dict(scope="Exact synthetic pairs", reason=reason))


def unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError("Duplicate field")
    return obj


def verify(source, target):
    if any(not isinstance(t, str) or not t.strip() or len(t) > 10000 for t in (source, target)):
        return result("Invalid text.")
    try:
        rows = json.loads(DATA.read_bytes(), object_pairs_hook=unique)
        for row in rows:
            row.pop("case_id", None)
            row.pop("relation", None)
        digest = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
        if digest != PIN:
            return result("Annotation integrity check failed.")
        for row in rows:
            if (source, target) == (row["source_text"], row["target_text"]):
                return result("Compared manual annotations.", compare(row))
        return result("No registered annotation for this exact pair.")
    except (OSError, ValueError, TypeError, KeyError, AttributeError, RecursionError):
        return result("Annotations unavailable or invalid.")
