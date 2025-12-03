import google.generativeai as genai
import config

genai.configure(api_key=config.GOOGLE_API_KEY)

models = genai.list_models()
for m in models:
    print(m)
