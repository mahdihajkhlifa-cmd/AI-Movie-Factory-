
import os
import subprocess

VIDEO = "output/final_movie_with_voice.mp4"
OUTPUT = "output/final_cartoon_movie.mp4"

DURATION = 30

os.makedirs("output", exist_ok=True)

if not os.path.exists(VIDEO):
    raise RuntimeError("Voice video not found!")

print("Creating original cartoon background music...")

# Generate an original cheerful instrumental tune
subprocess.run([
    "ffmpeg", "-y", "-loglevel", "error",
    "-f", "lavfi",
    "-i",
    "sine=frequency=523.25:duration=30:sample_rate=44100",
    "-f", "lavfi",
    "-i",
    "sine=frequency=659.25:duration=30:sample_rate=44100",
    "-f", "lavfi",
    "-i",
    "sine=frequency=783.99:duration=30:sample_rate=44100",
    "-filter_complex",
    "[0:a]volume=0.07[a0];"
    "[1:a]volume=0.05[a1];"
    "[2:a]volume=0.04[a2];"
    "[a0][a1][a2]amix=inputs=3:normalize=0,"
    "afade=t=in:st=0:d=2,"
    "afade=t=out:st=27:d=3[music]",
    "-map", "[music]",
    "-c:a", "aac",
    "output/cartoon_music.m4a"
], check=True)

print("Mixing music with narration...")

subprocess.run([
    "ffmpeg", "-y", "-loglevel", "error",
    "-i", VIDEO,
    "-i", "output/cartoon_music.m4a",
    "-filter_complex",
    "[1:a]volume=0.18[music];"
    "[0:a][music]amix=inputs=2:duration=first:"
    "dropout_transition=2[audio]",
    "-map", "0:v:0",
    "-map", "[audio]",
    "-c:v", "copy",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    OUTPUT
], check=True)

print("FINAL CARTOON MOVIE:", OUTPUT)
