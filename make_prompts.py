
import json
import os

STYLE = """
Cheerful science fiction 3D animated movie,
cute friendly characters, colorful futuristic world,
beautiful cinematic lighting, vibrant colors,
high quality 3D cartoon rendering, vertical 9:16.
"""

os.makedirs("output", exist_ok=True)

with open("output/story.json", "r", encoding="utf-8") as f:
    story = json.load(f)

with open("output/image_prompts.txt", "w", encoding="utf-8") as f:
    for scene in story["scenes"]:
        prompt = (
            f"Scene {scene['number']}: "
            f"{scene['description']}\n"
            f"Visual style: {STYLE}\n\n"
        )
        f.write(prompt)

print("Image prompts created successfully!")
