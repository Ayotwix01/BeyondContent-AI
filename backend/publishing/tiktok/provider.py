import os
from ..base import BaseProvider

class TikTokProvider(BaseProvider):
    platform = "tiktok"
    def authorization_url(self, state): return "https://www.tiktok.com/v2/auth/authorize/?client_key=%s&response_type=code&scope=user.info.basic,video.publish&redirect_uri=%s&state=%s" % (os.getenv("TIKTOK_CLIENT_KEY", ""), os.getenv("TIKTOK_REDIRECT_URI", ""), state)
    def exchange_code(self, code): raise NotImplementedError("TikTok token exchange requires configured application review.")
    def account_info(self, access_token): raise NotImplementedError("TikTok account lookup requires configured application review.")
    def publish(self, access_token, content): raise NotImplementedError("TikTok direct publishing depends on approved Content Posting API access.")
