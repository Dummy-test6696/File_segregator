"""
File Segregator - Organizes files into folders by type/format
Files are MOVED (not copied) from input to output by default.
Usage: python file_segregator.py <input_folder> [output_folder]
"""

import os
import shutil
import sys
import zipfile
import tarfile
from pathlib import Path
from collections import defaultdict

# ── Format → Folder mapping ──────────────────────────────────────────────────
FORMAT_MAP = {
    # Documents
    "pdf":  "Documents/PDF",
    "doc":  "Documents/Word", "docx": "Documents/Word",
    "odt":  "Documents/Word",
    "txt":  "Documents/Text", "rtf":  "Documents/Text",
    "md":   "Documents/Markdown", "markdown": "Documents/Markdown",
    "rst":  "Documents/Markdown",

    # Spreadsheets
    "xls":  "Spreadsheets/Excel", "xlsx": "Spreadsheets/Excel",
    "xlsm": "Spreadsheets/Excel", "xlsb": "Spreadsheets/Excel",
    "ods":  "Spreadsheets/OpenDocument",
    "csv":  "Spreadsheets/CSV",
    "tsv":  "Spreadsheets/CSV",

    # Presentations
    "ppt":  "Presentations/PowerPoint", "pptx": "Presentations/PowerPoint",
    "odp":  "Presentations/OpenDocument",

    # Images
    "jpg":  "Images/JPEG", "jpeg": "Images/JPEG",
    "png":  "Images/PNG",
    "gif":  "Images/GIF",
    "bmp":  "Images/BMP",
    "tif":  "Images/TIFF", "tiff": "Images/TIFF",
    "svg":  "Images/SVG",
    "webp": "Images/WebP",
    "ico":  "Images/Icons",
    "heic": "Images/HEIC", "heif": "Images/HEIC",
    "raw":  "Images/RAW", "cr2": "Images/RAW", "nef": "Images/RAW",

    # Audio
    "mp3":  "Audio/MP3",
    "wav":  "Audio/WAV",
    "flac": "Audio/FLAC",
    "aac":  "Audio/AAC",
    "ogg":  "Audio/OGG",
    "m4a":  "Audio/M4A",
    "wma":  "Audio/WMA",

    # Video
    "mp4":  "Video/MP4",
    "mov":  "Video/MOV",
    "avi":  "Video/AVI",
    "mkv":  "Video/MKV",
    "webm": "Video/WebM",
    "flv":  "Video/FLV",
    "wmv":  "Video/WMV",

    # Archives & Compressed
    "zip":  "Archives/ZIP",
    "tar":  "Archives/TAR",
    "gz":   "Archives/GZ", "tgz": "Archives/GZ",
    "bz2":  "Archives/BZ2",
    "xz":   "Archives/XZ",
    "7z":   "Archives/7Z",
    "rar":  "Archives/RAR",
    "zst":  "Archives/ZST",

    # Data & Config
    "json": "Data/JSON",
    "xml":  "Data/XML",
    "yaml": "Data/YAML", "yml": "Data/YAML",
    "toml": "Data/TOML",
    "ini":  "Data/Config",
    "cfg":  "Data/Config", "conf": "Data/Config",
    "env":  "Data/Config",
    "properties": "Data/Config",

    # Notebooks & Scientific
    "ipynb": "Notebooks/Jupyter",
    "rmd":   "Notebooks/RMarkdown",
    "nb":    "Notebooks/Mathematica",

    # Source Code
    "py":   "Code/Python",
    "js":   "Code/JavaScript", "mjs": "Code/JavaScript", "cjs": "Code/JavaScript",
    "ts":   "Code/TypeScript", "tsx": "Code/TypeScript",
    "jsx":  "Code/JavaScript",
    "java": "Code/Java",
    "c":    "Code/C_CPP", "h": "Code/C_CPP",
    "cpp":  "Code/C_CPP", "cc": "Code/C_CPP", "cxx": "Code/C_CPP",
    "cs":   "Code/CSharp",
    "go":   "Code/Go",
    "rs":   "Code/Rust",
    "rb":   "Code/Ruby",
    "php":  "Code/PHP",
    "swift":"Code/Swift",
    "kt":   "Code/Kotlin",
    "r":    "Code/R",
    "scala":"Code/Scala",
    "sh":   "Code/Shell", "bash": "Code/Shell", "zsh": "Code/Shell",
    "bat":  "Code/Shell", "cmd": "Code/Shell", "ps1": "Code/Shell",
    "sql":  "Code/SQL",
    "html": "Code/Web", "htm": "Code/Web",
    "css":  "Code/Web", "scss": "Code/Web", "sass": "Code/Web", "less": "Code/Web",

    # Fonts
    "ttf":  "Fonts", "otf": "Fonts", "woff": "Fonts", "woff2": "Fonts",

    # Executables & Binaries
    "exe":  "Executables/Windows", "msi": "Executables/Windows",
    "dmg":  "Executables/macOS", "pkg": "Executables/macOS",
    "deb":  "Executables/Linux", "rpm": "Executables/Linux",
    "bin":  "Executables/Binary", "so": "Executables/Binary",
    "dll":  "Executables/Binary",

    # 3D / CAD
    "obj":  "3D_Models", "stl": "3D_Models", "fbx": "3D_Models",
    "dae":  "3D_Models", "glb": "3D_Models", "gltf": "3D_Models",

    # Ebooks
    "epub": "Ebooks", "mobi": "Ebooks", "azw": "Ebooks",

    # Database
    "db":   "Database", "sqlite": "Database", "sqlite3": "Database",
    "mdb":  "Database", "accdb": "Database",
}

