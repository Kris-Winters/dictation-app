from mistralai.client import Mistral
import json

SYSTEM_PROMPT = """Clean up any grammatical errors, filler words and talking mistakes.
Keep as much of the original sentences and wording as possible.
When the speaker corrects themselves, keep only the correction."""
        

def rewrite(input:str, api_key:str, extra_instructions:str = "")->str:
    prompt = SYSTEM_PROMPT
    if extra_instructions.strip():
        prompt += "\n\n" + extra_instructions.strip()

    client = Mistral(api_key=api_key)
    response = client.chat.complete(model = "mistral-small-latest",messages=[
        {
            "role": "system",
            "content": prompt
        },
        {
            "role": "user",
            "content": input,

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
    return json.loads(content)["updated_text"].replace("’", "'")

