from abc import ABC, abstractmethod

class AssetStorage(ABC):
    @abstractmethod
    def save(self, source_path, destination): raise NotImplementedError

class LocalAssetStorage(AssetStorage):
    def save(self, source_path, destination): return destination
