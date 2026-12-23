from google import genai
c = genai.Client()
r = c.models.generate_content(model="gemini-2.5-flash", contents="API OK")
print(r.text)
print(r.text)
