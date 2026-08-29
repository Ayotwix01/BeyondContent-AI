import os
from ..base import BaseProvider

class YouTubeProvider(BaseProvider):
    platform = "youtube"
    def authorization_url(self, state): return "https://accounts.google.com/o/oauth2/v2/auth?client_id=%s&redirect_uri=%s&response_type=code&scope=https://www.googleapis.com/auth/youtube.upload&state=%s" % (os.getenv("GOOGLE_CLIENT_ID", ""), os.getenv("GOOGLE_REDIRECT_URI", ""), state)
    def exchange_code(self, code): raise NotImplementedError("Google token exchange requires configured OAuth credentials.")
    def account_info(self, access_token): raise NotImplementedError("YouTube account lookup requires configured OAuth credentials.")
    def publish(self, access_token, content): raise NotImplementedError("YouTube video upload is prepared for Phase 2 credentials and assets.")
