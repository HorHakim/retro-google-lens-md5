from agent import Agent
from urllib.parse import quote_plus
import json


class GoogleLensAgent(Agent):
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
            temperature=0,
            response_format={"type": "json_object"},
        )

        return json.loads(chat_completion.choices[0].message.content)


    def get_google_research(self, image_path):
        image_description = self.ask_vlm(image_path=image_path)

        google_research = image_description["requete_recherche"]
        confiance = image_description["confiance"]

        url = "https://www.google.com/search?q=" + quote_plus(google_research)

        return google_research, confiance,url


if __name__ == "__main__":
    image_path = "example_2.jpg"

    google_lens_vlm_agent_object = GoogleLensAgent()
    google_research, confiance, url = google_lens_vlm_agent_object.get_google_research(image_path=image_path)

    print(url)