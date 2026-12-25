import os
import textwrap
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageColor

# Pillow 10+ compatibility patch for MoviePy 1.0.3
if not hasattr(Image, "ANTIALIAS"):
    Image.ANTIALIAS = Image.Resampling.LANCZOS

from moviepy.editor import ImageClip, AudioFileClip, concatenate_videoclips


class VideoRenderer:
    def __init__(self, width: int = 1080, height: int = 1920, fps: int = 30):
        self.width = width
        self.height = height
        self.fps = fps

    def _parse_color(self, color_val, default=(18, 20, 32)):
        if isinstance(color_val, (tuple, list)) and len(color_val) >= 3:
            try:
                return tuple(int(c) for c in color_val[:3])
            except Exception:
                return default
        if isinstance(color_val, str):
            try:
                rgb = ImageColor.getrgb(color_val.strip())
                # Keep background dark enough for readable white text
                if sum(rgb) > 550:
                    return default
                return rgb
            except Exception:
                return default
        return default

    def _get_font(self, size: int):
        font_paths = [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        ]
        for path in font_paths:
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
        return ImageFont.load_default()

    def _create_scene_frame(self, text: str, bg_color, scene_idx: int, total_scenes: int):
        rgb = self._parse_color(bg_color)
        img = Image.new("RGB", (self.width, self.height), color=rgb)
        draw = ImageDraw.Draw(img)

        # Subtle dark overlay card for crisp readability
        card_margin = 70
        draw.rounded_rectangle(
            [card_margin, 380, self.width - card_margin, self.height - 380],
            radius=40,
            fill=(0, 0, 0),
            outline=(255, 255, 255),
            width=3,
        )

        # Wrap and center text
        font = self._get_font(68)
        wrapped = textwrap.fill(str(text).strip(), width=20)
        bbox = draw.multiline_textbbox((0, 0), wrapped, font=font, align="center", spacing=20)
        text_w = bbox[2] - bbox[0]
        text_h = bbox[3] - bbox[1]
        x = (self.width - text_w) // 2
        y = (self.height - text_h) // 2
        draw.multiline_text((x, y), wrapped, font=font, fill=(255, 255, 255), align="center", spacing=20)

        # Progress bar at bottom
        bar_y = self.height - 140
        bar_w = self.width - 160
        progress = (scene_idx + 1) / max(total_scenes, 1)
        draw.rounded_rectangle([80, bar_y, 80 + bar_w, bar_y + 20], radius=10, fill=(60, 60, 80))
        draw.rounded_rectangle([80, bar_y, 80 + int(bar_w * progress), bar_y + 20], radius=10, fill=(0, 210, 255))

        return np.array(img)

    def render_video(self, scenes: list, audio_paths: list, output_path: str):
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        clips = []
        audio_clips = []
        total = len(scenes)

        try:
            for idx, (scene, audio_path) in enumerate(zip(scenes, audio_paths)):
                audio = AudioFileClip(audio_path)
                audio_clips.append(audio)
                text = scene.get("on_screen_text") or scene.get("narration") or ""
                bg_color = scene.get("bg_color", "#121420")
                frame = self._create_scene_frame(text, bg_color, idx, total)
                clip = ImageClip(frame).set_duration(audio.duration).set_audio(audio)
                clips.append(clip)

            final = concatenate_videoclips(clips, method="compose")
            final.write_videofile(
                output_path,
                fps=self.fps,
                codec="libx264",
                audio_codec="aac",
                preset="fast",
                ffmpeg_params=["-crf", "24", "-movflags", "+faststart"],
                logger=None,
            )
            final.close()
        finally:
            for c in clips:
                c.close()
            for a in audio_clips:
                a.close()
