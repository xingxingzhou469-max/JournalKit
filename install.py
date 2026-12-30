"""Install only the self-contained skill in a project. No network or global edits."""
import argparse
from pathlib import Path
import shutil
import sys

BASE = Path(__file__).resolve().parent
SOURCE = BASE / "skills" / "journal-kit"


def install(client, project):
    root = project.expanduser().resolve(strict=True)
    if not root.is_dir():
        raise ValueError("请指定已存在的项目文件夹")
    target = root / {"codex": ".agents", "claude": ".claude"}[client] / "skills" / SOURCE.name
    if any(p.is_symlink() for p in (target, target.parent, target.parent.parent)):
        raise ValueError(f"安装路径含符号链接，请改用普通目录：{target}")
    files = [p.relative_to(SOURCE) for p in SOURCE.rglob("*")
             if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"]
    if Path("SKILL.md") not in files or Path("scripts/journal.py") not in files:
        raise ValueError("安装源不完整，请先解压完整发行包")
    if target.exists():
        if all((target/f).is_file() and (target/f).read_bytes() == (SOURCE/f).read_bytes()
               for f in files):
            return f"已安装，未改动 {target}"
        raise ValueError(f"已存在不同版本，未覆盖。请先备份或换项目：{target}")
    target.mkdir(parents=True)
    for f in files:
        (target/f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(SOURCE/f, target/f)
    return f"安装成功 {target}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("client", choices=("codex", "claude"))
    parser.add_argument("--project", type=Path, default=Path.cwd())
    args = parser.parse_args()
    try:
        print(install(args.client, args.project))
    except (OSError, ValueError) as error:
        sys.exit(str(error))
