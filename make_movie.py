import json
import os

def create_story():
    story = {
        "title": "The Little Robot",
        "format": "9:16",
        "scenes": [
            {
                "number": 1,
                "description": "A small robot discovers a mysterious door in a forest.",
                "narration": "One day, a little robot found a mysterious door."
            },
            {
                "number": 2,
                "description": "The robot slowly opens the door and sees a bright light.",
                "narration": "Curiosity made him open it."
            },
            {
                "number": 3,
                "description": "A magical world appears behind the door.",
                "narration": "Behind it was a world full of magic."
            },
            {
                "number": 4,
                "description": "The robot meets a tiny glowing creature.",
                "narration": "There, he met a strange little friend."
            },
            {
                "number": 5,
                "description": "The creature shows the robot a beautiful glowing garden.",
                "narration": "Together, they discovered something wonderful."
            },
            {
                "number": 6,
                "description": "The robot and his new friend watch the sunset.",
                "narration": "And that was the beginning of a great friendship."
            }
        ]
    }

    os.makedirs("output", exist_ok=True)

    with open("output/story.json", "w", encoding="utf-8") as file:
        json.dump(story, file, indent=4, ensure_ascii=False)

    print("Story created successfully!")

if __name__ == "__main__":
    create_story()
