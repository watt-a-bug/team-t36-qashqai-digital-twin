"""Start the bundled Team T36 dashboard on Streamlit Community Cloud."""

import hashlib
import sys
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
BUNDLE = ROOT / "Team_T36_Qashqai_Compact_Engine_App.zip"
SOURCE_ROOT = "T36_Qashqai_Glass_Digital_Twin"


def unpack_dashboard():
    digest = hashlib.file_digest(BUNDLE.open("rb"), "sha256").hexdigest()
    ready = ROOT / ".qashqai-bundle-ready"
    if ready.is_file() and ready.read_text(encoding="ascii") == digest:
        return
    with ZipFile(BUNDLE) as archive:
        for info in archive.infolist():
            path = Path(info.filename)
            if info.is_dir():
                continue
            relative = path.relative_to(SOURCE_ROOT)
            if ".." in relative.parts:
                raise ValueError("Invalid dashboard bundle path")
            target = ROOT / ("qashqai_dashboard.py" if relative == Path("app.py") else relative)
            if target.exists() and target.relative_to(ROOT).parts[0] in {".streamlit", "README.md", "requirements.txt"}:
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            incoming = target.with_name(target.name + ".unpacking")
            incoming.write_bytes(archive.read(info))
            incoming.replace(target)
    ready.write_text(digest, encoding="ascii")


unpack_dashboard()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
dashboard = ROOT / "qashqai_dashboard.py"
__file__ = str(dashboard)
exec(compile(dashboard.read_bytes(), str(dashboard), "exec"))
