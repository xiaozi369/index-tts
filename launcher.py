"""
IndexTTS 启动菜单 — 支持方向键选择
"""

import os
import sys
import subprocess
import msvcrt
import webbrowser


SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GIT_EXECUTABLE = os.path.normpath(
    os.path.join(SCRIPT_DIR, "..", "..", ".xiaoziya", "PortableGit", "bin", "git.exe")
)

FFMPEG_BIN_DIR = os.path.normpath(
    os.path.join(SCRIPT_DIR, "..", "..", ".xiaoziya", "ffmpeg", "bin")
)
if os.path.isdir(FFMPEG_BIN_DIR):
    os.environ["PATH"] = FFMPEG_BIN_DIR + os.pathsep + os.environ.get("PATH", "")


def git_pull():
    """尝试 git pull 拉取仓库最新代码，结果存入 UPDATE_MSG"""
    global UPDATE_MSG
    try:
        result = subprocess.run(
            [GIT_EXECUTABLE, "pull", "--rebase"],
            capture_output=True,
            text=True,
            timeout=30,
            cwd=SCRIPT_DIR,
        )
        if result.returncode == 0:
            output = result.stdout.strip()
            if output:
                UPDATE_MSG = output
            else:
                UPDATE_MSG = "✓ 已是最新版本，无需更新"
        else:
            UPDATE_MSG = f"⚠ {result.stderr.strip()}"
    except FileNotFoundError:
        UPDATE_MSG = "⚠ git 未安装，跳过自动更新"
    except subprocess.TimeoutExpired:
        UPDATE_MSG = "⚠ git pull 超时，跳过"
    except Exception as e:
        UPDATE_MSG = f"⚠ git pull 失败: {e}"

# ANSI 颜色
RESET = "\033[0m"
HIGHLIGHT = "\033[1;36m"

UPDATE_MSG = ""

PYTHON_EXECUTABLE = sys.executable

OPTIONS = [
    {
        "name": "启动 Web 界面",
        "file": "go-webui.py",
        "description": "启动 Gradio WebUI，可视化交互式语音合成",
    },
    {
        "name": "下载模型",
        "url": "https://pan.quark.cn/s/bfddc4317841",
        "description": "前往网盘下载模型文件",
    },
]


def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def show_menu(selected_index):
    clear_screen()
    print("=" * 50)
    print(f"   IndexTTS 启动选项 | {HIGHLIGHT}B站晓子ya{RESET}")
    print("=" * 50)
    if UPDATE_MSG:
        print(f"  {UPDATE_MSG}")
        print()

    for i, option in enumerate(OPTIONS):
        if i == selected_index:
            print(f"  → [{i+1}] {HIGHLIGHT}{option['name']}{RESET}")
        else:
            print(f"    [{i+1}] {option['name']}")
        if "description" in option:
            print(f"       {option['description']}")
        if i < len(OPTIONS) - 1:
            print()

    print()
    print("使用 ↑ ↓ 键选择，Enter 键确认")
    print("=" * 50)


def select_option():
    selected_index = 0
    show_menu(selected_index)

    while True:
        key = msvcrt.getch()

        if key == b"\xe0" or key == b"\x00":
            key = msvcrt.getch()
            if key == b"H":
                selected_index = (selected_index - 1) % len(OPTIONS)
                show_menu(selected_index)
            elif key == b"P":
                selected_index = (selected_index + 1) % len(OPTIONS)
                show_menu(selected_index)
        elif key == b"\r":
            return selected_index
        elif key in [str(i).encode() for i in range(1, len(OPTIONS) + 1)]:
            selected_index = int(key.decode()) - 1
            return selected_index
        elif key == b"\x1b":
            print("\n已取消启动")
            sys.exit(0)


def main():
    git_pull()

    try:
        while True:
            selected_index = select_option()
            option = OPTIONS[selected_index]

            print(f"\n您选择了：{option['name']}")

            if "url" in option:
                print(f"正在打开链接：{option['url']}")
                webbrowser.open(option["url"])
                print()
                continue  # 返回菜单
            else:
                target = os.path.join(SCRIPT_DIR, option["file"])
                subprocess.run([PYTHON_EXECUTABLE, "-s", target], cwd=SCRIPT_DIR)
                break  # 启动服务后退出

    except KeyboardInterrupt:
        print("\n\n程序已中断")
    except Exception as e:
        print(f"\n发生错误: {e}")
    finally:
        input("\n按任意键退出...")
        sys.exit(0)


if __name__ == "__main__":
    main()
