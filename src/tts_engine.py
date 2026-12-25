import asyncio
import edge_tts
import logging
from typing import List, Dict

logger = logging.getLogger(__name__)

class TTSEngine:
    def __init__(self, voice: str = "en-US-AndrewNeural"):
        self.voice = voice

    async def generate_audio(self, text: str, output_path: str):
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(output_path)
        logger.info(f"Generated TTS audio: {output_path}")

    async def generate_scene_audio(self, scenes: List[Dict], base_path: str) -> List[str]:
        audio_paths = []
        for i, scene in enumerate(scenes):
            path = f"{base_path}_scene_{i}.mp3"
            await self.generate_audio(scene['narration'], path)
            audio_paths.append(path)
        return audio_paths
