
import os
import json
import subprocess
import sys

# Young, cheerful English voice
VOICE = "en-US-AnaNeural"

VIDEO = "output/final_movie.mp4"
AUDIO_DIR = "output/audio_parts"
OUTPUT = "output/final_movie_with_voice.mp4"

os.makedirs(AUDIO_DIR, exist_ok=True)

with open("output/story.json", encoding="utf-8") as file:
    story = json.load(file)

scenes = story.get("scenes", [])

if not scenes:
    raise RuntimeError("No scenes found in story.json")

audio_files = []

for scene in scenes:
    number = scene["number"]
    narration = scene.get("narration", "").strip()

    if not narration:
        raise RuntimeError(
            f"Missing narration for scene {number}"
        )

    mp3 = f"{AUDIO_DIR}/voice_{number}.mp3"
    wav = f"{AUDIO_DIR}/voice_{number}.wav"

    print(f"Generating cheerful voice for scene {number}...")

    subprocess.run([
        sys.executable, "-m", "edge_tts",
        "--voice", VOICE,
        "--rate", "+8%",
        "--pitch", "+5Hz",
        "--text", narration,
        "--write-media", mp3
    ], check=True)

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", mp3,
        "-af", "apad,atrim=duration=5",
        "-ar", "48000",
        "-ac", "2",
        "-c:a", "pcm_s16le",
        wav
    ], check=True)

    audio_files.append(wav)

list_file = f"{AUDIO_DIR}/audio_list.txt"

with open(list_file, "w", encoding="utf-8") as file:
    for audio in audio_files:
        file.write(
            f"file '{os.path.abspath(audio)}'\n"
        )

full_audio = f"{AUDIO_DIR}/full_voice.wav"

subprocess.run([
    "ffmpeg", "-y", "-loglevel", "error",
    "-f", "concat",
    "-safe", "0",
    "-i", list_file,
    "-c:a", "pcm_s16le",
    full_audio
], check=True)

if not os.path.exists(VIDEO):
    raise RuntimeError("Video file not found!")

print("Adding voice to movie...")

subprocess.run([
    "ffmpeg", "-y", "-loglevel", "error",
    "-i", VIDEO,
    "-i", full_audio,
    "-map", "0:v:0",
    "-map", "1:a:0",
    "-c:v", "copy",
    "-c:a", "aac",
    "-b:a", "128k",
    "-shortest",
    OUTPUT
], check=True)

print("FINAL MOVIE WITH VOICE:", OUTPUT)
