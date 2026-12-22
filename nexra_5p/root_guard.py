import os, sys, subprocess
ROOT = os.path.expanduser("~/NEXRA-V16000")
EXP = {"nexra_5p", "pytest.ini", "README.md", "tests"}
if EXP - set(os.listdir(ROOT)): sys.exit("ALARM: Missing root files!")
st = subprocess.getoutput("git -C ~/NEXRA-V16000 diff --cached --name-only")
if not st.strip(): sys.exit("ALARM: Staging empty!")
print("NEXRA Root Guard OK")
