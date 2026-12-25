import json
import logging
import os
import requests
from typing import List, Dict, Optional
from src.config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LLMClient:
    def __init__(self):
        self.history_file = Config.HISTORY_FILE

    def _get_used_topics(self) -> List[str]:
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r') as f:
                    return json.load(f)
            except:
                return []
        return []

    def _save_topic(self, topic: str):
        topics = self._get_used_topics()
        topics.append(topic)
        with open(self.history_file, 'w') as f:
            json.dump(topics, f)

    def generate_script(self, topic: Optional[str] = None) -> Dict:
        used_topics = self._get_used_topics()
        
        prompt = f"""
        Generate a structured JSON script for a 45-60 second vertical (9:16) animated explainer Reel.
        Topic: {topic if topic else 'A trending tech or science fact'}
        Recently used topics (AVOID THESE): {', '.join(used_topics[-10:])}

        Return ONLY a JSON object with the following structure:
        {{
            "topic": "The final topic name",
            "hook": "Compelling hook line",
            "scenes": [
                {{
                    "narration": "Concise scene narration (approx 8-10 seconds)",
                    "on_screen_text": "Main text to show on screen",
                    "visual_keyword": "Keyword for background visual/style",
                    "bg_color": "Hex color code (modern dark/gradient style)"
                }},
                ... (5-7 scenes total)
            ],
            "caption": "Instagram caption with relevant hashtags"
        }}
        """

        # Fallback chain
        methods = [
            (self._call_groq, Config.GROQ_API_KEY),
            (self._call_gemini, Config.GEMINI_API_KEY),
            (self._call_openrouter, Config.OPENROUTER_API_KEY)
        ]

        for method, api_key in methods:
            if api_key:
                try:
                    result = method(prompt, api_key)
                    if result:
                        self._save_topic(result['topic'])
                        return result
                except Exception as e:
                    logger.warning(f"Method {method.__name__} failed: {e}")
        
        raise Exception("All LLM fallback methods failed.")

    def _call_groq(self, prompt: str, api_key: str) -> Dict:
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        payload = {
            "model": "llama-3.3-70b-versatile",
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"}
        }
        resp = requests.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        return json.loads(resp.json()['choices'][0]['message']['content'])

    def _call_gemini(self, prompt: str, api_key: str) -> Dict:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"}
        }
        resp = requests.post(url, json=payload)
        resp.raise_for_status()
        content = resp.json()['candidates'][0]['content']['parts'][0]['text']
        return json.loads(content)

    def _call_openrouter(self, prompt: str, api_key: str) -> Dict:
        url = "https://openrouter.ai/api/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {api_key}",
            "HTTP-Referer": "https://github.com/GOURAV-KUMARR/free-auto-video-agent",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "meta-llama/llama-3.3-70b-instruct:free",
            "messages": [{"role": "user", "content": prompt}],
            "response_format": {"type": "json_object"}
        }
        resp = requests.post(url, json=payload, headers=headers)
        resp.raise_for_status()
        return json.loads(resp.json()['choices'][0]['message']['content'])
