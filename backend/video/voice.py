from abc import ABC, abstractmethod

class VoiceProvider(ABC):
    @abstractmethod
    def synthesize(self, script, output_path): raise NotImplementedError

class MockVoiceProvider(VoiceProvider):
    def synthesize(self, script, output_path):
        return {"path": output_path, "duration": max(1, len(script.split()) / 2.5), "provider": "mock"}
