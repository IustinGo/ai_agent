import os
from dotenv import load_dotenv
from google import genai
import argparse
import prompts
from functions.call_function import available_functions, call_function
import sys

def main():
	from google.genai import types
	load_dotenv()
	api_key = os.environ.get("GEMINI_API_KEY")

	if api_key is None:
		raise RuntimeError("no api key found")

	client = genai.Client(api_key=api_key)
	parser = argparse.ArgumentParser(description="Chatbot")
	parser.add_argument("user_prompt", type=str, help="User prompt")
	parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
	args = parser.parse_args()
	messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

	if args.verbose:
		print(f"User prompt: {args.user_prompt}")

	for call in range(20):
		try:
			response = client.models.generate_content(
			model="gemini-2.5-flash",
			contents=messages,
			config=types.GenerateContentConfig(tools=[available_functions], system_instruction=prompts.system_prompt, temperature=0)
			)
			if response.candidates is not None:
					for candidate in response.candidates:
						messages.append(candidate.content)
			function_calls = response.function_calls

			if response.usage_metadata == None:
				raise RuntimeError("no usage metadata")

			prompt_tokens = response.usage_metadata.prompt_token_count
			response_tokens = response.usage_metadata.candidates_token_count

			if args.verbose and function_calls is None:
				print(f"Prompt tokens: {prompt_tokens}")
				print(f"Response tokens: {response_tokens}")
				print("Response:")
				print(response.text)

			if function_calls is not None:
				function_responses = []
				for function_call in function_calls:
					result = call_function(function_call, args.verbose)
					if not result.parts or not result.parts[0].function_response or not result.parts[0].function_response.response:
						raise Exception(f"something went wrong with {function_call.name}")
					if args.verbose:
						print(f"-> {result.parts[0].function_response.response}")
					function_responses.append(result.parts[0])
				messages.append(types.Content(role="user", parts=function_responses))

			else:
				print("Response:")
				print(response.text)
				return

		except Exception as e:
			print(f"Could not generate response: {e}")
			return

	print("Maximum nunmber of iterations was hit without a response")
	sys.exit(1)

if __name__ == "__main__":
    main()
