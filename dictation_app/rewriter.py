from dotenv import load_dotenv
from mistralai.client import Mistral
import os
import json
load_dotenv()

def rewrite(input:str)->str:
    client = Mistral(api_key=os.environ["MISTRAL_API_KEY"])
    response = client.chat.complete(model = "mistral-medium-latest",messages=[
        {
            "role": "user",
            "content": input,

        },{
            "role": "system",
            "content": "Clean up any gramatic errors and stop words / talking mistakes. Do only ever give the updated tekst back nothing else"
        }
    ],stream=False, response_format={
        "type": "json_schema",
        "json_schema": {
            "name": "rewrite",
            "strict": True,
            "schema": {
                "type": "object",
                "properties": {
                    "updated_text": {"type": "string"},
                },
                "required": ["updated_text"],
                "additionalProperties": False,
            },
        },
    }
    )
    content = response.choices[0].message.content
    return json.loads(content)["updated_text"]

