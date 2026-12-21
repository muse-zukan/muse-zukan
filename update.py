#!/usr/bin/env python3
"""新しい変身エントリを図鑑サイトに追加し、GitHub Pages へ push する。

使い方:
    python3 update.py <entry.json>

entry.json の形式:
    {"entryNo": 5, "word": "...", "description": "...",
     "transformedDate": "2026-12-21", "transformedTime": "20:00",
     "imagePath": "/path/to/icon.webp"}

同じ entryNo が既にあれば置換する。push に失敗したら非ゼロで終了する。
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
FORMS_PATH = BASE / "forms.json"
IMAGES_DIR = BASE / "images"
DEPLOY_KEY = BASE.parent / "deploy_key"


def run(cmd, **kwargs):
    print("+", " ".join(str(c) for c in cmd))
    return subprocess.run(cmd, cwd=BASE, check=True, **kwargs)


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: update.py <entry.json>", file=sys.stderr)
        return 2

    entry_input = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    entry_no = int(entry_input["entryNo"])
    image_src = Path(entry_input["imagePath"]).expanduser()
    if not image_src.is_file():
        print(f"image not found: {image_src}", file=sys.stderr)
        return 1

    IMAGES_DIR.mkdir(exist_ok=True)
    image_rel = f"images/{entry_no}.webp"
    if image_src.resolve() != (BASE / image_rel).resolve():
        shutil.copyfile(image_src, BASE / image_rel)

    entry = {
        "entryNo": entry_no,
        "word": entry_input["word"],
        "description": entry_input["description"],
        "transformedDate": entry_input["transformedDate"],
        "transformedTime": entry_input.get("transformedTime"),
        "image": image_rel,
    }

    if FORMS_PATH.exists():
        entries = json.loads(FORMS_PATH.read_text(encoding="utf-8"))
    else:
        entries = []
    entries = [e for e in entries if e.get("entryNo") != entry_no]
    entries.append(entry)
    entries.sort(key=lambda e: e.get("entryNo", 0))
    FORMS_PATH.write_text(
        json.dumps(entries, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    run([sys.executable, str(BASE / "build.py")])

    env = dict(os.environ)
    env["GIT_SSH_COMMAND"] = (
        f"ssh -i {DEPLOY_KEY} -o IdentitiesOnly=yes "
        f"-o StrictHostKeyChecking=accept-new"
    )

    run(["git", "add", "-A"])
    # 変更がなければコミットをスキップ（ただし push は試みる）
    status = subprocess.run(
        ["git", "status", "--porcelain"], cwd=BASE, capture_output=True, text=True
    )
    if status.stdout.strip():
        run(["git", "commit", "-m", f"No.{entry_no} {entry['word']}"])
    else:
        print("no changes to commit")

    try:
        run(["git", "push", "origin", "main"], env=env)
    except subprocess.CalledProcessError as e:
        print(f"git push failed (exit {e.returncode})", file=sys.stderr)
        return e.returncode or 1

    print(f"updated: No.{entry_no} {entry['word']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
