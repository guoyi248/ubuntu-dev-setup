"""Only seed new VS Code runtime configs. Existing JSONC may contain custom flags."""

from pathlib import Path


def configure(home):
    path = home / ".vscode/argv.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf8") as out:
            out.write('{"locale":"zh-cn"}\n')
    except FileExistsError:
        print(
            "保留原 argv.json。如需中文，请在 VS Code 运行 Configure Display Language。"
        )


if __name__ == "__main__":
    configure(Path.home())
