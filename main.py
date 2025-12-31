import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from call_function import available_functions

load_dotenv()

parser = argparse.ArgumentParser(description="AIAgent")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
prompt = parser.parse_args()

messages = [types.Content(role="user", parts=[types.Part(text=prompt.user_prompt)])]

api_key = os.environ.get("GEMINI_API_KEY")

if api_key == None:
    raise RuntimeError("Api Key not found!")

client = genai.Client(api_key = api_key)

content = client.models.generate_content(
    model = "gemini-3-flash", 
    contents = messages,
    config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt)
)

if content.usage_metadata == None:
    raise RuntimeError("No Metadata! Failed API Request??")

if prompt.verbose:
    print(f"User prompt: {prompt.user_prompt}")
    print(f"Prompt tokens: {content.usage_metadata.prompt_token_count}")
    print(f"Response tokens: {content.usage_metadata.candidates_token_count}")


if content.function_calls != None:
    for function_call in content.function_calls:
        print(f"Calling function: {function_call.name}({function_call.args})")
else:
    print("Response:")
    print(content.text)
