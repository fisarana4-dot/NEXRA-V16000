"""Trim a local video with FFmpeg without ever modifying or overwriting files."""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

INPUT_SUFFIXES = {".mp4", ".mov", ".m4v", ".mkv", ".webm"}
# Demuxers FFmpeg may use. Blocks playlists (HLS/concat) renamed to .mp4.
FORMATS = "mov,mp4,m4a,3gp,3g2,mj2,matroska,webm"
TIME_RE = re.compile(r"(?:(?:([0-9]{1,3}):)?([0-9]{1,2}):)?([0-9]{1,7}(?:\.[0-9]{1,6})?)")


class TrimError(Exception):
    """A safe, user-facing failure."""


def parse_time(value: str | int | float) -> float:
    """Accept seconds, MM:SS or HH:MM:SS(.ms)."""
    if isinstance(value, bool):
        raise TrimError("time must be a number or a string")
    if isinstance(value, (int, float)):
        if not 0 <= value <= 10**7 or not math.isfinite(value):
            raise TrimError("time is out of range")
        return float(value)
    match = TIME_RE.fullmatch(str(value))
    if not match:
        raise TrimError(f"invalid time: {str(value)[:40]!r}")
    hours, minutes, seconds = match.groups()
    if minutes is not None and float(seconds) >= 60:
        raise TrimError("seconds must be below 60")
    if hours is not None and int(minutes) >= 60:
        raise TrimError("minutes must be below 60")
    return int(hours or 0) * 3600 + int(minutes or 0) * 60 + float(seconds)


def _run(cmd: list[str], timeout: float) -> str:
    try:
        done = subprocess.run(cmd, capture_output=True, text=True, errors="replace",
                              timeout=timeout, stdin=subprocess.DEVNULL, check=False)
    except FileNotFoundError:
        raise TrimError(f"{cmd[0]} is not installed") from None
    except subprocess.TimeoutExpired:
        raise TrimError(f"{cmd[0]} timed out") from None
    if done.returncode != 0:
        detail = "".join(c for c in done.stderr[-500:] if c.isprintable() or c == "\n")
        raise TrimError(f"{cmd[0]} failed: {detail.strip()}")
    return done.stdout


def probe_duration(path: Path) -> float:
    """Return the duration of a file that has a real video stream."""
    out = _run(["ffprobe", "-v", "error", "-protocol_whitelist", "file",
                "-format_whitelist", FORMATS, "-print_format", "json",
                "-show_format", "-show_streams", f"file:{path}"], timeout=60)
    try:
        data = json.loads(out)
        has_video = any(s.get("codec_type") == "video"
                        and not s.get("disposition", {}).get("attached_pic")
                        for s in data["streams"])
        duration = float(data["format"]["duration"])
    except (ValueError, KeyError, TypeError, AttributeError):
        raise TrimError("could not read video information") from None
    if not has_video:
        raise TrimError("file has no video stream")
    if not math.isfinite(duration) or duration <= 0:
        raise TrimError("video duration is invalid")
    return duration


def _resolve(input_path, output_path, base_dir) -> tuple[Path, Path]:
    try:
        source = Path(input_path).resolve(strict=True)
        raw_out = Path(output_path)
        if os.path.lexists(raw_out):
            raise TrimError("output already exists; choose a new name")
        target = raw_out.parent.resolve(strict=True) / raw_out.name
        base = Path(base_dir).resolve(strict=True) if base_dir is not None else None
    except (OSError, ValueError, RuntimeError):
        raise TrimError("input, output folder or base folder is not accessible") from None
    if not source.is_file():
        raise TrimError("input must be a regular file")
    if source.suffix.lower() not in INPUT_SUFFIXES:
        raise TrimError("unsupported input type")
    if target.suffix.lower() != ".mp4":
        raise TrimError("output must end in .mp4")
    if base and not (source.is_relative_to(base) and target.is_relative_to(base)):
        raise TrimError("path is outside the allowed folder")
    return source, target


def _publish(temp: Path, target: Path) -> None:
    """Move the finished file into place; fail rather than overwrite."""
    try:
        link = getattr(os, "link", None)  # not every Android build has it
        if link is not None:
            try:
                link(temp, target)  # atomic, refuses existing names
                return
            except FileExistsError:
                raise
            except OSError:
                pass  # Android may forbid hard links
        with open(temp, "rb") as src, open(target, "xb") as dst:
            try:
                shutil.copyfileobj(src, dst)
                dst.flush()
            except BaseException:
                target.unlink(missing_ok=True)  # only the file we just created
                raise
    except FileExistsError:
        raise TrimError("output already exists; choose a new name") from None
    except OSError:
        raise TrimError("could not save the output") from None


def trim_video(input_path, output_path, start, end, *, base_dir=None,
               timeout: float = 1800) -> Path:
    """Write the [start, end) part of input_path to a new MP4 and return its path."""
    begin, finish = parse_time(start), parse_time(end)
    if finish - begin < 0.1:
        raise TrimError("end must be at least 0.1 s after start")
    source, target = _resolve(input_path, output_path, base_dir)
    duration = probe_duration(source)
    if begin >= duration or finish > duration + 0.05:
        raise TrimError(f"range is outside the video (duration {duration:.2f} s)")
    try:
        with tempfile.TemporaryDirectory(prefix=".trim-", dir=target.parent) as work:
            temp = Path(work) / "out.mp4"
            _run(["ffmpeg", "-hide_banner", "-nostdin", "-v", "error",
                  "-protocol_whitelist", "file", "-format_whitelist", FORMATS,
                  "-ss", f"{begin:.6f}", "-i", f"file:{source}",
                  "-t", f"{finish - begin:.6f}",
                  "-map", "0:V:0", "-map", "0:a:0?",
                  "-map_metadata", "-1", "-map_chapters", "-1",
                  "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                  "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
                  "-pix_fmt", "yuv420p", "-c:a", "aac",
                  "-movflags", "+faststart", "-f", "mp4", f"file:{temp}"], timeout)
            probe_duration(temp)  # never publish an empty or broken result
            _publish(temp, target)
    except OSError:
        raise TrimError("could not use the output folder") from None
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Trim a video safely.")
    parser.add_argument("input")
    parser.add_argument("output")
    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)
    args = parser.parse_args(argv)
    try:
        print(trim_video(args.input, args.output, args.start, args.end))
    except TrimError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("cancelled", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
