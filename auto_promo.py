import hashlib
import hashlib,json,subprocess,sys
from pathlib import Path
src=Path(sys.argv[1]);dl=Path("/sdcard/Download");out=dl/"etsy_23s_cta.mp4"
subprocess.run(["python3","video_qa.py",str(src)],check=True)
vf="drawbox=80:340:1120:280:0xf5b432:6"
c1=["ffmpeg","-y","-f","lavfi","-i","color=c=0x121826:s=1280x960:r=25:d=3"]
c1+=["-vf",vf,"-c:v","libx264","-preset","ultrafast","cta_v.mp4"]
c2=["ffmpeg","-y","-i","cta_v.mp4","-f","lavfi","-t","3","-i","anullsrc=r=48000:cl=mono"]
c2+=["-c:v","copy","-c:a","aac","-shortest","cta_box.mp4"]
subprocess.run(c1,check=True);subprocess.run(c2,check=True)
Path("c.txt").write_text(f"file '{src}'\nfile 'cta_box.mp4'\n")
c3=["ffmpeg","-y","-f","concat","-safe","0","-i","c.txt","-c","copy","-movflags","+faststart",str(out)]
subprocess.run(c3,check=True)
mute=dl/"etsy_23s_mute.mp4"
mute=dl/"etsy_23s_mute.mp4"
subprocess.run(["ffmpeg","-y","-i",str(out),"-an","-c:v","copy","-movflags","+faststart",str(mute)],check=True)
tile="fps=0.3,scale=426:320,tile=3x2"
subprocess.run(["ffmpeg","-y","-i",str(out),"-vf",tile,"-frames:v","1","-update","1",str(dl/"contact_6.jpg")],check=True)
h=hashlib.sha256(out.read_bytes()).hexdigest()
d={"file":str(out),"sha256":h,"qa":"PASS"}
Path("audit/manifest.json").write_text(json.dumps(d,indent=2));print("DONE",h)
