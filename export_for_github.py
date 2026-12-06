"""Copy manifests, lock files and per-image results into a clean folder for GitHub.

- removes columns that contain local file paths from CSV files
- replaces local root folders in CSV/JSON text with placeholders
- writes CHECKSUMS.sha256
Images and checkpoints are never copied.
Edit the CONFIG block, run `python export_for_github.py`, then upload the content of OUT_DIR.
"""
from pathlib import Path
import hashlib, json, re, shutil
import pandas as pd

# ================= CONFIG =================
MANIFEST_DIR = Path(r"C:\Users\LAB SPIS (PC_1)\Pengukuran CDR\REVISI CEH\output_revision\03_manifest")  # folder with master_manifest.csv and split CSVs
RESULT_DIRS = {  # name in repo -> local session folder
    "main": Path(r"D:\CDR_revision\04_training\revision_b1_v1\20261124_104903_393824"),
    "roi": Path(r"D:\CDR_ROI_runs\20261124_104903_393824_roi18"),
    "comparators": Path(r"D:\CDR_comparators\20261124_104903_393824"),
}
LOCAL_ROOTS = [r"C:\Users\LAB SPIS (PC_1)", r"D:\CDR_revision", r"D:\CDR_ROI_runs", r"D:\CDR_comparators"]
OUT_DIR = Path("github_export")
# ==========================================

KEEP_EXT = {".csv", ".json", ".txt", ".md"}
SKIP_EXT = {".pth", ".pt", ".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".npy", ".npz"}

def scrub_text(text):
    for root in LOCAL_ROOTS:
        for variant in {root, root.replace("\\", "/"), root.replace("\\", "\\\\")}:
            text = text.replace(variant, "<LOCAL_ROOT>")
    return text

def copy_csv(src, dst):
    df = pd.read_csv(src, dtype=str, keep_default_na=False)
    drop = [c for c in df.columns if "path" in c.lower()]
    df = df.drop(columns=drop)
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_text(scrub_text(df.to_csv(index=False)), encoding="utf-8")

def copy_any(src, dst):
    if src.suffix.lower() == ".csv":
        copy_csv(src, dst)
    else:
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(scrub_text(src.read_text(encoding="utf-8", errors="replace")), encoding="utf-8")

if OUT_DIR.exists():
    shutil.rmtree(OUT_DIR)

n = 0
for f in MANIFEST_DIR.rglob("*"):
    if f.is_file() and f.suffix.lower() in KEEP_EXT:
        target = "locks" if "lock" in f.name.lower() else "manifests"
        copy_any(f, OUT_DIR / target / f.relative_to(MANIFEST_DIR)); n += 1

for name, root in RESULT_DIRS.items():
    for f in root.rglob("*"):
        if not f.is_file() or f.suffix.lower() in SKIP_EXT or f.suffix.lower() not in KEEP_EXT:
            continue
        rel = f.relative_to(root)
        if "lock" in f.name.lower():
            copy_any(f, OUT_DIR / "locks" / name / rel)
        elif rel.parts and rel.parts[0] == "analysis":
            copy_any(f, OUT_DIR / "results" / name / rel)
        elif f.name in {"summary.json", "history.csv", "config.json"}:
            copy_any(f, OUT_DIR / "results" / name / "runs" / rel)
        else:
            continue
        n += 1

lines = []
for f in sorted(OUT_DIR.rglob("*")):
    if f.is_file():
        h = hashlib.sha256(f.read_bytes()).hexdigest()
        lines.append(f"{h}  {f.relative_to(OUT_DIR).as_posix()}")
(OUT_DIR / "CHECKSUMS.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")

size = sum(f.stat().st_size for f in OUT_DIR.rglob("*") if f.is_file()) / 1024**2
print(f"{n} files exported to {OUT_DIR.resolve()} ({size:.1f} MB); checksums in CHECKSUMS.sha256")
hits = [f for f in OUT_DIR.rglob("*") if f.is_file() and re.search(r"[A-Za-z]:\\\\|[A-Za-z]:\\", f.read_text(encoding="utf-8", errors="ignore"))]
print("Files still containing a Windows path:", [str(h) for h in hits[:10]] or "none")
