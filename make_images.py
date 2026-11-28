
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

# الشخصية الرئيسية: نفس المواصفات في جميع المشاهد
CHARACTER = """
The exact same main character in every image:
a cute small 3D cartoon robot,
round sky-blue metal body,
large white face screen,
two big bright cyan eyes,
one short antenna with a yellow ball on top,
small orange backpack,
short rounded arms and legs,
friendly expressive face.
Never change its colors, body shape, face, antenna,
backpack or proportions.
"""

STYLE = """
High quality 3D animated family movie style,
soft cinematic lighting, colorful environment,
beautiful detailed textures, expressive character,
vertical portrait composition, 9:16 framing.
"""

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

    prompt = f"""
    {CHARACTER}

    SCENE:
    {description}

    IMPORTANT:
    Show the same blue robot described above.
    Keep its appearance identical across all scenes.
    Change only its action, expression, pose and surroundings
    according to the scene description.

    {STYLE}
    """

    output_path = f"output/images/scene_{number}.png"

    print(f"Generating scene {number}/{len(scenes)}...")

    generate_image(prompt, output_path)

print("All scenes generated successfully!")
