import os, requests
from dotenv import load_dotenv
load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")
URL = "https://openrouter.ai/api/v1/chat/completions"
MODELS = ["z-ai/glm-5.3:free","nvidia/nemotron-3.5-lightning:free"]
def ask_model(prompt):
    h = {"Authorization": f"Bearer {API_KEY}"}
    for m in MODELS:
        p = {"model": m, "messages": [{"role": "user", "content": prompt}]}
        r = requests.post(URL, headers=h, json=p, timeout=30)
        print(m, r.status_code, r.text[:80])
        if r.status_code == 200:
            return r.json()["choices"][0]["message"]["content"]
    return "All free models busy"
if __name__ == "__main__": print(ask_model("Salam kaho"))
