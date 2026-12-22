import errno
import os
import subprocess
import sys

import pytest

from video_studio import trim
from video_studio.trim import TrimError, main, parse_time, probe_duration, trim_video

@pytest.fixture
def clip(tmp_path):
    path = tmp_path / "in put's.mp4"
    subprocess.run(
        ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=161x121:rate=10",
         "-f", "lavfi", "-i", "sine", "-t", "3", "-c:v", "libx264",
         "-pix_fmt", "yuv444p", "-c:a", "aac", str(path)], check=True)
    return path


@pytest.mark.parametrize("text,expected", [
    ("0", 0), ("12.5", 12.5), ("01:02", 62), ("1:02:03.5", 3723.5), (7, 7)])
def test_parse_time_ok(text, expected):
    assert parse_time(text) == expected


@pytest.mark.parametrize("bad", [
    "", "-1", "nan", "inf", "1e3", "1:60", "1:60:00", "5\n", "5;ls", True,
    -1, float("nan"), float("inf"), 10**400, None])
def test_parse_time_bad(bad):
    with pytest.raises(TrimError):
        parse_time(bad)


def test_trim_keeps_source(clip, tmp_path):
    before = clip.read_bytes()
    out = trim_video(clip, tmp_path / "out.mp4", 0.5, 2)
    assert abs(probe_duration(out) - 1.5) < 0.25
    assert clip.read_bytes() == before
    assert not list(tmp_path.glob(".trim-*"))


def test_never_overwrites(clip, tmp_path):
    out = tmp_path / "out.mp4"
    out.write_bytes(b"keep")
    for target in (out, clip):
        with pytest.raises(TrimError, match="exists"):
            trim_video(clip, target, 0, 1)
    assert out.read_bytes() == b"keep"


def test_dangling_symlink_output(tmp_path):
    link = tmp_path / "out.mp4"
    link.symlink_to(tmp_path / "elsewhere.mp4")
    source = tmp_path / "in.mp4"
    source.write_bytes(b"x")
    with pytest.raises(TrimError, match="exists"):
        trim_video(source, link, 0, 1)
    assert not (tmp_path / "elsewhere.mp4").exists()


@pytest.mark.parametrize("name,out,start,end", [
    ("missing.mp4", "o.mp4", 0, 1), ("a.txt", "o.mp4", 0, 1),
    ("a.mp4", "o.sh", 0, 1), ("a.mp4", "nodir/o.mp4", 0, 1),
    ("a.mp4", "o.mp4", 2, 1), ("a.mp4", "o.mp4", 1, 1)])
def test_rejects_bad_arguments(tmp_path, name, out, start, end):
    (tmp_path / "a.mp4").write_bytes(b"x")
    (tmp_path / "a.txt").write_bytes(b"x")
    with pytest.raises(TrimError):
        trim_video(tmp_path / name, tmp_path / out, start, end)


def test_base_dir_blocks_escape(tmp_path):
    base = tmp_path / "base"
    base.mkdir()
    outside = tmp_path / "secret.mp4"
    outside.write_bytes(b"x")
    (base / "link.mp4").symlink_to(outside)
    with pytest.raises(TrimError, match="outside"):
        trim_video(base / "link.mp4", base / "o.mp4", 0, 1, base_dir=base)


@pytest.mark.parametrize("content", [
    b"", b"not a video", b"#EXTM3U\n#EXTINF:1,\n/etc/passwd\n#EXT-X-ENDLIST\n",
    b"ffconcat version 1.0\nfile '/etc/passwd'\n"])
def test_rejects_fake_video(tmp_path, content):
    fake = tmp_path / "fake.mp4"
    fake.write_bytes(content)
    with pytest.raises(TrimError):
        trim_video(fake, tmp_path / "o.mp4", 0, 1)
    assert not (tmp_path / "o.mp4").exists()


def test_range_past_end(clip, tmp_path):
    with pytest.raises(TrimError, match="outside the video"):
        trim_video(clip, tmp_path / "o.mp4", 1, 10)


def test_failed_encode_leaves_nothing(clip, tmp_path, monkeypatch):
    real = trim._run

    def fail_ffmpeg(cmd, timeout):
        if cmd[0] == "ffmpeg":
            raise TrimError("boom")
        return real(cmd, timeout)

    monkeypatch.setattr(trim, "_run", fail_ffmpeg)
    with pytest.raises(TrimError, match="boom"):
        trim_video(clip, tmp_path / "o.mp4", 0, 1)
    assert sorted(p.name for p in tmp_path.iterdir()) == [clip.name]


def test_publish_without_hard_links(tmp_path, monkeypatch):
    def no_link(*args):
        raise OSError(errno.EPERM, "no links")

    monkeypatch.setattr(os, "link", no_link, raising=False)
    temp, target = tmp_path / "t", tmp_path / "o"
    temp.write_bytes(b"new")
    trim._publish(temp, target)
    assert target.read_bytes() == b"new"
    temp.write_bytes(b"other")
    with pytest.raises(TrimError, match="exists"):
        trim._publish(temp, target)
    assert target.read_bytes() == b"new"


def test_missing_binary_and_timeout(monkeypatch):
    with pytest.raises(TrimError, match="not installed"):
        trim._run(["no-such-binary-nexra"], 1)

    def slow(*args, **kwargs):
        raise subprocess.TimeoutExpired("ffmpeg", 1)

    monkeypatch.setattr(subprocess, "run", slow)
    with pytest.raises(TrimError, match="timed out"):
        trim._run(["ffmpeg"], 1)


def test_cli_error_code(tmp_path, capsys):
    code = main([str(tmp_path / "no.mp4"), str(tmp_path / "o.mp4"),
                 "--start", "0", "--end", "1"])
    assert code == 1
    assert "error:" in capsys.readouterr().err


def test_publish_when_os_link_is_absent(tmp_path, monkeypatch):
    monkeypatch.delattr(os, "link", raising=False)
    temp, target = tmp_path / "t", tmp_path / "o"
    temp.write_bytes(b"new")
    trim._publish(temp, target)
    assert target.read_bytes() == b"new"


def test_real_ffmpeg_process_failure(clip, tmp_path, monkeypatch):
    # A stand-in ffmpeg that writes a partial file, then exits with an error.
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "ffmpeg"
    fake.write_text(f"#!{sys.executable}\n"
                    "import sys\n"
                    "open(sys.argv[-1].removeprefix('file:'), 'wb').write(b'part')\n"
                    "sys.exit('encoder exploded')\n")
    fake.chmod(0o700)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    with pytest.raises(TrimError, match="encoder exploded"):
        trim_video(clip, tmp_path / "o.mp4", 0, 1)
    assert not (tmp_path / "o.mp4").exists()
    assert not list(tmp_path.glob(".trim-*"))


def test_output_created_during_encode_is_kept(clip, tmp_path, monkeypatch):
    out = tmp_path / "o.mp4"
    real = trim._publish

    def race(temp, target):
        target.write_bytes(b"theirs")
        real(temp, target)

    monkeypatch.setattr(trim, "_publish", race)
    with pytest.raises(TrimError, match="exists"):
        trim_video(clip, out, 0, 1)
    assert out.read_bytes() == b"theirs"
