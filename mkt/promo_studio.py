import hashlib, subprocess, sys
from pathlib import Path

def hfile(p):
    h = hashlib.sha256()
    f = p.open("rb"); [h.update(c) for c in iter(lambda: f.read(65536), b"")]; f.close(); return h.hexdigest()

src = Path(sys.argv[1]); out = Path(sys.argv[2])
vf = "eq=contrast=1.06:saturation=1.12,vignette=PI/6,format=yuv420p"
subprocess.run(["ffmpeg","-y","-i",str(src),"-vf",vf,"-c:v","libx264","-preset","ultrafast","-crf","22","-c:a","copy","-movflags","+faststart",str(out)], check=True)
dl = Path("/sdcard/Download") / out.name; dl.write_bytes(out.read_bytes()); d = hfile(dl)
Path("audit/log.txt").open("a").write(f"{d}  {dl}\n"); print("OK:", dl, d)
