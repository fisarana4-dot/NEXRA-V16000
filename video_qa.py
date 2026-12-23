import json, subprocess, sys
p = sys.argv[1]; out = subprocess.check_output(["ffprobe","-v","error","-show_format","-show_streams","-of","json",p], text=True)
d = json.loads(out); v = d["streams"][0]; a = d["streams"][1]; dur = round(float(d["format"]["duration"]),2)
ok = (v["width"]==1280 and v["height"]==960 and a["sample_rate"]=="48000")
print("QA:", v["width"], v["height"], v["r_frame_rate"], a["sample_rate"], dur, "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
