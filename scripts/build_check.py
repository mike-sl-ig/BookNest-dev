"""BookNest 零第三方依赖的构建自检与可复现打包。

用法（仓库根目录）：python -X utf8 scripts/build_check.py
步骤：Python 语法编译 → JavaScript 语法检查 → 全部 unittest → 校验 UML 证据 → 打包 ZIP。
退出码为 0 表示所有步骤通过；结果写入 docs/evidence/build/ 与 docs/evidence/test/。
作者：王家浩　学号：2024214372
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_BUILD = ROOT / "docs" / "evidence" / "build"
EVIDENCE_TEST = ROOT / "docs" / "evidence" / "test"
EVIDENCE_BUILD.mkdir(parents=True, exist_ok=True)
EVIDENCE_TEST.mkdir(parents=True, exist_ok=True)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


log_lines: list[str] = []
steps: list[dict] = []


def say(line: str = "") -> None:
    print(line)
    log_lines.append(line)


def run_step(name: str, command: list[str], timeout: int = 120) -> subprocess.CompletedProcess:
    say(f"\n$ {' '.join(command)}")
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    proc = subprocess.run(
        command, cwd=ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        timeout=timeout, text=True, encoding="utf-8", errors="replace",
    )
    output = proc.stdout or ""
    say(output.rstrip())
    say(f"[{name}] exit_code={proc.returncode}")
    steps.append({"name": name, "command": command, "exit_code": proc.returncode})
    return proc


def main() -> int:
    started = time.time()
    say("BookNest · 构建自检")
    say(f"Python {platform.python_version()} · {platform.platform()} · workspace={ROOT.name}")

    # 1. Python 语法编译（不写字节码文件，保持工作区整洁）
    python_sources = sorted(
        p for p in ROOT.rglob("*.py")
        if not any(part in {".git", "__pycache__", ".venv", "venv", "data", "dist"} for part in p.parts)
    )
    say(f"\n[compile-python] 检查 {len(python_sources)} 个 Python 源文件")
    for path in python_sources:
        try:
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
        except SyntaxError as exc:
            say(f"FAIL {path.relative_to(ROOT)}: {exc}")
            steps.append({"name": "compile-python", "command": ["compile()", *python_sources], "exit_code": 1})
            write_reports(started, 1)
            return 1
    say("OK 所有 Python 源文件语法有效")
    steps.append({"name": "compile-python", "command": ["builtin compile()"], "exit_code": 0, "files": len(python_sources)})

    # 2. JavaScript 语法检查
    node = shutil.which("node") or shutil.which("nodejs")
    if not node:
        say("FAIL 未找到 Node.js，无法执行 JavaScript 语法检查")
        steps.append({"name": "check-javascript", "command": ["node", "--check", "static/app.js"], "exit_code": 127})
        write_reports(started, 1)
        return 1
    proc = run_step("check-javascript", [node, "--check", "static/app.js"])
    if proc.returncode != 0:
        write_reports(started, 1)
        return 1

    # 3. 全量 unittest（领域 + 安全 + 服务 + 真实 HTTP）
    proc = run_step("unittest", [sys.executable, "-X", "utf8", "-m", "unittest", "discover", "-s", "tests", "-v"], timeout=180)
    (EVIDENCE_TEST / "unittest.txt").write_text((proc.stdout or "").rstrip() + "\n", encoding="utf-8", newline="\n")
    if proc.returncode != 0:
        write_reports(started, proc.returncode)
        return proc.returncode
    import re
    match = re.search(r"Ran (\d+) tests?", proc.stdout or "")
    tests_run = int(match.group(1)) if match else None
    say(f"OK unittest：{tests_run} 项通过")

    # 4. 关键文件与 UML 证据完整性
    required = [
        "run.py", "app/server.py", "app/service.py", "app/domain.py",
        "static/index.html", "static/styles.css", "static/app.js", "static/favicon.svg",
        "docs/uml/use-case.png", "docs/uml/class-diagram.png", "docs/uml/state-diagram.png",
        "docs/uml/use-case.svg", "docs/uml/class-diagram.svg", "docs/uml/state-diagram.svg",
    ]
    asset_hashes = {}
    for relative in required:
        path = ROOT / relative
        if not path.is_file() or path.stat().st_size == 0:
            say(f"FAIL 缺少或为空：{relative}")
            write_reports(started, 1)
            return 1
        asset_hashes[relative] = {"bytes": path.stat().st_size, "sha256": sha256_file(path)}
        if path.suffix.lower() == ".png":
            with path.open("rb") as handle:
                if handle.read(8) != b"\x89PNG\r\n\x1a\n":
                    say(f"FAIL 不是有效 PNG：{relative}")
                    write_reports(started, 1)
                    return 1
    say(f"OK 关键文件与 UML 证据完整（{len(required)} 项）")
    steps.append({"name": "verify-artifacts", "command": ["required-files", "png-signature"], "exit_code": 0, "files": len(required)})

    # 5. 打包可部署源码 ZIP（不含数据库、缓存、证据大文件）
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    artifact = dist / "booknest-1.0.0.zip"
    include_globs = ["app/*.py", "static/*", "scripts/build_check.py", "run.py", "README.md", "requirements.txt"]
    with zipfile.ZipFile(artifact, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for pattern in include_globs:
            for path in sorted(ROOT.glob(pattern)):
                if path.is_file() and "__pycache__" not in path.parts:
                    archive.write(path, path.relative_to(ROOT).as_posix())
    with zipfile.ZipFile(artifact) as archive:
        bad = archive.testzip()
        members = archive.namelist()
    if bad:
        say(f"FAIL ZIP 校验失败：{bad}")
        write_reports(started, 1)
        return 1
    say(f"OK 构建产物：{artifact.relative_to(ROOT)} · {artifact.stat().st_size} bytes · {len(members)} 个文件")
    steps.append({"name": "package-zip", "command": ["zipfile", str(artifact.relative_to(ROOT))], "exit_code": 0})

    write_reports(started, 0, tests_run, tests_run, asset_hashes, artifact, members)
    say("\nBUILD SUCCESS ✅")
    return 0


def write_reports(started, exit_code, tests_run=None, tests_passed=None, asset_hashes=None, artifact=None, members=None):
    report = {
        "project": "BookNest 图书借阅管理系统",
        "author": "王家浩",
        "student_id": "2024214372",
        "built_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "duration_seconds": round(time.time() - started, 2),
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "exit_code": exit_code,
        "tests_run": tests_run,
        "tests_passed": tests_passed,
        "steps": steps,
        "artifacts": asset_hashes or {},
        "package": None if not artifact or not artifact.exists() else {
            "path": artifact.relative_to(ROOT).as_posix(),
            "bytes": artifact.stat().st_size,
            "sha256": sha256_file(artifact),
            "members": members or [],
        },
    }
    (EVIDENCE_BUILD / "build-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    (EVIDENCE_BUILD / "build.log").write_text("\n".join(log_lines) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    raise SystemExit(main())
