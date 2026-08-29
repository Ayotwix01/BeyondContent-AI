import os
from urllib.parse import urlencode
import requests
from ..base import BaseProvider
from ..base import ProviderError

class YouTubeProvider(BaseProvider):
    platform = "youtube"
    def authorization_url(self, state): return "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode({"client_id":os.getenv("GOOGLE_CLIENT_ID", ""), "redirect_uri":os.getenv("GOOGLE_REDIRECT_URI", ""), "response_type":"code", "access_type":"offline", "prompt":"consent", "scope":"https://www.googleapis.com/auth/youtube.readonly", "state":state})
    def exchange_code(self, code, state=None):
        try: response = requests.post("https://oauth2.googleapis.com/token", data={"code":code, "client_id":os.getenv("GOOGLE_CLIENT_ID", ""), "client_secret":os.getenv("GOOGLE_CLIENT_SECRET", ""), "redirect_uri":os.getenv("GOOGLE_REDIRECT_URI", ""), "grant_type":"authorization_code"}, timeout=20)
        except requests.RequestException as exc: raise ProviderError("Google could not be reached.") from exc
        if not response.ok: raise ProviderError("Google rejected the authorization code.")
        data = response.json()
        if not data.get("access_token"): raise ProviderError("Google did not return an access token.")
        return data
    def account_info(self, access_token):
        try: response = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part":"snippet", "mine":"true"}, headers={"Authorization":f"Bearer {access_token}"}, timeout=20)
        except requests.RequestException as exc: raise ProviderError("YouTube could not be reached.") from exc
        if not response.ok: raise ProviderError("YouTube channel lookup failed.")
        item = response.json().get("items", [{}])[0]
        if not item.get("id"): raise ProviderError("YouTube did not return a channel identifier.")
        return {"id":item["id"], "username":item.get("snippet", {}).get("title", "")}
    def publish(self, access_token, content): raise ProviderError("YouTube publishing requires a video asset.")
