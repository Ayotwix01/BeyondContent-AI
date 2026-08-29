import os
from urllib.parse import urlencode
import requests
from ..base import BaseProvider
from ..http import post_json
from ..base import ProviderError

class LinkedInProvider(BaseProvider):
    platform = "linkedin"
    def authorization_url(self, state):
        query = urlencode({"response_type": "code", "client_id": os.getenv("LINKEDIN_CLIENT_ID", ""), "redirect_uri": os.getenv("LINKEDIN_REDIRECT_URI", ""), "scope": "openid profile email w_member_social", "state": state})
        return f"https://www.linkedin.com/oauth/v2/authorization?{query}"
    def exchange_code(self, code, state=None):
        try:
            response = requests.post("https://www.linkedin.com/oauth/v2/accessToken", data={"grant_type": "authorization_code", "code": code, "client_id": os.getenv("LINKEDIN_CLIENT_ID", ""), "client_secret": os.getenv("LINKEDIN_CLIENT_SECRET", ""), "redirect_uri": os.getenv("LINKEDIN_REDIRECT_URI", "")}, timeout=20)
        except requests.RequestException as exc: raise ProviderError("LinkedIn could not be reached.") from exc
        if not response.ok: raise ProviderError("LinkedIn rejected the authorization code.")
        data = response.json(); access_token = data.get("access_token")
        if not access_token: raise ProviderError("LinkedIn did not return an access token.")
        return data
    def account_info(self, access_token):
        try: response = requests.get("https://api.linkedin.com/v2/userinfo", headers={"Authorization": f"Bearer {access_token}"}, timeout=20)
        except requests.RequestException as exc: raise ProviderError("LinkedIn could not be reached.") from exc
        if not response.ok: raise ProviderError("LinkedIn account lookup failed.")
        data = response.json(); user_id = data.get("sub")
        if not user_id: raise ProviderError("LinkedIn did not return an account identifier.")
        return {"id": user_id, "username": data.get("name") or data.get("email", "")}
    def publish(self, access_token, content): return post_json("https://api.linkedin.com/v2/ugcPosts", access_token, {"author": content["author"], "lifecycleState":"PUBLISHED", "specificContent":{"com.linkedin.ugc.ShareContent":{"shareCommentary":{"text":content["text"]},"shareMediaCategory":"NONE"}}, "visibility":{"com.linkedin.ugc.MemberNetworkVisibility":"PUBLIC"}})
