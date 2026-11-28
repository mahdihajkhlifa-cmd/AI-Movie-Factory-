
import os
import re
import glob
import subprocess

IMAGE_DIR = "output/images"
TEMP_DIR = "output/video_parts"
OUTPUT = "output/final_movie.mp4"

os.makedirs(TEMP_DIR, exist_ok=True)

images = glob.glob(os.path.join(IMAGE_DIR, "scene_*.png"))

images.sort(
    key=lambda p: int(re.search(r"scene_(\d+)", p).group(1))
)

if not images:
    raise RuntimeError("No scene images found!")

clips = []

for index, image in enumerate(images, start=1):
    clip = os.path.join(TEMP_DIR, f"clip_{index}.mp4")

    print(f"Creating cartoon scene {index}/{len(images)}")

    command = [
        "ffmpeg", "-y", "-loglevel", "error",
        "-loop", "1",
        "-i", image,
        "-vf",
        "scale=1080:1920:force_original_aspect_ratio=increase,"
        "crop=1080:1920,"
        "zoompan=z='min(zoom+0.0012,1.08)':"
        "x='iw/2-(iw/zoom/2)':"
        "y='ih/2-(ih/zoom/2)':"
        "d=125:s=1080x1920:fps=25,"
        "format=yuv420p",
        "-frames:v", "125",
        "-an",
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "23",
        "-r", "25",
        clip
    ]

    subprocess.run(command, check=True)
    clips.append(clip)

list_file = os.path.join(TEMP_DIR, "clips.txt")

with open(list_file, "w") as f:
    for clip in clips:
        f.write(f"file '{os.path.abspath(clip)}'\n")

print("Joining all scenes...")

subprocess.run([
    "ffmpeg", "-y", "-loglevel", "error",
    "-f", "concat",
    "-safe", "0",
    "-i", list_file,
    "-c:v", "libx264",
    "-preset", "veryfast",
    "-crf", "23",
    "-pix_fmt", "yuv420p",
    OUTPUT
], check=True)

print("VIDEO CREATED:", OUTPUT)
