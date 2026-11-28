def test_snapshot_file_writes(tmp_path):
    path = tmp_path / "nexra_snapshot_test.txt"
    with open(path, "w") as f:
        f.write("x")
    assert path.exists()
