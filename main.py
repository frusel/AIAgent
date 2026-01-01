import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from call_function import available_functions
from call_function import call_function
import sys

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

for _ in range(20):

    content = client.models.generate_content(
        model = "gemini-2.5-flash", 
        contents = messages,
        config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt)
    )

    if content.usage_metadata == None:
        raise RuntimeError("No Metadata! Failed API Request??")

    if content.candidates:
        for candidate in content.candidates:
            messages.append(candidate)

    if prompt.verbose:
        print(f"User prompt: {prompt.user_prompt}")
        print(f"Prompt tokens: {content.usage_metadata.prompt_token_count}")
        print(f"Response tokens: {content.usage_metadata.candidates_token_count}")


    if content.function_calls != None:
        function_results = []
        for function_call in content.function_calls:
            function_call_response = call_function(function_call, prompt.verbose)
            if not function_call_response.parts:
                raise Exception(f"Error: empty parts list in function_call_response.parts")
            if not function_call_response.parts[0].function_response:
                raise Exception(f"Error: function_call_response.parts[0].function_response is None")
            if not function_call_response.parts[0].function_response.response:
                raise Exception(f"Error: function_call_response.parts[0].function_response.response is None")
                
            function_results.append(function_call_response.parts[0])
            
            if prompt.verbose:
                print(f"-> {function_call_response.parts[0].function_response.response}")

    else:
        print("Response:")
        print(content.text)
        sys.exit(0)

    messages.append(types.Content(role="user", parts=function_results))

print(f"Error: Maximum Iterations reached")
sys.exit(1)
