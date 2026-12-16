from groq import Groq
import base64
import os

from dotenv import load_dotenv
import json

load_dotenv()

def encode_image(image_path):
  with open(image_path, "rb") as image_file:
    return base64.b64encode(image_file.read()).decode('utf-8')


def read_file(file_path):
    with open(file_path, "r") as file:
        return file.read()


def ask_vlm(image_path):
    base64_image = encode_image(image_path)

    client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": read_file(file_path="prompt_agent/vlm_prompt.txt")},
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}",
                        },
                    },
                ],
            }
        ],
        model="qwen/qwen3.8-27b",
        response_format={"type": "json_object"},
    )

    return json.loads(chat_completion.choices[0].message.content)




if __name__ == "__main__":
    image_path = "example.png"
    image_description = ask_vlm(image_path=image_path)
    print(type(image_description))
    print(image_description)