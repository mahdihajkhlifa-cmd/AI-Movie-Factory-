
import json
import os
import time
import urllib.request

BASE = "https://aihorde.net/api/v2"
HEADERS = {
    "apikey": "0000000000",
    "Client-Agent": "AI-Movie-Factory:1.0:GitHub"
}

os.makedirs("output/images", exist_ok=True)

with open("output/story.json", encoding="utf-8") as f:
    story = json.load(f)

scene = story["scenes"][0]

prompt = (
    scene["description"]
    + ", cheerful science fiction, cute friendly robot, "
    "colorful futuristic world, high quality 3D animation, "
    "cinematic lighting, vertical composition"
)

def request_json(url, data=None):
    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(
        url, data=body, headers=HEADERS,
        method="POST" if data else "GET"
    )
    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read())

print("Sending image request...")

job = request_json(
    BASE + "/generate/async",
    {
        "prompt": prompt,
        "params": {
            "width": 512,
            "height": 512,
            "steps": 20,
            "n": 1
        },
        "nsfw": False,
        "censor_nsfw": True,
        "r2": True
    }
)

job_id = job["id"]
print("Request accepted:", job_id)

for attempt in range(120):
    status = request_json(
        BASE + "/generate/check/" + job_id
    )

    if status.get("done"):
        break

    print("Waiting for image...", attempt + 1)
    time.sleep(5)
else:
    raise TimeoutError("Image generation took too long")

result = request_json(
    BASE + "/generate/status/" + job_id
)

generations = result.get("generations", [])

if not generations:
    raise RuntimeError("No image was returned")

image_url = generations[0].get("img")

if not image_url:
    raise RuntimeError("Image URL missing")

req = urllib.request.Request(
    image_url,
    headers={"User-Agent": "AI-Movie-Factory"}
)

with urllib.request.urlopen(req, timeout=120) as response:
    image_data = response.read()

with open("output/images/scene_1.png", "wb") as f:
    f.write(image_data)

print("SUCCESS: First image saved!")
