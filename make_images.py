
import os
import json
import base64
import urllib.request
import urllib.error
import uuid

ACCOUNT_ID = os.environ["CLOUDFLARE_ACCOUNT_ID"]
API_TOKEN = os.environ["CLOUDFLARE_API_TOKEN"]

MODEL = "@cf/black-forest-labs/flux-2-klein-4b"

URL = (
    f"https://api.cloudflare.com/client/v4/accounts/"
    f"{ACCOUNT_ID}/ai/run/{MODEL}"
)

def generate_image(prompt, output_path):
    boundary = "----AI" + uuid.uuid4().hex

    fields = {
        "prompt": prompt,
        "width": "768",
        "height": "1024"
    }

    parts = []

    for name, value in fields.items():
        parts.append(
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="{name}"\r\n'
            f"\r\n{value}\r\n"
        )

    parts.append(f"--{boundary}--\r\n")
    body = "".join(parts).encode("utf-8")

    request = urllib.request.Request(
        URL,
        data=body,
        headers={
            "Authorization": f"Bearer {API_TOKEN}",
            "Content-Type": f"multipart/form-data; boundary={boundary}"
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=240) as response:
            result = json.loads(response.read().decode("utf-8"))

        image_data = result["result"]["image"]
        image_bytes = base64.b64decode(image_data)

        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, "wb") as file:
            file.write(image_bytes)

        print("Image saved:", output_path)

    except urllib.error.HTTPError as error:
        print("Cloudflare error:", error.code)
        print(error.read().decode("utf-8", errors="replace"))
        raise

    except Exception as error:
        print("Image generation failed:", error)
        raise


with open("output/story.json", encoding="utf-8") as file:
    story = json.load(file)

scenes = story.get("scenes", [])

if not scenes:
    raise ValueError("No scenes found in story.json")

os.makedirs("output/images", exist_ok=True)

for scene in scenes:
    number = scene["number"]
    description = scene["description"]

    prompt = (
        description
        + ", cute friendly little robot, "
        "consistent 3D animated movie style, "
        "beautiful colorful environment, "
        "cinematic lighting, detailed scene, "
        "vertical 9:16 composition, high quality"
    )

    output_path = f"output/images/scene_{number}.png"

    print(f"Generating scene {number}/{len(scenes)}...")

    generate_image(prompt, output_path)

print("All scenes generated successfully!")
