class VisualPlanner:
    def plan(self, script):
        return [{"type":"animated_text", "text": sentence.strip()} for sentence in script.split(".") if sentence.strip()]
