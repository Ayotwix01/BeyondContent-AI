import os
from ..base import BaseProvider
from ..http import post_json

class LinkedInProvider(BaseProvider):
    platform = "linkedin"
    def authorization_url(self, state): return "https://www.linkedin.com/oauth/v2/authorization?response_type=code&client_id=%s&redirect_uri=%s&scope=r_liteprofile%%20w_member_social&state=%s" % (os.getenv("LINKEDIN_CLIENT_ID", ""), os.getenv("LINKEDIN_REDIRECT_URI", ""), state)
    def exchange_code(self, code): raise NotImplementedError("LinkedIn token exchange requires configured OAuth credentials.")
    def account_info(self, access_token): raise NotImplementedError("LinkedIn account lookup requires configured OAuth credentials.")
    def publish(self, access_token, content): return post_json("https://api.linkedin.com/v2/ugcPosts", access_token, {"author": content["author"], "lifecycleState":"PUBLISHED", "specificContent":{"com.linkedin.ugc.ShareContent":{"shareCommentary":{"text":content["text"]},"shareMediaCategory":"NONE"}}, "visibility":{"com.linkedin.ugc.MemberNetworkVisibility":"PUBLIC"}})
