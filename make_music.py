
import os
import math
import wave
import struct
import random
import subprocess
from array import array

# Cartoon music settings
SAMPLE_RATE = 22050
DURATION = 30
BPM = 120
BEAT = 60 / BPM

os.makedirs("output", exist_ok=True)

TOTAL = SAMPLE_RATE * DURATION
music = array("f", [0.0]) * TOTAL

def add_note(start, duration, freq, volume=0.2, style="pluck"):
    first = int(start * SAMPLE_RATE)
    count = min(int(duration * SAMPLE_RATE), TOTAL - first)

    if count <= 0:
        return

    for i in range(count):
        t = i / SAMPLE_RATE

        if style == "pluck":
            envelope = (1 - math.exp(-t * 70)) * math.exp(-t * 5)
            sound = (
                math.sin(2 * math.pi * freq * t)
                + 0.35 * math.sin(2 * math.pi * freq * 2 * t)
                + 0.12 * math.sin(2 * math.pi * freq * 3 * t)
            )
        elif style == "bass":
            envelope = min(1, t * 30) * math.exp(-t * 2.5)
            sound = math.sin(2 * math.pi * freq * t)
        else:
            envelope = min(1, t * 15) * math.exp(-t * 3)
            sound = (
                math.sin(2 * math.pi * freq * t)
                + 0.2 * math.sin(2 * math.pi * freq * 2 * t)
            )

        music[first + i] += volume * envelope * sound

def add_drum(start, kind):
    first = int(start * SAMPLE_RATE)
    length = int(0.13 * SAMPLE_RATE)

    for i in range(length):
        pos = first + i
        if pos >= TOTAL:
            break

        t = i / SAMPLE_RATE

        if kind == "kick":
            freq = 100 - 65 * t / 0.13
            sound = math.sin(2 * math.pi * freq * t)
            envelope = math.exp(-t * 25)
        elif kind == "snare":
            sound = random.uniform(-1, 1)
            envelope = math.exp(-t * 28)
        else:
            sound = random.uniform(-1, 1)
            envelope = math.exp(-t * 65)

        music[pos] += 0.13 * sound * envelope

# C major scale
notes = {
    "C": 261.63, "D": 293.66, "E": 329.63,
    "G": 392.00, "A": 440.00, "C2": 523.25,
    "D2": 587.33, "E2": 659.25, "G2": 783.99
}

# Catchy original melody
melody = [
    "E2", "G2", "C2", "G2",
    "A", "G", "E", "D",
    "E2", "G2", "C2", "D2",
    "E2", "D2", "C2", "G",
]

# Repeat melody with small variations
for bar in range(8):
    for step, note in enumerate(melody):
        start = bar * 2 + step * 0.125
        add_note(start, 0.22, notes[note], 0.19, "pluck")

# Happy chord accompaniment
chords = [
    [261.63, 329.63, 392.00],
    [196.00, 246.94, 293.66],
    [174.61, 220.00, 261.63],
    [196.00, 246.94, 293.66],
]

for bar in range(15):
    chord = chords[bar % 4]
    for beat in range(4):
        start = bar * 2 + beat * BEAT
        freq = chord[beat % 3] * 2
        add_note(start, 0.35, freq, 0.055, "pad")

# Bouncy bass
for beat_no in range(int(DURATION / BEAT)):
    start = beat_no * BEAT
    bass_notes = [130.81, 98.00, 87.31, 98.00]
    add_note(start, 0.35, bass_notes[(beat_no // 4) % 4], 0.16, "bass")

# Light cartoon drums
for beat_no in range(int(DURATION / BEAT)):
    start = beat_no * BEAT
    add_drum(start, "kick")

    if beat_no % 4 == 2:
        add_drum(start, "snare")

    add_drum(start + BEAT / 2, "hat")

# Fade in and fade out, then save WAV
fade_time = SAMPLE_RATE
for i in range(TOTAL):
    fade_in = min(1.0, i / fade_time)
    fade_out = min(1.0, (TOTAL - i) / fade_time)
    music[i] *= fade_in * fade_out

peak = max(abs(x) for x in music) or 1
scale = min(1.0, 0.85 / peak)

with wave.open("output/cartoon_music.wav", "wb") as wav:
    wav.setnchannels(1)
    wav.setsampwidth(2)
    wav.setframerate(SAMPLE_RATE)

    for i in range(0, TOTAL, 4096):
        chunk = music[i:i + 4096]
        pcm = array("h", (
            int(max(-1, min(1, x * scale)) * 32767)
            for x in chunk
        ))
        wav.writeframes(pcm.tobytes())

# Mix music with narration
video = "output/final_movie_with_voice.mp4"
output = "output/final_cartoon_movie.mp4"

if not os.path.exists(video):
    raise FileNotFoundError("Narrated video not found: " + video)

subprocess.run([
    "ffmpeg", "-y",
    "-i", video,
    "-i", "output/cartoon_music.wav",
    "-filter_complex",
    "[0:a]volume=1[a];"
    "[1:a]volume=0.18[m];"
    "[a][m]amix=inputs=2:duration=first:dropout_transition=2[aout]",
    "-map", "0:v",
    "-map", "[aout]",
    "-c:v", "copy",
    "-c:a", "aac",
    "-b:a", "192k",
    "-shortest",
    output
], check=True)

print("SUCCESS: Cartoon music added!")
print("Final video:", output)
