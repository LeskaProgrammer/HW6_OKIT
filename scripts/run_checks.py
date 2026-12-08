import os
import platform
import shlex
import subprocess
import sys
from importlib.metadata import version
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    os.chdir(root)
    python = sys.executable
    checks = [
        (
            "1. black",
            [
                python,
                "-m",
                "black",
                "--check",
                "--diff",
                "src",
                "tests",
                "scripts",
                "vulture_whitelist.py",
                "vulture_tests_whitelist.py",
            ],
        ),
        ("2. flake8", [python, "-m", "flake8", "src", "--extend-ignore=CCR001"]),
        (
            "3. cognitive complexity",
            [
                python,
                "-m",
                "flake8",
                "src",
                "--max-cognitive-complexity=7",
                "--select=CCR001",
            ],
        ),
        ("4. pyrefly", [python, "-m", "pyrefly", "check"]),
        ("5. vulture src", [python, "-m", "vulture", "src", "vulture_whitelist.py"]),
        ("6. bandit src", [python, "-m", "bandit", "-r", "src"]),
        ("7. pytest", [python, "-m", "pytest", "-q"]),
        (
            "8. vulture tests",
            [python, "-m", "vulture", "tests", "vulture_tests_whitelist.py"],
        ),
        (
            "9. bandit tests",
            [python, "-m", "bandit", "-r", "tests", "--skip", "B101,B105"],
        ),
    ]
    origin = "GitHub Actions" if os.getenv("GITHUB_ACTIONS") else "локальный запуск"
    report = root / "reports" / "checks.md"
    report.parent.mkdir(exist_ok=True)
    packages = [
        "black",
        "flake8",
        "flake8-cognitive-complexity",
        "pyrefly",
        "vulture",
        "bandit",
        "pytest",
    ]
    text = f"# Результаты проверок\n\nИсточник: {origin}\n\nPython {platform.python_version()}\n\n"
    text += "\n".join(f"- {name}: {version(name)}" for name in packages) + "\n"
    code = 0
    for title, command in checks:
        result = subprocess.run(command, capture_output=True, text=True)
        output = result.stdout + result.stderr
        shown = shlex.join(["python", *command[1:]])
        text += (
            f"\n## {title}\n\nКоманда: `{shown}`\n\n"
            f"Код возврата: {result.returncode}\n\n```text\n{output.rstrip()}\n```\n"
        )
        report.write_text(text, encoding="utf-8")
        print(f"{title}: exit {result.returncode}\n{output}", flush=True)
        if result.returncode:
            code = result.returncode
            break
    if summary := os.getenv("GITHUB_STEP_SUMMARY"):
        with Path(summary).open("a", encoding="utf-8") as stream:
            stream.write(text)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
