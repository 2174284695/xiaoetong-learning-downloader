"""Paths and bundled tools shared by source and packaged builds."""
import os
import plistlib
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


FROZEN = getattr(sys, 'frozen', False)
SOURCE_DIR = Path(__file__).resolve().parent
LITE = FROZEN and 'Lite' in Path(sys.executable).name


@dataclass(frozen=True)
class CourseConfig:
    app_id: str
    cookie: str
    product_id: str
    download_dir: str
    host: str
    user_id: str = ''


def data_dir() -> Path:
    if not FROZEN:
        return SOURCE_DIR
    if sys.platform == 'darwin':
        root = Path.home() / 'Library' / 'Application Support'
    elif os.name == 'nt':
        root = Path(os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData' / 'Local')
    else:
        root = Path.home() / '.local' / 'share'
    return root / 'XiaoetongDownloader'


def default_download_dir() -> Path:
    if not FROZEN:
        return SOURCE_DIR / 'download'
    return Path.home() / 'Downloads' / 'XiaoetongDownloader'


def configure_browser() -> None:
    if FROZEN and not LITE:
        candidates = [Path(sys._MEIPASS) / 'ms-playwright']
        if sys.platform == 'darwin':
            candidates.append(Path(sys.executable).resolve().parents[1] /
                              'Resources' / 'ms-playwright')
        for browser_path in candidates:
            if browser_path.exists():
                os.environ['PLAYWRIGHT_BROWSERS_PATH'] = str(browser_path)
                break


def browser_channel() -> str:
    """Use one installed Chromium browser in the lightweight build."""
    if not LITE:
        return 'chromium'
    preferred = None
    if sys.platform == 'darwin':
        try:
            handlers = plistlib.loads((Path.home() / 'Library/Preferences/com.apple.LaunchServices/com.apple.launchservices.secure.plist').read_bytes()).get('LSHandlers', [])
            default = next((x.get('LSHandlerRoleAll', '') for x in handlers if x.get('LSHandlerURLScheme') == 'https'), '')
            preferred = {'com.google.chrome': 'chrome', 'com.microsoft.edgemac': 'msedge'}.get(default.lower())
        except (OSError, ValueError):
            pass
        candidates = (
            ('chrome', Path('/Applications/Google Chrome.app')),
            ('msedge', Path('/Applications/Microsoft Edge.app')),
            ('chrome', Path.home() / 'Applications/Google Chrome.app'),
            ('msedge', Path.home() / 'Applications/Microsoft Edge.app'),
        )
        for channel, path in sorted(candidates, key=lambda item: item[0] != preferred):
            if path.exists():
                return channel
    elif os.name == 'nt':
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\Shell\Associations\UrlAssociations\https\UserChoice') as key:
                program = winreg.QueryValueEx(key, 'ProgId')[0].lower()
            preferred = 'chrome' if 'chrome' in program else 'msedge' if 'edge' in program else None
        except (ImportError, OSError):
            pass
        roots = [Path(os.environ.get(k, '')) for k in ('PROGRAMFILES', 'PROGRAMFILES(X86)', 'LOCALAPPDATA') if os.environ.get(k)]
        candidates = (('chrome', 'Google/Chrome/Application/chrome.exe'),
                      ('msedge', 'Microsoft/Edge/Application/msedge.exe'))
        for channel, relative in sorted(candidates, key=lambda item: item[0] != preferred):
            if any((root / relative).exists() for root in roots):
                return channel
    raise FileNotFoundError('轻量版需要电脑已安装 Google Chrome 或 Microsoft Edge；也可以使用内置浏览器版')


def launch_browser(playwright, *, headless: bool):
    return playwright.chromium.launch(headless=headless, channel=browser_channel())


def ffmpeg_path() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except (ImportError, RuntimeError):
        executable = shutil.which('ffmpeg')
        if executable:
            return executable
    raise FileNotFoundError('未找到 ffmpeg，请安装 ffmpeg 或使用完整安装包')


def media_duration(path: Path) -> float:
    """Read MP4 duration from ffmpeg's probe output without a separate ffprobe."""
    try:
        result = subprocess.run([ffmpeg_path(), '-hide_banner', '-i', str(path)],
                                capture_output=True, text=True, timeout=30)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return 0.0
    match = re.search(r'Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)', result.stderr)
    if not match:
        return 0.0
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)
