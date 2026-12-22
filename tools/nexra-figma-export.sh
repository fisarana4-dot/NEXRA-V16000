#!/data/data/com.termux/files/usr/bin/bash
KEY="$1"
NODE=$(echo "$2" | tr "-" ":")
if [ -z "$KEY" ] || [ -z "$2" ]; then echo "Usage: nexra-figma-export.sh FILE_KEY NODE_ID"; exit 1; fi
TOKEN=$(cat "$HOME/.nexra_figma_token")
R=$(curl -s -H "X-Figma-Token: $TOKEN" "https://api.figma.com/v1/images/$KEY?ids=$NODE&format=pdf")
U=$(echo "$R" | jq -r --arg n "$NODE" ".images[\$n]")
if [ -z "$U" ] || [ "$U" = "null" ]; then echo "Export failed"; exit 1; fi
N2=$(echo "$NODE" | tr ":" "-")
curl -sL -o "$HOME/storage/downloads/figma-$N2.pdf" "$U"
echo "Saved to Downloads: figma-$N2.pdf"
