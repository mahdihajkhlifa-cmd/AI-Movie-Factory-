
import json
import os
import time
import urllib.request
import urllib.error

BASE = "https://aihorde.net/api/v2"

HEADERS = {
    "apikey": "0000000000",
    "Client-Agent": "AI-Movie-Factory:1.0:GitHub",
    "Content-Type": "application/json"
}

OUTPUT_DIR = "output/images"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def request_json(url, data=None):
    body = json.dumps(data).encode("utf-8") if data is not None else None

    req = urllib.request.Request(
        url,
        data=body,
        headers=HEADERS,
        method="POST" if data is not None else "GET"
    )

    try:
        with urllib.request.urlopen(req, timeout=90) as response:
            return json.loads(response.read().decode("utf-8"))

    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        print("AI HORDE ERROR CODE:", error.code)
        print("AI HORDE RESPONSE:", details)
        raise


def main():
    with open("output/story.json", encoding="utf-8") as file:
        story = json.load(file)

    scenes = story.get("scenes", [])

    if not scenes:
        raise ValueError("No scenes found in output/story.json")

    scene = scenes[0]

    description = scene.get("description", "")
    if not description:
        raise ValueError("The first scene has no description")

    prompt = (
        description
        + ", cheerful science fiction, cute friendly robot, "
        "colorful futuristic world, high quality 3D animation, "
        "cinematic lighting, vertical composition, family friendly"
    )

    print("Sending image request...")

    job = request_json(
        BASE + "/generate/async",
        {
            "prompt": prompt,
            "params": {
                "width": 512,
                "height": 768,
                "steps": 20,
                "n": 1
            },
            "allow_downgrade": True,
            "nsfw": False,
            "censor_nsfw": True,
            "r2": True
        }
    )

    job_id = job.get("id")

    if not job_id:
        raise RuntimeError("No job ID returned: " + str(job))

    print("Job ID:", job_id)

    for attempt in range(60):
        time.sleep(10)

        status = request_json(
            BASE + "/generate/check/" + job_id
        )

        print("Waiting...", attempt + 1, "/60")

        if status.get("faulted"):
            raise RuntimeError("Image generation failed: " + str(status))

        if status.get("done"):
            break
    else:
        raise TimeoutError("Image generation took too long")

    result = request_json(
        BASE + "/generate/status/" + job_id
    )

    generations = result.get("generations", [])

    if not generations:
        raise RuntimeError("No generated image found: " + str(result))

    image_data = generations[0].get("img")

    if not image_data:
        raise RuntimeError("Image URL/data is missing")

    output_path = os.path.join(OUTPUT_DIR, "scene_1.png")

    if image_data.startswith("http://") or image_data.startswith("https://"):
        image_request = urllib.request.Request(
            image_data,
            headers={"User-Agent": "AI-Movie-Factory"}
        )

        with urllib.request.urlopen(image_request, timeout=120) as response:
            image_bytes = response.read()
    else:
        import base64
        image_bytes = base64.b64decode(image_data)

    with open(output_path, "wb") as image_file:
        image_file.write(image_bytes)

    print("SUCCESS! Image saved:", output_path)


if __name__ == "__main__":
    main()
