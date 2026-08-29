from .captions import caption_timing
from .script import normalize_script
from .visuals import VisualPlanner
from .voice import MockVoiceProvider

class VideoPipeline:
    def __init__(self, voice=None, visual_planner=None, renderer=None, storage=None):
        self.voice, self.visual_planner, self.renderer, self.storage = voice or MockVoiceProvider(), visual_planner or VisualPlanner(), renderer, storage
    def prepare(self, content, output_path=""):
        script = normalize_script(content); visuals = self.visual_planner.plan(script); captions = caption_timing(script)
        narration = self.voice.synthesize(script, output_path + ".wav")
        return {"script": script, "narration": narration, "visuals": visuals, "captions": captions, "status": "READY" if self.renderer is None else "GENERATING"}
