import os
import google.generativeai as genai

genai.configure(api_key=os.environ["GEMINI_API_KEY"])

model = genai.GenerativeModel("gemini-2.5-flash")

response = model.generate_content(
    "Recommend 3 science fiction movies"
)

print(response.text)