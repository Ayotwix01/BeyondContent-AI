def normalize_script(content):
    return content.get("script") or content.get("text") or content.get("caption", "")
