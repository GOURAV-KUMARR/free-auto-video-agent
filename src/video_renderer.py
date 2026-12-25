import os
import logging
from typing import List, Dict
from moviepy.editor import (
    TextClip, ColorClip, CompositeVideoClip, AudioFileClip, concatenate_videoclips
)
from PIL import Image, ImageDraw, ImageFont

logger = logging.getLogger(__name__)

class VideoRenderer:
    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 30):
        self.width = width
        self.height = height
        self.fps = fps

    def create_scene_clip(self, scene: Dict, audio_path: str) -> CompositeVideoClip:
        audio = AudioFileClip(audio_path)
        duration = audio.duration

        # Background
        bg_color = scene.get('bg_color', '#000000')
        background = ColorClip(size=(self.width, self.height), color=self._hex_to_rgb(bg_color)).set_duration(duration)

        # On-screen text (Kinetic Typography style)
        text = scene.get('on_screen_text', '')
        # Using a default font, usually available on Linux. Adjust if needed.
        txt_clip = TextClip(
            text, 
            fontsize=70, 
            color='white', 
            font='Arial-Bold', 
            method='caption', 
            size=(self.width * 0.8, None),
            align='Center'
        ).set_position('center').set_duration(duration)

        # Progress bar
        progress_bar = ColorClip(size=(1, 10), color='white').set_duration(duration)
        progress_bar = progress_bar.resize(lambda t: (self.width * (t / duration), 10))
        progress_bar = progress_bar.set_position(('left', 'bottom'))

        return CompositeVideoClip([background, txt_clip, progress_bar]).set_audio(audio)

    def render_video(self, scenes: List[Dict], audio_paths: List[str], output_path: str):
        clips = []
        for scene, audio_path in zip(scenes, audio_paths):
            clips.append(self.create_scene_clip(scene, audio_path))

        final_video = concatenate_videoclips(clips, method="compose")
        final_video.write_videofile(
            output_path, 
            fps=self.fps, 
            codec="libx264", 
            audio_codec="aac", 
            temp_audiofile="temp-audio.m4a", 
            remove_temp=True,
            ffmpeg_params=["-preset", "fast", "-crf", "24", "-movflags", "+faststart"]
        )
        logger.info(f"Video rendered successfully: {output_path}")

    def _hex_to_rgb(self, hex_color: str):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
