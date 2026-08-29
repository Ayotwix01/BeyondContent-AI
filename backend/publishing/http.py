import requests
from .base import ProviderError, PublishResult

def post_json(url, token, payload):
    try: response = requests.post(url, json=payload, headers={"Authorization": f"Bearer {token}"}, timeout=20)
    except requests.RequestException as exc: raise ProviderError("The platform could not be reached.") from exc
    if not response.ok: raise ProviderError(f"Platform API returned HTTP {response.status_code}.")
    data = response.json()
    external_id = data.get("id") or data.get("urn") or data.get("data", {}).get("publish_id")
    if not external_id: raise ProviderError("The platform did not confirm publication.")
    return PublishResult(str(external_id), data)
