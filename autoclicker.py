"""
Auto-clicker with menu. Press F6 to start/stop, Esc or Enter to return to menu.
"""
import time
import threading
import urllib.request
import os

try:
    from pynput.mouse import Controller as MouseController, Button
    from pynput.keyboard import Listener, Key
except ImportError:
    print("Installing pynput...")
    import subprocess
    subprocess.check_call(["pip", "install", "pynput"])
    from pynput.mouse import Controller as MouseController, Button
    from pynput.keyboard import Listener, Key

mouse = MouseController()
running = False
exit_program = False

# Settings (menu can change these)
interval = 0.01
click_button = Button.left


def on_press(key):
    global running, exit_program
    try:
        if key == Key.f6:
            running = not running
            status = "STARTED" if running else "STOPPED"
            print(f"\n[{status}]")
        if key == Key.esc:
            print("\nStopped. Back to menu.")
            running = False
            exit_program = True
            return False  # stop listener
    except AttributeError:
        pass


def do_download():
    """Download a file from a URL to the Downloads folder."""
    url = input("Enter URL to download: ").strip()
    if not url:
        print("  -> No URL entered.")
        return
    save_dir = os.path.join(os.path.expanduser("~"), "Downloads")
    os.makedirs(save_dir, exist_ok=True)
    filename = input("Save as (Enter = use name from URL): ").strip()
    if not filename:
        filename = url.split("/")[-1].split("?")[0] or "downloaded_file"
    filepath = os.path.join(save_dir, filename)
    try:
        print(f"  Downloading...")
        urllib.request.urlretrieve(url, filepath)
        print(f"  -> Saved to: {filepath}")
    except Exception as e:
        print(f"  -> Error: {e}")


def show_menu():
    global interval, click_button
    btn_name = "left" if click_button == Button.left else "right"
    while True:
        print("\n" + "=" * 30)
        print("       AUTO-CLICKER MENU")
        print("=" * 30)
        print(f"  Interval: {interval}s  |  Button: {btn_name}")
        print("-" * 30)
        print("  1. Set click interval (seconds)")
        print("  2. Set click button (left / right)")
        print("  3. Start clicking (F6=toggle, Esc=quit)")
        print("  4. Download file from URL")
        print("  5. Exit")
        print("=" * 30)
        choice = input("Choice [1-5]: ").strip()

        if choice == "1":
            raw = input("Interval in seconds (min 0.01) [0.01]: ").strip() or "0.01"
            try:
                interval = max(0.01, float(raw))
                print(f"  -> Interval set to {interval}s")
            except ValueError:
                print("  -> Invalid number, keeping current.")
        elif choice == "2":
            raw = input("Button (l=left, r=right) [l]: ").strip().lower() or "l"
            if raw.startswith("r"):
                click_button = Button.right
                btn_name = "right"
            else:
                click_button = Button.left
                btn_name = "left"
            print(f"  -> Button set to {btn_name}")
        elif choice == "3":
            return  # start clicking
        elif choice == "4":
            do_download()
        elif choice == "5":
            global exit_program
            exit_program = True
            return
        else:
            print("  -> Enter 1, 2, 3, 4, or 5.")


def click_loop():
    """Runs in background; does the actual clicking."""
    global exit_program, running, interval, click_button
    while not exit_program:
        try:
            if running:
                mouse.click(click_button, 1)
            time.sleep(interval if running else 0.05)
        except Exception:
            break


def main():
    global running, exit_program, interval, click_button
    print("\nAuto-Clicker starting...\n")
    while True:
        exit_program = False
        running = False
        show_menu()
        if exit_program:
            print("Goodbye.")
            return

        print("\nReady. Position cursor, then press F6 to start, F6 to stop.")
        print("Press Esc OR type here and press Enter to return to menu.\n")
        listener = Listener(on_press=on_press)
        listener.daemon = True
        listener.start()
        click_thread = threading.Thread(target=click_loop, daemon=True)
        click_thread.start()

        # Wait for Enter in terminal (so you can type and press Enter to go back)
        def wait_for_enter():
            input()
            global exit_program
            exit_program = True
        enter_thread = threading.Thread(target=wait_for_enter, daemon=True)
        enter_thread.start()

        while not exit_program:
            time.sleep(0.2)
        listener.stop()
        click_thread.join(timeout=0.5)


if __name__ == "__main__":
    main()
