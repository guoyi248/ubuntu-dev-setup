"""Build the GitHub Pages files and the standalone installer from public sources."""

import base64
import hashlib
import io
import zipfile
from pathlib import Path

import go

ROOT = Path(__file__).resolve().parent
COMMAND = "sh <(wget -O- https://guoyi248.github.io/ubuntu-dev-setup/i)"


def bundle():
    paths = [
        ROOT / "setup.py",
        *(ROOT / "extras").glob("*.py"),
        *(ROOT / "extras").glob("*.bash"),
    ]
    files = {str(p.relative_to(ROOT)): p.read_bytes() for p in paths}
    digest = go.fingerprint(files)
    if digest != go.DIGEST:
        raise ValueError(f"请核实运行文件并更新 go.py 的 DIGEST 为 {digest}")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as archive:
        for name, data in [
            ("__main__.py", (ROOT / "go.py").read_bytes()),
            *((go.PREFIX + key, files[key]) for key in sorted(files)),
        ]:
            entry = zipfile.ZipInfo(name)
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
    payload = buf.getvalue()
    go.sources(payload)
    return payload


def build(out):
    out.mkdir(exist_ok=True)
    data = bundle()
    checksum = hashlib.sha256(data).hexdigest()
    (out / "go.pyz").write_bytes(data)
    (out / "SHA256SUMS").write_text(f"{checksum}  go.pyz\n")
    (out / ".nojekyll").write_text("")
    # Inline the same archive so the shell needs no second network request.
    shell = (ROOT / "site/launch.sh").read_text()
    shell = shell.replace("@SHA256@", checksum).replace(
        "@PAYLOAD@", base64.encodebytes(data).decode("ascii").rstrip()
    )
    (out / "i").write_text(shell)
    html = (ROOT / "site/index.html").read_text()
    (out / "index.html").write_text(
        html.replace("@VERSION@", go.VERSION)
        .replace("@COMMAND@", COMMAND.replace("<", "&lt;"))
        .replace("@SIZE@", str((len(data) + 1023) // 1024))
        .replace("@SHA256@", checksum)
    )
    print(f"v{go.VERSION}   {checksum}  go.pyz")


if __name__ == "__main__":
    build(ROOT / "dist")
