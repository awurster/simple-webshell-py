"""Reproducibly package the explicitly allowlisted local lab source files only."""

from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "local_lab/__init__.py",
    "local_lab/client.py",
    "local_lab/server.py",
    "local_lab/protocol.py",
    "local_lab/dashboard.py",
    "local_lab/test_lab.py",
    "local_lab/README.md",
    "LICENSE",
)


def package():
    output = ROOT / "downloads" / "shelllab-local-lab.zip"
    output.parent.mkdir(exist_ok=True)
    with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for name in FILES:
            entry = ZipInfo(name, (2026, 1, 1, 0, 0, 0))
            entry.compress_type = ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, (ROOT / name).read_bytes())
    print(str(output))


if __name__ == "__main__":
    package()
