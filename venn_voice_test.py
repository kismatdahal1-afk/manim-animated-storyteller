import hashlib
import os
from dotenv import load_dotenv
from elevenlabs.client import ElevenLabs
from manim import *
from mutagen.mp3 import MP3

load_dotenv()

AUDIO_DIR = "audio"
os.makedirs(AUDIO_DIR, exist_ok=True)

api_key = os.environ.get("ELEVENLABS_API_KEY")
client = ElevenLabs(api_key=api_key) if api_key else None

VOICES = {
    "en": os.environ.get("ENGLISH_VOICE_ID", "JBFqnCBsd6RMkjVDRZzb"),
}


def get_voice_audio(text: str, scene_key: str, lang: str = "en") -> str:
    voice_id = VOICES.get(lang) or VOICES["en"]
    digest = hashlib.md5(f"{lang}:{voice_id}:{text}".encode("utf-8")).hexdigest()[:8]
    filepath = os.path.join(AUDIO_DIR, f"{scene_key}_{lang}_{digest}.mp3")

    if not os.path.exists(filepath):
        if not client:
            raise ValueError("ELEVENLABS_API_KEY not found in .env")

        audio_stream = client.text_to_speech.convert(
            text=text,
            voice_id=voice_id,
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
        )
        with open(filepath, "wb") as f:
            for chunk in audio_stream:
                if chunk:
                    f.write(chunk)

    return filepath


class VennVoiceTest(Scene):
    def speak(self, text: str, scene_key: str, lang: str = "en", pad: float = 0.35):
        audio_path = get_voice_audio(text, scene_key, lang=lang)
        duration = MP3(audio_path).info.length
        self.add_sound(audio_path)
        self.wait(duration + pad)

    def construct(self):
        # Scene 1 — Title
        title = Text("Sets and Venn Diagrams", font_size=46)
        self.play(Write(title))
        self.speak("Sets and Venn diagrams.", "scene1", lang="en")
        self.play(FadeOut(title))

        # Scene 2 — Given info
        box = Rectangle(width=6.2, height=3.6, color=BLUE)
        c_math = Circle(radius=1.2, color=YELLOW).shift(LEFT * 0.85)
        c_sci = Circle(radius=1.2, color=GREEN).shift(RIGHT * 0.85)

        lbl_total = Text("Total = 100", font_size=24).next_to(box, UP, buff=0.15)
        lbl_math = Text("Math: 60", font_size=24, color=YELLOW).next_to(c_math, UP, buff=0.1)
        lbl_sci = Text("Science: 40", font_size=24, color=GREEN).next_to(c_sci, UP, buff=0.1)

        self.play(Create(box), Write(lbl_total))
        self.play(Create(c_math), Create(c_sci), Write(lbl_math), Write(lbl_sci))
        self.speak(
            "We have one hundred students: sixty like Math, forty like Science, and ten like neither.",
            "scene2",
            lang="en",
        )