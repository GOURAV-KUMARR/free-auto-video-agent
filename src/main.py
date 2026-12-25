import argparse
import asyncio
import logging
import sys
import os
from datetime import datetime
from src.config import Config
from src.llm_client import LLMClient
from src.tts_engine import TTSEngine
from src.video_renderer import VideoRenderer
from src.media_host import MediaHost
from src.instagram_publisher import InstagramPublisher

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def run_pipeline(topic: str = None, publish_mode: str = None):
    if publish_mode:
        Config.PUBLISH_MODE = publish_mode
    
    Config.validate()
    
    logger.info("Starting Reels Pipeline...")
    
    # 1. Generate Script
    llm = LLMClient()
    script = llm.generate_script(topic)
    logger.info(f"Script generated for topic: {script['topic']}")
    
    # 2. Generate TTS Audio
    tts = TTSEngine()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_audio_path = f"data/audio_{timestamp}"
    audio_paths = await tts.generate_scene_audio(script['scenes'], base_audio_path)
    
    # 3. Render Video
    video_path = f"data/reel_{timestamp}.mp4"
    renderer = VideoRenderer()
    renderer.render_video(script['scenes'], audio_paths, video_path)
    
    # 4. Distribution
    if Config.PUBLISH_MODE == "instagram_api":
        host = MediaHost()
        video_url = host.upload_video(video_path)
        
        publisher = InstagramPublisher()
        publisher.publish_reel(video_url, script['caption'])
        
        host.cleanup(os.path.basename(video_path))
    else:
        logger.info(f"Local only mode. Video saved at: {video_path}")

    # Cleanup local audio files
    for path in audio_paths:
        if os.path.exists(path):
            os.remove(path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Automated Reels Pipeline")
    parser.add_argument("--topic", help="Optional topic for the Reel")
    parser.add_argument("--publish-mode", choices=["instagram_api", "local_only"], help="Override publish mode")
    args = parser.parse_args()

    try:
        asyncio.run(run_pipeline(args.topic, args.publish_mode))
    except Exception as e:
        logger.error(f"Pipeline failed: {e}")
        sys.exit(1)