UNKNOWN_FOLDER = "Unknown_Formats"

# ─────────────────────────────────────────────────────────────────────────────

def get_dest_folder(ext: str) -> str:
    return FORMAT_MAP.get(ext.lower(), UNKNOWN_FOLDER)


def segregate_files(input_folder: str, output_folder: str, move: bool = True) -> dict:
    input_path  = Path(input_folder).resolve()
    output_path = Path(output_folder).resolve()

    if not input_path.exists():
        print(f"[ERROR] Input folder not found: {input_path}")
        sys.exit(1)

    output_path.mkdir(parents=True, exist_ok=True)

    stats     = defaultdict(int)
    errors    = []
    all_files = list(input_path.rglob("*"))
    files     = [f for f in all_files if f.is_file()]

    print(f"\n{'='*60}")
    print(f"  File Segregator")
    print(f"{'='*60}")
    print(f"  Input  : {input_path}")
    print(f"  Output : {output_path}")
    print(f"  Mode   : {'MOVE (default)' if move else 'COPY'}")
    print(f"  Files  : {len(files)} found")
    print(f"{'='*60}\n")

    for i, file_path in enumerate(files, 1):
        ext         = file_path.suffix.lstrip(".").lower()
        dest_folder = get_dest_folder(ext) if ext else UNKNOWN_FOLDER
        dest_dir    = output_path / dest_folder
        dest_dir.mkdir(parents=True, exist_ok=True)

        dest_file = dest_dir / file_path.name

        # Handle filename collisions
        if dest_file.exists():
            stem    = file_path.stem
            suffix  = file_path.suffix
            counter = 1
            while dest_file.exists():
                dest_file = dest_dir / f"{stem}_{counter}{suffix}"
                counter  += 1

        try:
            if move:
                shutil.move(str(file_path), str(dest_file))
            else:
                shutil.copy2(str(file_path), str(dest_file))
            stats[dest_folder] += 1
            print(f"  [{i:>5}/{len(files)}] {file_path.name:<45} → {dest_folder}")
        except Exception as e:
            errors.append((str(file_path), str(e)))
            print(f"  [ERROR] {file_path.name}: {e}")

    return dict(stats), errors


def print_summary(stats: dict, errors: list):
    print(f"\n{'='*60}")
    print("  SUMMARY")
    print(f"{'='*60}")
    total = sum(stats.values())
    for folder, count in sorted(stats.items()):
        bar = "█" * min(count, 40)
        print(f"  {folder:<40} {count:>5}  {bar}")
    print(f"{'─'*60}")
    print(f"  {'TOTAL':<40} {total:>5}")
    if errors:
        print(f"\n  ⚠ Errors ({len(errors)}):")
        for path, err in errors:
            print(f"    • {path}: {err}")
    print(f"{'='*60}\n")


def main():
    import argparse
    parser = argparse.ArgumentParser(
        description="Segregate files into folders by format/type. Files are MOVED by default."
    )
    parser.add_argument("input_folder",  help="Path to the folder containing mixed files")
    parser.add_argument("output_folder", nargs="?", default=None,
                        help="Path for sorted output (default: <input>_organized)")
    parser.add_argument("--copy", action="store_true",
                        help="Copy files instead of moving them (move is the default)")
    args = parser.parse_args()

    output = args.output_folder or r"C:\segregated_output"

    stats, errors = segregate_files(args.input_folder, output, move=not args.copy)
    print_summary(stats, errors)
    print(f"  ✅ Done! Output folder: {output}\n")


if __name__ == "__main__":
    main()
