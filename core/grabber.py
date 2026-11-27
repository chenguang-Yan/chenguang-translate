# -*- coding: utf-8 -*-
"""剪贴板取词：模拟 Ctrl+Insert / Ctrl+C 读取选中文本，随后还原剪贴板。

四条关键约定（都是踩过坑之后加的）：

1. **不碰非文本剪贴板**：截图工具（Ctrl+Alt+A 等）选中区域后会立刻把图片写入
   剪贴板。写标记或还原纯文本都会把截图冲掉，因此取词前先检查剪贴板是否含
   图片/文件，含则整个流程直接放弃；还原前再检查一次，防止取词期间截图工具
   才把图片写进来。
2. **标记 + 回读校验**：先往剪贴板写唯一标记，立刻回读确认写入成功；写入失败就
   直接放弃本次取词——否则会读到上一次的旧剪贴板内容，把它当成划词结果。
3. **标记内容一律判失败**：结果里出现 ``CG_MARK_`` 说明是并发取词时另一个线程
   写入的标记，绝不能当成划出的文字（曾出现把标记当单词弹窗的 bug）。
4. **全进程串行化**：同一时刻只允许一个取词流程。鼠标划词与快捷键取词分别跑在
   不同线程，并发时会互相覆盖标记。

按键策略：先用 Ctrl+Insert（几乎所有编辑器/浏览器都支持，且没有副作用），
失败再用 Ctrl+C；但前台是控制台窗口时不发 Ctrl+C——那会中断正在运行的命令。
"""
import os
import threading
import time
import uuid

import pyperclip
from pynput.keyboard import Controller, Key

import config

_kb = Controller()
_LOCK = threading.Lock()

MARK_PREFIX = "CG_MARK_"      # 纯 ASCII，避免被输入法/剪贴板规范化改掉
POLL_INTERVAL = 0.02
POLL_QUICK = 0.18             # Ctrl+Insert 的快速探测窗口
POLL_TIMEOUT = 0.50           # 补发 Ctrl+C 后 / 控制台窗口的等待上限
RETRY = 2
CLIP_TRIES = 3                # 剪贴板被占用时的重试次数

# Windows 剪贴板格式常量：图片 / 文件等非文本格式，取词时必须原样保留
CF_BITMAP = 2
CF_DIB = 8
CF_DIBV5 = 17
CF_HDROP = 15
CF_TIFF = 6
CF_ENHMETAFILE = 14
_BINARY_FORMATS = (CF_BITMAP, CF_DIB, CF_DIBV5, CF_HDROP, CF_TIFF, CF_ENHMETAFILE)

# 控制台类窗口：Ctrl+C 会中断前台进程，只允许用 Ctrl+Insert
_TERMINAL_CLASSES = {
    "consolewindowclass",              # conhost（cmd / powershell）
    "cascadia_hosting_window_class",   # Windows Terminal
    "mintty", "putty", "windowsterminal",
}


def _clipboard_has_binary() -> bool:
    """剪贴板是否含有图片/文件等非文本内容（截图工具刚截的图就属于这类）。

    用 Win32 API 直接枚举剪贴板格式，pyperclip 只能读文本、看不见图片。
    返回 True 时调用方必须完全不碰剪贴板，否则截图会被纯文本覆盖。
    """
    if os.name != "nt":
        return False
    try:
        import ctypes
        u = ctypes.windll.user32
        u.IsClipboardFormatAvailable.argtypes = [ctypes.c_uint]
        u.IsClipboardFormatAvailable.restype = ctypes.c_int
        for fmt in _BINARY_FORMATS:
            if u.IsClipboardFormatAvailable(fmt):
                return True
        # 截图工具还常注册 "PNG" / "JFIF" / "DIB" 等自定义格式，一并识别
        u.OpenClipboard.argtypes = [ctypes.c_void_p]
        u.OpenClipboard.restype = ctypes.c_int
        u.EnumClipboardFormats.argtypes = [ctypes.c_uint]
        u.EnumClipboardFormats.restype = ctypes.c_uint
        u.GetClipboardFormatNameW.argtypes = [ctypes.c_uint, ctypes.c_wchar_p, ctypes.c_int]
        u.GetClipboardFormatNameW.restype = ctypes.c_int
        u.CloseClipboard.argtypes = []
        u.CloseClipboard.restype = ctypes.c_int
        if not u.OpenClipboard(None):
            return False
        try:
            fmt = 0
            while True:
                fmt = u.EnumClipboardFormats(fmt)
                if not fmt:
                    break
                if fmt >= 0xC000:  # 注册格式区间
                    buf = ctypes.create_unicode_buffer(256)
                    if u.GetClipboardFormatNameW(fmt, buf, 256):
                        name = buf.value.lower()
                        if any(k in name for k in ("png", "jfif", "jpeg", "jpg",
                                                   "gif", "image", "bitmap", "dib", "tiff")):
                            return True
        finally:
            u.CloseClipboard()
    except Exception:
        pass
    return False


