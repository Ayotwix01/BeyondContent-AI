import json, os
from .prompts import PLATFORM_INSTRUCTIONS, SYSTEM

class ContentGenerationService:
    platforms = tuple(PLATFORM_INSTRUCTIONS)
    def __init__(self, client=None):
        self.client = client
        if client is None and os.getenv("OPENAI_API_KEY"):
            from openai import OpenAI
            self.client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    def generate(self, profile, activity):
        source = {"profile": {"name": profile.creator_name, "bio": profile.bio, "expertise": profile.expertise, "topics": profile.topics, "audience": profile.target_audience, "tone": profile.preferred_tone, "style": profile.writing_style, "avoid": profile.avoid, "handles": profile.handles}, "activity": {field: getattr(activity, field) for field in ("title", "learned", "built", "problems_solved", "events_attended", "discoveries", "project_updates")}}
        return {platform: self._one(platform, source) for platform in self.platforms}
    def generate_platform(self, profile, activity, platform):
        if platform not in self.platforms:
            raise ValueError("Unsupported platform.")
        source = {"profile": {"name": profile.creator_name, "bio": profile.bio, "expertise": profile.expertise, "topics": profile.topics, "audience": profile.target_audience, "tone": profile.preferred_tone, "style": profile.writing_style, "avoid": profile.avoid, "handles": profile.handles}, "activity": {field: getattr(activity, field) for field in ("title", "learned", "built", "problems_solved", "events_attended", "discoveries", "project_updates")}}
        return self._one(platform, source)
    def _one(self, platform, source):
        if not self.client: return self._fallback(platform, source["activity"])
        response = self.client.chat.completions.create(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0.7, response_format={"type":"json_object"}, messages=[{"role":"system","content":SYSTEM}, {"role":"user","content":json.dumps({"source":source, "task":PLATFORM_INSTRUCTIONS[platform]})}])
        try: return json.loads(response.choices[0].message.content)
        except (ValueError, TypeError, AttributeError) as exc: raise ValueError("The AI returned an invalid response. Please try again.") from exc
    def _fallback(self, platform, activity):
        title = activity["title"] or "A recent learning"
        detail = activity["learned"] or activity["built"] or activity["discoveries"] or "a practical lesson"
        if platform == "linkedin": return {"text": f"Today I worked on {title}.\n\nThe biggest takeaway: {detail}\n\nStill learning, but sharing the process in case it helps someone else."}
        if platform == "twitter": return {"text": f"Working on {title}. Biggest takeaway so far: {detail}"[:280]}
        if platform == "youtube": return {"title": title, "hook": f"Here is what I learned while working on {title}.", "script": f"I spent time on {title}. The key lesson was {detail}. I am still exploring the edges, but this is the practical takeaway I am carrying forward.", "description": detail, "hashtags": ["#learning", "#progress"], "visual_suggestions": ["Show the project, notes, or place", "Add a simple takeaway card"]}
        return {"hook": f"One thing I learned from {title}.", "script": f"I worked on {title}, and the main takeaway was {detail}. Sharing the process while I keep learning.", "caption": detail, "hashtags": ["#learning", "#sharing"], "visual_suggestions": ["Use a natural introduction", "Show the work, notes, or moment"]}
