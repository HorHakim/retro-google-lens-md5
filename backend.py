from agent import Agent

import json


class GoogleLensVlmAgent(Agent):
    def __init__(self):
        super().__init__()


    def ask_vlm(self, image_path):
        base64_image = Agent.encode_image(image_path)


        chat_completion = self.client.chat.completions.create(
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": Agent.read_file(file_path="prompt_agent/vlm_prompt.txt")},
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

    google_lens_vlm_agent_object = GoogleLensVlmAgent()
    image_description = google_lens_vlm_agent_object.ask_vlm(image_path=image_path)

    print(image_description)