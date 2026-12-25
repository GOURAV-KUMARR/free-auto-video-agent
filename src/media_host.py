import requests
import base64
import logging
import os
from src.config import Config

logger = logging.getLogger(__name__)

class MediaHost:
    def __init__(self):
        self.repo = Config.MEDIA_HOST_REPO
        self.token = Config.MEDIA_HOST_TOKEN

    def upload_video(self, file_path: str) -> str:
        filename = os.path.basename(file_path)
        url = f"https://api.github.com/repos/{self.repo}/contents/reels/{filename}"
        
        with open(file_path, "rb") as f:
            content = base64.b64encode(f.read()).decode('utf-8')

        headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        payload = {
            "message": f"Upload reel {filename}",
            "content": content
        }

        resp = requests.put(url, json=payload, headers=headers)
        resp.raise_for_status()
        
        raw_url = f"https://raw.githubusercontent.com/{self.repo}/main/reels/{filename}"
        logger.info(f"Video uploaded to media host: {raw_url}")
        return raw_url

    def cleanup(self, filename: str):
        url = f"https://api.github.com/repos/{self.repo}/contents/reels/{filename}"
        headers = {
            "Authorization": f"token {self.token}",
            "Accept": "application/vnd.github.v3+json"
        }
        
        # Get SHA
        resp = requests.get(url, headers=headers)
        if resp.status_code == 200:
            sha = resp.json()['sha']
            payload = {
                "message": f"Cleanup reel {filename}",
                "sha": sha
            }
            requests.delete(url, json=payload, headers=headers)
            logger.info(f"Cleaned up {filename} from media host")