def _restore_text(text: str) -> None:
    """还原文本剪贴板；若期间有人写入图片/文件则放弃还原，保留其新内容。"""
    if _clipboard_has_binary():
        config.log_debug("取词期间剪贴板出现图片/文件，保留新内容不再还原文本")
        return
    _clip_set(text)


def _clip_get() -> str:
    for _ in range(CLIP_TRIES):
        try:
            return pyperclip.paste() or ""
        except Exception:
            time.sleep(0.02)
    return ""


def _clip_set(text: str) -> bool:
    for _ in range(CLIP_TRIES):
        try:
            pyperclip.copy(text)
            return True
        except Exception:
            time.sleep(0.02)
    return False


def _foreground_class() -> str:
    try:
        import ctypes

        u = ctypes.windll.user32
        hwnd = u.GetForegroundWindow()
        buf = ctypes.create_unicode_buffer(256)
        u.GetClassNameW(hwnd, buf, 256)
        return (buf.value or "").strip().lower()
    except Exception:
        return ""


def _send_copy(use_insert: bool) -> None:
    """发送复制键：Ctrl+Insert 或 Ctrl+C"""
    key = Key.insert if use_insert else "c"
    try:
        _kb.press(Key.ctrl)
        time.sleep(0.01)
        _kb.press(key)
        time.sleep(0.01)
        _kb.release(key)
        time.sleep(0.01)
        _kb.release(Key.ctrl)
    except Exception:
        pass


def _wait_clipboard_change(mark: str, timeout: float) -> str:
    """轮询剪贴板直到内容不再是标记；超时返回空串"""
    text = ""
    deadline = time.time() + timeout
    while time.time() < deadline:
        time.sleep(POLL_INTERVAL)
        text = _clip_get()
        if text and text != mark:
            return text
    return ""


def get_selected_text() -> str:
    """模拟复制键抓取当前应用中的选中文本；无选中/失败返回 ''。

    剪贴板中含图片/文件（如 Ctrl+Alt+A 截图）时整个流程跳过、绝不写入，
    保证截图内容不被纯文本覆盖。纯文本剪贴板会被原样还原。
    """
    if not _LOCK.acquire(timeout=0.05):
        # 另一个线程正在取词，本次直接放弃，避免互相污染标记
        return ""
    try:
        if _clipboard_has_binary():
            config.log_debug("剪贴板含图片/文件，跳过取词以保护剪贴板内容")
            return ""
        previous = _clip_get()
        is_terminal = _foreground_class() in _TERMINAL_CLASSES

        for attempt in range(RETRY):
            mark = MARK_PREFIX + uuid.uuid4().hex
            if not _clip_set(mark) or _clip_get() != mark:
                # 剪贴板被别的程序占用，不能继续——否则会把旧内容当结果
                return ""

            if is_terminal:
                # 控制台里绝不发 Ctrl+C（会中断正在运行的命令）
                _send_copy(True)
                text = _wait_clipboard_change(mark, POLL_TIMEOUT + 0.05)
            else:
                # 先 Ctrl+Insert：兼容面广且没有副作用，响应快就省掉补发
                _send_copy(True)
                text = _wait_clipboard_change(mark, POLL_QUICK)
                if not text:
                    # 部分应用（Qt / Java / 少数编辑器）不认 Ctrl+Insert
                    _send_copy(False)
                    text = _wait_clipboard_change(mark, POLL_TIMEOUT)

            if text and MARK_PREFIX not in text:
                _restore_text(previous)
                return text.strip()

            if attempt + 1 < RETRY:
                time.sleep(0.10)

        _restore_text(previous)
        return ""
    finally:
        _LOCK.release()
