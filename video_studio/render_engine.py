import json
import shutil
import subprocess
from pathlib import Path

class NexraRenderEngine:
    def __init__(self):
        self.ffmpeg = shutil.which("ffmpeg")
        self.ffprobe = shutil.which("ffprobe")
        if not self.ffmpeg or not self.ffprobe:
           
def _run(self, args):
        return subprocess.run(
            args, capture_output=True, text=True, timeout=1800
        )
def _run(self, args):
        return subprocess.run(
            args, capture_output=True, text=True, timeout=1800
        )

def render(self, source, output, width=1280, height=720, fps=30):
        source = Path(source).expanduser()
        output = Path(output).expanduser()
        if not source.is_file():
            rai
FileNotFoundError(source)
output.parent.mkdir(parents=True, exist_ok=True)
        vf = f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2,fps={fps},format=nv12"
common = [
            self.ffmpeg, "-hide_banner", "-y", "-i", str(source),
            "-vf", vf, "-an", "-movflags", "+faststart"
        ]
        attempts = [
            common + ["-c:v", "h264_
"-preset", "ultrafast",
                      "-crf", "23", "-pix_fmt", "yuv420p", str(output)]
        ]

        for index, command in enumerate(attempts):
enumerate(attempts):
            result = self._run(command)
            if result.returncode == 0 and output.exists() and output.stat().st_size:
                check = self._run([
                  self._run([
                    self.ffprobe, "-v", "error", "-show_entries",
                    "format=duration,size", "-of", "json", str(output)
                ])
                if check.returnctry:
                        info = json.loads(check.stdout)["format"]
                        if float(info.get("duration", 0)) > 0:
                            return {info = json.loads(check.stdout)["format"]
                        if float(info.get("duration", 0)) > 0:
                            return {
                                "status": "GREEN",
       

"encoder": "h264_mediacodec" if index == 0 else "libx264",
                                "output": str(output),
                                "duration": info["duration"],
                        
"size": info["size"]
                            }
                    except (ValueError, KeyError, TypeError):
                        pass
            output.unlink(missing_ok=True)raise RuntimeError("Hardware and software rendering both failed")

if __name__ == "__main__":
    import argparse
    parser =Smart Render Engine")
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--width", type=int, default=1280)parser.add_argument("--height", type=int, default=720)
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()
    print(json.dumps(
        NexraRenderEngine().render(
            args.input, args.output, args.width, args.height, args.fps
        ), indent=2
    ))
