import re

UNSUPPORTED = re.compile(r"\b(I built|I achieved|we grew|increased by|saved)\b", re.I)
def review_content(body, source_text):
    text = " ".join(str(v) for v in body.values() if isinstance(v, str))
    unsupported = bool(UNSUPPORTED.search(text)) and not any(token.lower() in source_text.lower() for token in ("built", "achieved", "grew", "increased", "saved"))
    return {"pass": not unsupported, "issues": ["Potential unsupported claim; verify against the activity."] if unsupported else [], "principles": ["accuracy", "authenticity", "usefulness"]}
