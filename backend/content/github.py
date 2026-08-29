TRIVIAL = ("lock", "format", "typo", "generated")
def evaluate_activity(summary, changed_files=()):
    lower = summary.lower() + " " + " ".join(changed_files).lower()
    if any(word in lower for word in TRIVIAL): return {"important": False, "score": 0, "reason": "Likely maintenance-only change."}
    return {"important": True, "score": min(1, round(len(summary) / 160, 2)), "reason": "Potentially useful project or learning milestone."}
