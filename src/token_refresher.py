import requests
import logging
import base64
from nacl import encoding, public
from src.config import Config

logger = logging.getLogger(__name__)

class TokenRefresher:
    def __init__(self):
        self.access_token = Config.IG_ACCESS_TOKEN
        self.gh_pat = Config.GH_PAT
        self.repo = os.getenv("GITHUB_REPOSITORY") # Set by GA automatically

    def refresh_token(self):
        url = "https://graph.instagram.com/refresh_access_token"
        params = {
            "grant_type": "ig_refresh_token",
            "access_token": self.access_token
        }
        resp = requests.get(url, params=params)
        resp.raise_for_status()
        new_token = resp.json()['access_token']
        logger.info("Instagram access token refreshed.")
        self._update_github_secret("IG_ACCESS_TOKEN", new_token)

    def _update_github_secret(self, secret_name: str, new_value: str):
        if not self.gh_pat or not self.repo:
            logger.warning("GH_PAT or GITHUB_REPOSITORY not set. Skipping secret update.")
            return

        # Get public key
        key_url = f"https://api.github.com/repos/{self.repo}/actions/secrets/public-key"
        headers = {"Authorization": f"token {self.gh_pat}"}
        key_resp = requests.get(key_url, headers=headers)
        key_resp.raise_for_status()
        public_key = key_resp.json()

        # Encrypt secret
        encrypted_value = self._encrypt(public_key['key'], new_value)

        # Update secret
        secret_url = f"https://api.github.com/repos/{self.repo}/actions/secrets/{secret_name}"
        payload = {
            "encrypted_value": encrypted_value,
            "key_id": public_key['key_id']
        }
        resp = requests.put(secret_url, json=payload, headers=headers)
        resp.raise_for_status()
        logger.info(f"GitHub secret {secret_name} updated successfully.")

    def _encrypt(self, public_key: str, secret_value: str) -> str:
        public_key = public.PublicKey(public_key.encode("utf-8"), encoding.Base64Encoder())
        sealed_box = public.SealedBox(public_key)
        encrypted = sealed_box.encrypt(secret_value.encode("utf-8"))
        return base64.b64encode(encrypted).decode("utf-8")

if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    load_dotenv()
    refresher = TokenRefresher()
    refresher.refresh_token()
