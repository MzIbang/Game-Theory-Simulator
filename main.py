import sys
from gui import launch_gui

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except AttributeError:
        pass

def main():
    # Launch GUI application
    try:
        launch_gui()
    except KeyboardInterrupt:
        sys.exit(0)

if __name__ == "__main__":
    main()
