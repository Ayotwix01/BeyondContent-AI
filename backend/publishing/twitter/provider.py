import base64
import hashlib
import os
from urllib.parse import urlencode
import requests
from ..base import BaseProvider
from ..http import post_json
from ..base import ProviderError

class TwitterProvider(BaseProvider):
    platform = "twitter"
    def _verifier(self, state): return base64.urlsafe_b64encode(hashlib.sha256(state.encode()).digest()).decode().rstrip("=")
    def authorization_url(self, state): return "https://twitter.com/i/oauth2/authorize?" + urlencode({"response_type":"code", "client_id":os.getenv("X_CLIENT_ID", ""), "redirect_uri":os.getenv("X_REDIRECT_URI", ""), "scope":"tweet.read tweet.write users.read offline.access", "state":state, "code_challenge":self._verifier(state), "code_challenge_method":"S256"})
    def exchange_code(self, code, state=None):
        try: response = requests.post("https://api.twitter.com/2/oauth2/token", data={"code":code, "grant_type":"authorization_code", "client_id":os.getenv("X_CLIENT_ID", ""), "redirect_uri":os.getenv("X_REDIRECT_URI", ""), "code_verifier":self._verifier(state or "")}, auth=(os.getenv("X_CLIENT_ID", ""), os.getenv("X_CLIENT_SECRET", "")), timeout=20)
        except requests.RequestException as exc: raise ProviderError("X could not be reached.") from exc
        if not response.ok: raise ProviderError("X rejected the authorization code.")
        data = response.json()
        if not data.get("access_token"): raise ProviderError("X did not return an access token.")
        return data
    def account_info(self, access_token):
        try: response = requests.get("https://api.twitter.com/2/users/me", headers={"Authorization":f"Bearer {access_token}"}, timeout=20)
        except requests.RequestException as exc: raise ProviderError("X could not be reached.") from exc
        if not response.ok: raise ProviderError("X account lookup failed.")
        data = response.json().get("data", {})
        if not data.get("id"): raise ProviderError("X did not return an account identifier.")
        return {"id":data["id"], "username":data.get("username", "")}
    def publish(self, access_token, content): return post_json("https://api.twitter.com/2/tweets", access_token, {"text":content["text"]})
