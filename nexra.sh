#!/data/data/com.termux/files/usr/bin/bash
PROMPT="$*"
curl -s "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent" \
-H "x-goog-api-key: $GEMINI_API_KEY" -H "Content-Type: application/json" -X POST \
-d "{\"contents\":[{\"parts\":[{\"text\":\"$PROMPT\"}]}]}" | jq -r ".candidates[0].content.parts[0].text"
