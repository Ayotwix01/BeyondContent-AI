from abc import ABC, abstractmethod

class ProviderError(Exception):
    pass

class PublishResult:
    def __init__(self, external_id, response=None): self.external_id, self.response = external_id, response or {}

class BaseProvider(ABC):
    platform = None
    @abstractmethod
    def authorization_url(self, state): raise NotImplementedError
    @abstractmethod
    def exchange_code(self, code, state=None): raise NotImplementedError
    @abstractmethod
    def account_info(self, access_token): raise NotImplementedError
    @abstractmethod
    def publish(self, access_token, content): raise NotImplementedError
    def refresh_token(self, refresh_token): return None
