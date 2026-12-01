"""Entry point for Memora, the page replacement simulator.

Run with:  python main.py
"""

from ui.app import MemoraApp


def main() -> None:
    app = MemoraApp()
    app.mainloop()


if __name__ == "__main__":
    main()
