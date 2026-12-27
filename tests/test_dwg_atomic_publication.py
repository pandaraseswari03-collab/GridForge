from pathlib import Path

import pytest

from plugins.dwg_export.backends.oda_file_converter import ODAFileConverterBackend


def test_atomic_publication_refuses_to_replace_existing_user_output(tmp_path: Path) -> None:
    generated = tmp_path / "generated.dwg"
    destination = tmp_path / "final.dwg"
    generated.write_bytes(b"AC1032-complete")
    destination.write_bytes(b"existing-user-output")

    with pytest.raises(FileExistsError):
        ODAFileConverterBackend._publish_atomically(generated, destination)

    assert destination.read_bytes() == b"existing-user-output"
    assert list(tmp_path.glob(".final.dwg.gridforge-*.tmp")) == []


def test_atomic_publication_failure_removes_only_its_reservation_and_staging(tmp_path: Path, monkeypatch) -> None:
    generated = tmp_path / "generated.dwg"
    destination = tmp_path / "final.dwg"
    generated.write_bytes(b"new-output")

    def fail_replace(source, target):
        raise OSError("simulated replace failure")

    monkeypatch.setattr("plugins.dwg_export.backends.oda_file_converter.os.replace", fail_replace)
    with pytest.raises(OSError, match="simulated replace failure"):
        ODAFileConverterBackend._publish_atomically(generated, destination)

    assert not destination.exists()
    assert list(tmp_path.glob(".final.dwg.gridforge-*.tmp")) == []
