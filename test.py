import openai
import os
from dotenv import load_dotenv
load_dotenv()
# Replace with your actual GitHub token
token = os.getenv("GITHUB_TOKEN_2")
endpoint = "https://models.inference.ai.azure.com"
print(token)
model_name = "gpt-4o"

openai.api_key = token
openai.api_base = endpoint

def main():
    try:
        response = openai.ChatCompletion.create(
            model=model_name,
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Give me the code of binary search in java."}
            ],
            temperature=1.0,
            top_p=1.0,
            max_tokens=1000
        )
        
        print(response['choices'][0]['message']['content'])
    
    except Exception as err:
        print(f"The sample encountered an error: {err}")

if __name__ == "__main__":
    main()
