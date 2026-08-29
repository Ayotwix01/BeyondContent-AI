import os
from urllib.parse import urlencode
import requests
from ..base import BaseProvider
from ..base import ProviderError

class TikTokProvider(BaseProvider):
    platform = "tiktok"
    def authorization_url(self, state): return "https://www.tiktok.com/v2/auth/authorize/?" + urlencode({"client_key":os.getenv("TIKTOK_CLIENT_KEY", ""), "response_type":"code", "scope":"user.info.basic", "redirect_uri":os.getenv("TIKTOK_REDIRECT_URI", ""), "state":state})
    def exchange_code(self, code, state=None):
        try: response = requests.post("https://open.tiktokapis.com/v2/oauth/token/", data={"client_key":os.getenv("TIKTOK_CLIENT_KEY", ""), "client_secret":os.getenv("TIKTOK_CLIENT_SECRET", ""), "code":code, "grant_type":"authorization_code", "redirect_uri":os.getenv("TIKTOK_REDIRECT_URI", "")}, timeout=20)
        except requests.RequestException as exc: raise ProviderError("TikTok could not be reached.") from exc
        if not response.ok: raise ProviderError("TikTok rejected the authorization code.")
        data = response.json()
        if not data.get("access_token"): raise ProviderError("TikTok did not return an access token.")
        return data
    def account_info(self, access_token):
        try: response = requests.get("https://open.tiktokapis.com/v2/user/info/", params={"fields":"open_id,display_name"}, headers={"Authorization":f"Bearer {access_token}"}, timeout=20)
        except requests.RequestException as exc: raise ProviderError("TikTok could not be reached.") from exc
        if not response.ok: raise ProviderError("TikTok account lookup failed.")
        data = response.json().get("data", {}).get("user", {})
        if not data.get("open_id"): raise ProviderError("TikTok did not return an account identifier.")
        return {"id":data["open_id"], "username":data.get("display_name", "")}
    def publish(self, access_token, content): raise ProviderError("TikTok publishing requires approved video posting access and a video asset.")
