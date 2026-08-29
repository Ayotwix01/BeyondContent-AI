from abc import ABC, abstractmethod

class VideoRenderer(ABC):
    @abstractmethod
    def render(self, narration, visuals, captions, output_path): raise NotImplementedError

class FfmpegRenderer(VideoRenderer):
    def render(self, narration, visuals, captions, output_path):
        raise NotImplementedError("FFmpeg rendering requires a configured media runtime.")
