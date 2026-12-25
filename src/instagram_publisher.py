import time
import requests
import logging
from src.config import Config

logger = logging.getLogger(__name__)

class InstagramPublisher:
    def __init__(self):
        self.user_id = Config.IG_USER_ID
        self.access_token = Config.IG_ACCESS_TOKEN
        self.base_url = "https://graph.instagram.com/v27.0"

    def publish_reel(self, video_url: str, caption: str):
        # Step 1: Create Container
        container_url = f"{self.base_url}/{self.user_id}/media"
        payload = {
            "media_type": "REELS",
            "video_url": video_url,
            "caption": caption,
            "access_token": self.access_token
        }
        resp = requests.post(container_url, data=payload)
        resp.raise_for_status()
        creation_id = resp.json()['id']
        logger.info(f"Reel container created: {creation_id}")

        # Step 2: Poll Status
        for attempt in range(5):
            time.sleep(60)
            status_url = f"{self.base_url}/{creation_id}"
            params = {
                "fields": "status_code",
                "access_token": self.access_token
            }
            status_resp = requests.get(status_url, params=params)
            status_resp.raise_for_status()
            status = status_resp.json().get('status_code')
            logger.info(f"Attempt {attempt + 1}: Status {status}")

            if status == "FINISHED":
                break
            elif status == "PUBLISHED":
                logger.info("Reel already published.")
                return
            elif status in ["ERROR", "EXPIRED"]:
                raise Exception(f"Reel processing failed with status: {status}")
        else:
            raise Exception("Reel processing timed out.")

        # Step 3: Publish
        publish_url = f"{self.base_url}/{self.user_id}/media_publish"
        publish_payload = {
            "creation_id": creation_id,
            "access_token": self.access_token
        }
        publish_resp = requests.post(publish_url, data=publish_payload)
        publish_resp.raise_for_status()
        logger.info("Reel published successfully!")
