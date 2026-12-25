import subprocess
import sys


def test_cli_json(tmp_path):
    p = tmp_path / "x.json"
    p.write_text('[{"email":"c@x.ai","industry":"AI SaaS"}]')
    out = subprocess.check_output([sys.executable, "nx_cli.py", str(p)], text=True)
    assert "c@x.ai 100" in out

def test_cli_csv(tmp_path):
    f = tmp_path / "x.csv"
    f.write_text("email,industry\nc@x.ai,AI SaaS\n")
    o = subprocess.check_output([sys.executable, "nx_cli.py", str(f)], text=True)
    assert "c@x.ai 100" in o
