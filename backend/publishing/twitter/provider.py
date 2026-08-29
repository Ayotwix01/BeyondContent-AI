import os
from ..base import BaseProvider
from ..http import post_json

class TwitterProvider(BaseProvider):
    platform = "twitter"
    def authorization_url(self, state): return "https://twitter.com/i/oauth2/authorize?response_type=code&client_id=%s&redirect_uri=%s&scope=tweet.read%%20tweet.write%%20users.read&state=%s" % (os.getenv("X_CLIENT_ID", ""), os.getenv("X_REDIRECT_URI", ""), state)
    def exchange_code(self, code): raise NotImplementedError("X token exchange requires configured OAuth credentials.")
    def account_info(self, access_token): raise NotImplementedError("X account lookup requires configured OAuth credentials.")
    def publish(self, access_token, content): return post_json("https://api.twitter.com/2/tweets", access_token, {"text":content["text"]})
