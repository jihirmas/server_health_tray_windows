import ctypes
import json
import pathlib
import sys
import threading
import time
from datetime import datetime

import requests
from PIL import Image, ImageDraw, ImageFont
import pystray
from pystray import MenuItem as item


CHECK_INTERVAL_SECONDS = 300
REQUEST_TIMEOUT_SECONDS = 5

_BASE_DIR = pathlib.Path(__file__).parent
_CONFIG_FILE = _BASE_DIR / "services.json"


def _load_services() -> list:
    if not _CONFIG_FILE.exists():
        ctypes.windll.user32.MessageBoxW(
            0,
            "services.json not found.\n\n"
            "Copy services.example.json → services.json "
            "and fill in your endpoints.",
            "Health Check Icons — Setup Required",
            0x10,
        )
        sys.exit(1)

    with open(_CONFIG_FILE, encoding="utf-8") as f:
        data = json.load(f)

    required = ("name", "letter", "url")
    for svc in data:
        missing = [k for k in required if k not in svc]
        if missing:
            ctypes.windll.user32.MessageBoxW(
                0,
                f"services.json: missing field(s) {missing} in entry {svc}.\n\n"
                "See services.example.json for the correct format.",
                "Health Check Icons — Config Error",
                0x10,
            )
            sys.exit(1)

    return data


SERVICES = _load_services()

_FONT_PATH = r"C:\Windows\Fonts\arialbd.ttf"


def _load_font(size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(_FONT_PATH, size)
    except (IOError, OSError):
        return ImageFont.load_default()


def create_icon(letter: str, ok: bool | None) -> Image.Image:
    image = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)

    if ok is True:
        bg = (40, 160, 70, 255)
    elif ok is False:
        bg = (210, 50, 50, 255)
    else:
        bg = (120, 120, 120, 255)

    draw.ellipse((4, 4, 60, 60), fill=bg)

    font = _load_font(36)
    bbox = draw.textbbox((0, 0), letter, font=font)
    w = bbox[2] - bbox[0]
    h = bbox[3] - bbox[1]
    x = (64 - w) / 2 - bbox[0]
    y = (64 - h) / 2 - bbox[1]
    draw.text((x, y), letter, fill="white", font=font)

    return image


def check_health(url: str) -> tuple[bool, str]:
    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS)
        if 200 <= response.status_code < 300:
            return True, f"OK - HTTP {response.status_code}"
        return False, f"ERROR - HTTP {response.status_code}"
    except requests.RequestException as exc:
        return False, f"ERROR - {exc.__class__.__name__}"


def health_loop(icon: pystray.Icon, letter: str, url: str, name: str, stop: threading.Event) -> None:
    while not icon.visible:
        time.sleep(0.1)
    while not stop.is_set() and icon.visible:
        ok, message = check_health(url)
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        icon.icon = create_icon(letter, ok)
        icon.title = f"{name}\n{message}\nÚltima revisión: {now}"
        stop.wait(timeout=CHECK_INTERVAL_SECONDS)


def force_check(icon: pystray.Icon, letter: str, url: str, name: str) -> None:
    ok, message = check_health(url)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    icon.icon = create_icon(letter, ok)
    icon.title = f"{name}\n{message}\nÚltima revisión: {now}"


def make_icon(svc: dict, on_exit):
    letter = svc["letter"]
    url = svc["url"]
    name = svc["name"].capitalize()
    stop = threading.Event()

    icon = pystray.Icon(
        f"health-{svc['name']}",
        icon=create_icon(letter, None),
        title=f"{name} - iniciando...",
        menu=pystray.Menu(
            item("Revisar ahora", lambda i, _: force_check(i, letter, url, name)),
            item("Salir", on_exit),
        ),
    )
    return icon, stop


def main() -> None:
    icons = []
    stops = []

    def close_all(*_):
        for s in stops:
            s.set()
        for ic in icons:
            try:
                ic.visible = False
                ic.stop()
            except Exception:
                pass

    pairs = [make_icon(svc, close_all) for svc in SERVICES]
    icons.extend(icon for icon, _ in pairs)
    stops.extend(stop for _, stop in pairs)

    for i, ((icon, stop), svc) in enumerate(zip(pairs, SERVICES)):
        letter = svc["letter"]
        url = svc["url"]
        name = svc["name"].capitalize()

        threading.Thread(
            target=health_loop,
            args=(icon, letter, url, name, stop),
            daemon=True,
        ).start()

        if i < len(pairs) - 1:
            threading.Thread(target=icon.run, daemon=True).start()

    pairs[-1][0].run()


if __name__ == "__main__":
    main()
