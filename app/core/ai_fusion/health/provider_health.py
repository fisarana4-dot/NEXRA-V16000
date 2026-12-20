PROVIDERS=["gemini","grok","groq","deepseek","openai","claude","perplexity","copilot","meta","azure","cloudflare"]
def status(name,available=False): return {"provider":name,"status":"AVAILABLE" if available else "UNAVAILABLE"}
import os
def available(name): return bool(os.getenv("CLOUDFLARE_ACCOUNT_ID") and os.getenv("CLOUDFLARE_API_TOKEN")) if name=="CLOUDFLARE_API_TOKEN" else bool(os.getenv(name))
KEYS={"gemini":"GEMINI_API_KEY","grok":"XAI_API_KEY","groq":"GROQ_API_KEY","deepseek":"DEEPSEEK_API_KEY","openai":"OPENAI_API_KEY"}
def choose(order): return next((p for p in order if available(KEYS.get(p,""))),None)
def chain(): return ["grok","groq","deepseek","openai","azure","gemini","cloudflare"]
KEYS.update({"cloudflare":"CLOUDFLARE_API_TOKEN","claude":"ANTHROPIC_API_KEY","perplexity":"PERPLEXITY_API_KEY","copilot":"COPILOT_API_KEY","meta":"META_API_KEY","azure":"AZURE_OPENAI_API_KEY"})
