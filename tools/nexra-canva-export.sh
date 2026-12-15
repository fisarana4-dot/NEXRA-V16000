#!/data/data/com.termux/files/usr/bin/bash
ID="$1"
if [ -z "$ID" ]; then echo "Usage: nexra-canva-export.sh DESIGN_ID"; exit 1; fi
OUT=$(canva api exports create --design-id "$ID" --format pdf 2>/dev/null)
JOB=$(echo "$OUT" | jq -r ".data.job.id")
echo "Job: $JOB"
for i in 1 2 3 4 5 6 7 8 9 10; do
  R=$(canva api exports get "$JOB" 2>/dev/null)
  S=$(echo "$R" | jq -r ".data.job.status")
  echo "Status: $S"
  if [ "$S" = "success" ]; then
    U=$(echo "$R" | jq -r ".data.job.urls[0]")
    curl -sL -o "$HOME/storage/downloads/planner-$JOB.pdf" "$U"
    echo "Saved to Downloads: planner-$JOB.pdf"; exit 0
  fi
  if [ "$S" = "failed" ]; then echo "Export failed"; exit 1; fi
  sleep 3
done
echo "Still running. Check later: canva api exports get $JOB"
