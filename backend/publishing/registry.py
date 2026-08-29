from .linkedin.provider import LinkedInProvider
from .twitter.provider import TwitterProvider
from .youtube.provider import YouTubeProvider
from .tiktok.provider import TikTokProvider

PROVIDERS = {p.platform: p for p in (LinkedInProvider(), TwitterProvider(), YouTubeProvider(), TikTokProvider())}

def get_provider(platform):
    try: return PROVIDERS[platform]
    except KeyError as exc: raise ValueError("Unsupported publishing platform.") from exc
