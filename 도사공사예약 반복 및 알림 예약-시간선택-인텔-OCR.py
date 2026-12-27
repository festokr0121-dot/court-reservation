import ctypes, sys
import datetime
import time
import os
import json
import threading
import colorsys
import math
import random
import re
from collections import deque
from typing import Union
import tkinter as tk
from tkinter import ttk
import pyautogui
import keyboard
import subprocess
from tkcalendar import Calendar

# 실행 방식(더블클릭/IDE 실행 등)에 따라 현재 작업 폴더가 달라져도
# 항상 이 스크립트가 있는 폴더에 설정 파일을 저장/불러오기 하도록 고정한다.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
POPUP_LOG_DIR = os.path.join(BASE_DIR, "popup_logs")
_popup_log_lock = threading.Lock()
_manual_recovery_trace = None
_manual_recent_events = deque(maxlen=300)
MANUAL_RECENT_EVENT_MAX_AGE_SEC = 120.0
REFRESH_FOCUS_X = 766
REFRESH_FOCUS_Y = 373
REFRESH_PRE_F5_DELAY_SEC = 0.25
AUTO_START_FIRST_CLICK_X = 235
AUTO_START_FIRST_CLICK_Y = 325
AUTO_START_AFTER_FIRST_CLICK_DELAY_SEC = 0.1
AUTO_START_NOT_PERIOD_CHECK_X = 665
AUTO_START_NOT_PERIOD_CHECK_Y = 207
AUTO_START_NOT_PERIOD_COLOR = (0, 0, 0)
AUTO_START_RETRY_BLUE_COLOR = (11, 87, 208)
AUTO_START_NOT_PERIOD_COLORS = (AUTO_START_NOT_PERIOD_COLOR, AUTO_START_RETRY_BLUE_COLOR)
AUTO_START_LOADING_CHECK_X = 56
AUTO_START_LOADING_CHECK_Y = 60
AUTO_START_LOADING_COLOR = (39, 35, 32)
AUTO_START_LOADING_COLOR_TOL = 10
AUTO_START_LOADING_POLL_SEC = 0.005
AUTO_START_LOADING_TIMEOUT_SEC = 10.0
AUTO_START_AFTER_LOADING_DELAY_SEC = 0.1
AUTO_START_RETRY_CLICK_DELAY_SEC = 0.5
AUTO_START_NEXT_MONTH_CLICK_X = 682
AUTO_START_NEXT_MONTH_CLICK_Y = 675
AUTO_START_AFTER_NEXT_CLICK_DELAY_SEC = 0.1
AUTO_START_AFTER_PAGE_DOWN_DELAY_SEC = 0.15
MANUAL_START_AFTER_PAGE_DOWN_DELAY_SEC = 0.15
MANUAL_START_RETRY_AFTER_PAGE_UP_DELAY_SEC = 1.0
MANUAL_STALL_BEFORE_PAGE_UP_DELAY_SEC = 1.0
MANUAL_STALL_FAILURE_LIMIT = 3
MANUAL_START_POPUP_CLOSE_TIMEOUT_SEC = 1.0
MANUAL_POPUP_RECLICK_DELAY_SEC = 0.1
MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC = 1.0
MANUAL_ERROR_POPUP_POSITION = (665, 207)
MANUAL_ERROR_POPUP_COLOR = (39, 35, 32)
MANUAL_ERROR_POPUP_HOVER_COLOR = (0, 0, 0)
ALREADY_RESERVED_POPUP_POSITION = (665, 207)
ALREADY_RESERVED_POPUP_COLOR = (11, 87, 208)
MANUAL_DEV_POPUP_POSITION = (579, 705)
MANUAL_DEV_POPUP_COLOR = (240, 248, 255)
MANUAL_DEV_POPUP_PAGE_UP_DELAY_SEC = 0.5
AUTO_START_AFTER_LIST_COMPLETE_DELAY_SEC = 0.15
AUTO_START_AFTER_LIST_PAGE_UP_DELAY_SEC = 0.5
AUTO_START_PAGE_UP_RETRY_DELAY_SEC = 0.15
AUTO_RECOVERY_ENABLED = True
STARTUP_STRONG_PRECHECK_ENABLED = True
RESERVATION_LIGHT_CHECK_ENABLED = True
RECOVERY_RETRY_LIMIT = 2
RECOVERY_WARMUP_DELAY_SEC = 0.03

# ============================
# 창 열림 색상감지 시간(한곳 관리)
# ============================
TIME_WINDOW_OPEN_TIMEOUT_SEC = 0.50
COURT_WINDOW_OPEN_TIMEOUT_SEC = 1.0
USAGE_WINDOW_OPEN_TIMEOUT_SEC = 1.0
PEOPLE_WINDOW_OPEN_TIMEOUT_SEC = 1.0
PEOPLE_NEXT_STEP_MARKER_TIMEOUT_SEC = 1.0
PAYMENT_WINDOW_OPEN_TIMEOUT_SEC = 1.0
TIME_WINDOW_CLOSE_TIMEOUT_SEC = 1.0
COURT_WINDOW_CLOSE_TIMEOUT_SEC = 1.0
USAGE_WINDOW_CLOSE_TIMEOUT_SEC = 1.0
PAYMENT_WINDOW_CLOSE_TIMEOUT_SEC = 1.0
PAYMENT_WINDOW_OPEN_RETRY_TIMEOUT_SEC = 1.0
PAYMENT_WINDOW_OPEN_FINAL_TIMEOUT_SEC = 1.0
WINDOW_DETECT_POLL_INTERVAL_SEC = 0.005
SAFE_SLEEP_TICK_SEC = 1.0 / 120.0
NEXT_RESERVATION_TRANSITION_DELAY_SEC = 0.18
MANUAL_RESERVATION_WAIT_BASE_SEC = 5.0
MANUAL_RESERVATION_WAIT_JITTER_SEC = 3.0
RESERVATION_START_CLICK_REPEAT_WAIT_BASE_SEC = 5.0
RESERVATION_START_CLICK_REPEAT_WAIT_JITTER_SEC = 2.0
RESERVATION_START_CLICK_REPEAT_BATCH_WAIT_BASE_SEC = 60.0
RESERVATION_START_CLICK_REPEAT_BATCH_WAIT_JITTER_SEC = 10.0
RESERVATION_START_CLICK_REPEAT_COUNT_JITTER = 3
DATE_CLICK_PREP_DELAY_SEC = 0.01
DATE_CLICK_BEFORE_CLICK_DELAY_SEC = 0.01
TIME_WINDOW_OPEN_MAX_RETRIES = 1
WINDOW_OPEN_MARKER_MAX_WAIT_SEC = 0.5
WINDOW_OPEN_RETRY_DELAY_SEC = 0.03
TIME_WINDOW_CANCEL_MAX_ATTEMPTS = 2
TIME_WINDOW_OPEN_RETRY_GAP_SEC = 0.01
TIME_WINDOW_OPEN_TIMEOUT_STEPS_SEC = [0.50, 0.50]
TIME_WINDOW_USE_BRIGHTNESS_FALLBACK = False
# Extra marker-only wait after a failed open check, to catch slow-opening time windows.
TIME_WINDOW_LATE_OPEN_GRACE_SEC = 0.5
# Same extra marker-only wait for the court/usage/people/payment windows.
WINDOW_LATE_OPEN_GRACE_SEC = 0.5
NEXT_RESERVATION_AFTER_ESC = "NEXT_RESERVATION_AFTER_ESC"
PEOPLE_STAGE_TEST_LOG_ENABLED = False
WINDOW_OPEN_STABLE_HITS = 1
WINDOW_CLOSE_STABLE_HITS = 2
WINDOW_TRANSITION_MAX_RECLICKS = 2
AUTO_F2_TICK_MS = 100
AUTO_REPEAT_TICK_MS = 200
ESC_POLL_TICK_MS = 20
PAYMENT_WINDOW_MARKERS = [
    (492, 899),
    (574, 893),
]
PAYMENT_WINDOW_MARKER_REQUIRED_HITS = 1
TIME_WINDOW_MARKERS = [
    (478, 812),
    (559, 806),
]
TIME_WINDOW_MARKER_REQUIRED_HITS = 1
COURT_WINDOW_MARKERS = [
    (495, 852),
    (573, 852),
]
COURT_WINDOW_MARKER_REQUIRED_HITS = 1
USAGE_WINDOW_MARKERS = [
    (494, 821),
    (573, 819),
]
USAGE_WINDOW_MARKER_REQUIRED_HITS = 1
USAGE_TYPE_SELECTED_MARKERS = [
    (529, 545),
    (559, 568),
]
PEOPLE_WINDOW_MARKERS = [
    (498, 1003),
]
PEOPLE_WINDOW_MARKER_REQUIRED_HITS = 1
POPUP_ESC_INTERVAL_SEC = 0.1


def ensure_admin():
    """Relaunch as admin so key/mouse input and w32tm sync are more reliable."""
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        is_admin = False

    if not is_admin:
        ctypes.windll.shell32.ShellExecuteW(
            None,
            "runas",
            sys.executable,
            " ".join(sys.argv),
            None,
            1,
        )
        sys.exit()

def settings_path(filename):
    return os.path.join(BASE_DIR, filename)

def log_popup_event(message, *, persist=False):
    now = datetime.datetime.now()
    line = f"{now.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]} {message}"
    print(line)
    _manual_recent_events.append((time.monotonic(), line))
    if _manual_recovery_trace is not None:
        _manual_recovery_trace.append(line)
        return
    if not persist:
        return
    path = os.path.join(POPUP_LOG_DIR, f"popup_{now:%Y%m%d}.log")
    try:
        with _popup_log_lock:
            os.makedirs(POPUP_LOG_DIR, exist_ok=True)
            with open(path, "a", encoding="utf-8") as log_file:
                log_file.write(line + "\n")
    except OSError as exc:
        print(f"[POPUP-LOG-ERROR] path={path!r} error={exc!r}", file=sys.stderr)
        raise


def begin_manual_recovery_trace(stage):
    global _manual_recovery_trace
    cutoff = time.monotonic() - MANUAL_RECENT_EVENT_MAX_AGE_SEC
    _manual_recovery_trace = [
        line for recorded_at, line in _manual_recent_events if recorded_at >= cutoff
    ]
    log_popup_event(
        f"[MANUAL-RECOVERY-TRACE] event=begin stage={stage} "
        f"failure_limit={MANUAL_STALL_FAILURE_LIMIT}"
    )


def discard_manual_recovery_trace(reason):
    global _manual_recovery_trace
    if _manual_recovery_trace is not None:
        print(f"[MANUAL-RECOVERY-TRACE] event=discard reason={reason}")
    _manual_recovery_trace = None


def persist_manual_recovery_trace():
    global _manual_recovery_trace
    if _manual_recovery_trace is None:
        return
    now = datetime.datetime.now()
    _manual_recovery_trace.append(
        f"{now.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]} "
        "[MANUAL-RECOVERY-TRACE] event=restart-click-complete result=RECORDED"
    )
    path = os.path.join(POPUP_LOG_DIR, f"popup_{now:%Y%m%d}.log")
    try:
        with _popup_log_lock:
            os.makedirs(POPUP_LOG_DIR, exist_ok=True)
            with open(path, "a", encoding="utf-8") as log_file:
                log_file.write("\n".join(_manual_recovery_trace) + "\n")
    except OSError as exc:
        print(f"[POPUP-LOG-ERROR] path={path!r} error={exc!r}", file=sys.stderr)
        raise
    finally:
        _manual_recovery_trace = None
        _manual_recent_events.clear()


def log_manual_recovery_trace(message):
    if _manual_recovery_trace is not None:
        log_popup_event(f"[MANUAL-RECOVERY-TRACE] {message}")


def log_manual_diagnostic(message):
    mode_var = globals().get("f2_mode_var")
    if mode_var is not None and mode_var.get() == "manual":
        log_popup_event(f"[MANUAL-DIAG] {message}")


def describe_window(hwnd):
    user32 = ctypes.windll.user32
    if not hwnd or not user32.IsWindow(hwnd):
        return f"hwnd={hwnd} valid=False"
    title = ctypes.create_unicode_buffer(user32.GetWindowTextLengthW(hwnd) + 1)
    user32.GetWindowTextW(hwnd, title, len(title))
    class_name = ctypes.create_unicode_buffer(256)
    if not user32.GetClassNameW(hwnd, class_name, len(class_name)):
        log_manual_diagnostic(f"window-class-read-failed hwnd={hwnd}")
    pid = ctypes.c_ulong()
    if not user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid)):
        log_manual_diagnostic(f"window-process-read-failed hwnd={hwnd}")
    return f"hwnd={hwnd} title={title.value!r} class={class_name.value!r} pid={pid.value}"


def log_manual_window_state(stage, target_hwnd=None):
    mode_var = globals().get("f2_mode_var")
    if mode_var is None or mode_var.get() != "manual":
        return
    foreground = ctypes.windll.user32.GetForegroundWindow()
    target = get_browser_hwnd() if target_hwnd is None else target_hwnd
    log_manual_diagnostic(
        f"window-stage={stage} target=[{describe_window(target)}] "
        f"foreground=[{describe_window(foreground)}] matches={target == foreground}"
    )


def log_click_event(x, y, click_type, action=None):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    action_text = f" action={action}" if action else ""
    print(f"[CLICK] {timestamp} type={click_type} coord=({x},{y}){action_text}")


def logged_click(*args, double=False, action=None, pause_after=True):
    if not args:
        x, y = pyautogui.position()
    elif len(args) == 1:
        x, y = args[0]
    else:
        x, y = args[:2]

    click_type = "double" if double else "single"
    log_click_event(x, y, click_type, action=action)

    log_manual_window_state(f"click-before coord=({x},{y}) action={action!r}")
    if double:
        result = pyautogui.doubleClick(x, y)
    else:
        result = pyautogui.click(x, y, _pause=pause_after)
    log_manual_window_state(f"click-after coord=({x},{y}) action={action!r}")
    return result


def logged_date_click(date_text, x, y, reservation_id=None, attempt=None):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    reservation = f" reservation={reservation_id}" if reservation_id is not None else ""
    attempt_text = f" attempt={attempt}" if attempt is not None else ""
    print(
        f"[DATE-CLICK] {timestamp}{reservation}{attempt_text} "
        f"date={date_text} coord=({x},{y})"
    )
    return logged_click(x, y)


# PyAutoGUI's default pause is 0.1 seconds after every call. Explicitly
# control timing through the application's delay variables instead.
pyautogui.PAUSE = 0.01
pyautogui.MINIMUM_DURATION = 0

# ============================
# OS 클릭 (저수준 클릭)
# ============================
def os_click(x, y):
    log_click_event(x, y, "single")
    ctypes.windll.user32.SetCursorPos(x, y)
    ctypes.windll.user32.mouse_event(2, 0, 0, 0, 0)  # left down
    time.sleep(0.01)
    ctypes.windll.user32.mouse_event(4, 0, 0, 0, 0)  # left up


# ============================
# ★ 초고속 픽셀 읽기 엔진 ★
# ============================
_screen_hdc = None


def _get_screen_hdc():
    global _screen_hdc
    if _screen_hdc is None:
        _screen_hdc = ctypes.windll.user32.GetDC(0)
    return _screen_hdc


def release_screen_hdc():
    global _screen_hdc
    if _screen_hdc is not None:
        ctypes.windll.user32.ReleaseDC(0, _screen_hdc)
        _screen_hdc = None


def fast_pixel(x, y):
    hdc = _get_screen_hdc()
    color = ctypes.windll.gdi32.GetPixel(hdc, x, y)
    if color == 0xFFFFFFFF:
        # DC가 무효 상태인 경우 1회 재획득 후 재시도한다.
        release_screen_hdc()
        hdc = _get_screen_hdc()
        color = ctypes.windll.gdi32.GetPixel(hdc, x, y)
        if color == 0xFFFFFFFF:
            return 0, 0, 0
    r = color & 0xff
    g = (color >> 8) & 0xff
    b = (color >> 16) & 0xff
    return r, g, b

# ============================
# ★ 강화된 픽셀 읽기 엔진 (안정화 버전)
# ============================
def fast_pixel_strong(x, y):
    r_total = g_total = b_total = 0
    for _ in range(2):  # 2회 샘플링(속도 우선)
        r, g, b = fast_pixel(x, y)
        r_total += r
        g_total += g
        b_total += b
        # 샘플 간 sleep 제거: 감지 지연을 줄인다.

    return r_total // 2, g_total // 2, b_total // 2


# ============================
# ★ OCR 시간창 제목 감지 (Windows 내장 OCR)
# ============================
TIME_WINDOW_OCR_ENABLED = True
TIME_WINDOW_OCR_TEXT = "시간선택"
# (left, top, width, height) 시간선택 팝업 제목 영역. 화면에 맞게 조정.
TIME_WINDOW_OCR_REGION = (410, 230, 120, 50)
TIME_WINDOW_OCR_SCALE = 2
TIME_SLOT_OCR_REGION = (221, 184, 522, 714)
CALENDAR_MONTH_OCR_REGION = (164, 642, 658, 72)
CALENDAR_MONTH_OCR_TIMEOUT_SEC = 0.5
CALENDAR_MONTH_OCR_INTERVAL_SEC = 0.15
# Marker/OCR fallback limits are defined with the window timing settings above.
WINDOW_DIAGNOSTIC_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "window_detection_diagnostics"
)
WINDOW_DIAGNOSTIC_RETENTION_SEC = 3 * 60 * 60
WINDOW_DIAGNOSTIC_CLEANUP_INTERVAL_MS = 10 * 60 * 1000
_last_window_ocr_images = {}
_last_window_ocr_errors = {}
last_time_window_ocr = ""
_ocr_engine = None
_ocr_error_logged = False
_calendar_ocr_error_logged = False
WINDOW_OCR_TITLES = {
    "time": (TIME_WINDOW_OCR_TEXT, TIME_WINDOW_OCR_REGION),
    "court": ("코트선택", (410, 190, 120, 40)),
    "usage": ("이용구분", (410, 220, 120, 40)),
    "people": ("인원선택", (410, 210, 120, 40)),
    "payment": ("결제하기", (410, 140, 120, 50)),
}

WARMUP_REGION = (273, 384, 414, 106)
WARMUP_POINTS = ((273, 384), (479, 436), (686, 489))
WARMUP_STEPS = ((300, False, False), (240, True, False),
                (180, False, True), (120, True, False), (10, True, False))
_warmup_target = None
_warmup_completed = set()
_warmup_busy = False
_warmup_last_check = None
_warmup_setting = None
_reservation_activity = 0
_run_summary = None


def start_run_summary(label):
    global _run_summary
    _run_summary = {
        "label": label,
        "started_at": datetime.datetime.now(),
        "attempts": 0,
        "success": 0,
        "next": 0,
        "fail": 0,
        "durations": [],
        "time_window_fail": 0,
        "stage_fail": {},
        "printed": False,
    }


def record_run_attempt(result, elapsed_sec, had_exception=False):
    if _run_summary is None:
        return
    _run_summary["attempts"] += 1
    _run_summary["durations"].append(max(0.0, float(elapsed_sec)))
    if result in ("DONE", "NEXT_RESERVATION", NEXT_RESERVATION_AFTER_ESC):
        _run_summary["success"] += 1
        if result in ("NEXT_RESERVATION", NEXT_RESERVATION_AFTER_ESC):
            _run_summary["next"] += 1
    else:
        # STOP 및 예외 종료, 기타 비정상 결과는 실패로 집계한다.
        _run_summary["fail"] += 1


def record_time_window_open_result(matched):
    if _run_summary is None:
        return
    if not matched:
        _run_summary["time_window_fail"] += 1


def record_run_stage_fail(stage):
    if _run_summary is None:
        return
    stage_fail = _run_summary["stage_fail"]
    stage_fail[stage] = stage_fail.get(stage, 0) + 1


def print_run_summary_once(reason):
    if _run_summary is None or _run_summary.get("printed"):
        return

    durations = _run_summary["durations"]
    avg_sec = (sum(durations) / len(durations)) if durations else 0.0
    max_sec = max(durations) if durations else 0.0
    total_elapsed = (datetime.datetime.now() - _run_summary["started_at"]).total_seconds()
    stage_fail = _run_summary["stage_fail"]
    stage_fail_text = ",".join(
        f"{stage}:{stage_fail[stage]}"
        for stage in ("time", "court", "usage", "people", "payment")
        if stage_fail.get(stage)
    ) or "none"
    print(
        "[RUN-SUMMARY] "
        f"label={_run_summary['label']} reason={reason} "
        f"attempts={_run_summary['attempts']} success={_run_summary['success']} next={_run_summary['next']} fail={_run_summary['fail']} "
        f"avg_sec={avg_sec:.3f} max_sec={max_sec:.3f} "
        f"time_window_fail={_run_summary['time_window_fail']} "
        f"stage_fail={sum(stage_fail.values())}[{stage_fail_text}] "
        f"elapsed_sec={total_elapsed:.3f}"
    )
    _run_summary["printed"] = True


def track_reservation_activity(function):
    from functools import wraps

    @wraps(function)
    def wrapped(*args, **kwargs):
        global _reservation_activity
        _reservation_activity += 1
        try:
            return function(*args, **kwargs)
        finally:
            _reservation_activity -= 1
    return wrapped


def read_repeat_count_base(variable, fallback):
    try:
        return max(1, int(variable.get()))
    except (tk.TclError, TypeError, ValueError):
        return fallback


def choose_repeat_count(base, jitter):
    return random.randint(max(1, base - jitter), base + jitter)


def run_readonly_warmup(label, pixels=True, matching=False):
    """Prime the reservation OCR path on the UI thread, without screen input.

    Empty OCR text is valid on a blank region, not a recognition accuracy test.
    Matching uses a synthetic in-memory image; no site elements are searched.
    """
    global _warmup_busy
    if _warmup_busy:
        return False
    _warmup_busy = True
    started = time.perf_counter()
    stage = "screenshot"
    try:
        image = pyautogui.screenshot(region=WARMUP_REGION)
        capture_ms = (time.perf_counter() - started) * 1000
        stage = "ocr"
        ocr_started = time.perf_counter()
        if TIME_WINDOW_OCR_SCALE != 1:
            image = image.resize(
                (image.width * TIME_WINDOW_OCR_SCALE, image.height * TIME_WINDOW_OCR_SCALE)
            )
        text = _ocr_recognize_text(image)
        ocr_ms = (time.perf_counter() - ocr_started) * 1000
        print(
            f"[WARMUP] {datetime.datetime.now():%H:%M:%S.%f} label={label} "
            f"capture_ms={capture_ms:.1f} ocr_ms={ocr_ms:.1f} text={text!a}"
        )
        if pixels:
            stage = "pixel"
            pixel_started = time.perf_counter()
            samples = [(point, fast_pixel(*point)) for point in WARMUP_POINTS]
            fast_pixel_strong(*WARMUP_POINTS[1])
            print(
                f"[WARMUP] label={label} pixels={samples} "
                f"pixel_ms={(time.perf_counter() - pixel_started) * 1000:.1f}"
            )
        if matching:
            stage = "image-match"
            from PIL import Image, ImageDraw
            matching_started = time.perf_counter()
            pattern = Image.new("RGB", (32, 24), "white")
            draw = ImageDraw.Draw(pattern)
            draw.rectangle((2, 3, 14, 17), fill="black")
            draw.line((0, 23, 31, 0), fill="red", width=3)
            haystack = Image.new("RGB", (100, 80), "gray")
            haystack.paste(pattern, (37, 29))
            found = pyautogui.locate(pattern, haystack)
            if found is None or (found.left, found.top) != (37, 29):
                raise RuntimeError(f"Synthetic image match failed: {found!r}")
            print(
                f"[WARMUP] label={label} synthetic_match=PASS "
                f"match_ms={(time.perf_counter() - matching_started) * 1000:.1f}"
            )
        status.set(f"워밍업 완료: {label} (빈 영역 OCR은 빈 문자열 정상)")
        return True
    except Exception as exc:
        # Optional preparation must report failures without claiming readiness.
        print(f"[WARMUP-FAIL] label={label} stage={stage} error={exc!a}")
        status.set(f"워밍업 실패: {label}/{stage} - 로그 확인, 예약 로직은 변경 없음")
        return False
    finally:
        _warmup_busy = False
        print(
            f"[WARMUP-END] label={label} "
            f"total_ms={(time.perf_counter() - started) * 1000:.1f}"
        )


def prepare_warmup_target(now, setting):
    """Keep the deadline fixed across midnight/target time and clock resyncs."""
    global _warmup_target, _warmup_last_check, _warmup_setting
    if (
        setting != _warmup_setting
        or (_warmup_target is not None and _warmup_target.date() < now.date())
    ):
        _warmup_setting = setting
        _warmup_target = now.replace(
            hour=setting[0], minute=setting[1], second=setting[2], microsecond=0
        )
        if _warmup_target < now:
            _warmup_target += datetime.timedelta(days=1)
        _warmup_completed.clear()
        _warmup_last_check = now
    return _warmup_target


def check_readonly_warmup(now, target):
    """Run each due step once; skip missed steps and stop starting at T-2s."""
    global _warmup_last_check
    previous = _warmup_last_check
    _warmup_last_check = now
    remaining = (target - now).total_seconds()
    if (
        not warmup_enabled_var.get() or remaining <= 2
        or _reservation_activity or auto_repeat_running
    ):
        return
    for seconds, pixels, matching in WARMUP_STEPS:
        if seconds in _warmup_completed:
            continue
        due = target - datetime.timedelta(seconds=seconds)
        if now < due:
            continue
        _warmup_completed.add(seconds)
        if previous is None or previous >= due or (now - due).total_seconds() > 2:
            print(f"[WARMUP-SKIP] step=T-{seconds}s reason=missed")
            continue
        run_readonly_warmup(f"T-{seconds}s", pixels=pixels, matching=matching)
        if (target - datetime.datetime.now()).total_seconds() <= 2:
            print("[WARMUP-LATE] Preparation overran T-2s; inspect timing before live use")
        # Never queue several expensive steps after a delayed callback.
        break


def test_readonly_warmup_now():
    if running or auto_repeat_running or _warmup_busy or _reservation_activity:
        status.set("예약 실행 중에는 워밍업 테스트를 할 수 없습니다")
        return
    if f2_mode_var.get() == "auto" and not emergency_stop:
        now = datetime.datetime.now()
        try:
            setting = (int(hour_var.get()), int(min_var.get()), int(sec_var.get()))
            target = prepare_warmup_target(now, setting)
        except (ValueError, tk.TclError) as exc:
            print(f"[WARMUP-FAIL] invalid target: {exc!a}")
            status.set("목표시간 입력 오류 - 시/분/초 확인")
            return
        if 0 <= (target - now).total_seconds() <= 10:
            status.set("목표시간 10초 전부터 즉시 워밍업 테스트 금지")
            return
    run_readonly_warmup("manual-test", matching=True)


def _ocr_recognize(image):
    """PIL 이미지를 Windows OCR로 읽어 결과를 반환한다."""
    import asyncio
    import io
    from winrt.windows.globalization import Language
    from winrt.windows.graphics.imaging import BitmapDecoder
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.storage.streams import (
        DataWriter,
        InMemoryRandomAccessStream,
    )

    global _ocr_engine
    if _ocr_engine is None:
        _ocr_engine = OcrEngine.try_create_from_language(Language("ko"))
        if _ocr_engine is None:
            _ocr_engine = OcrEngine.try_create_from_user_profile_languages()
        if _ocr_engine is None:
            raise RuntimeError("Windows OCR 언어팩 없음")

    buf = io.BytesIO()
    image.save(buf, format="PNG")

    async def run():
        stream = InMemoryRandomAccessStream()
        writer = DataWriter(stream)
        writer.write_bytes(buf.getvalue())
        await writer.store_async()
        await writer.flush_async()
        writer.detach_stream()
        stream.seek(0)
        decoder = await BitmapDecoder.create_async(stream)
        bitmap = await decoder.get_software_bitmap_async()
        return await _ocr_engine.recognize_async(bitmap)

    return asyncio.run(run())


def _ocr_recognize_text(image):
    """PIL 이미지를 Windows OCR로 읽어 공백 제거한 문자열을 반환한다."""
    return "".join(_ocr_recognize(image).text.split())


def detect_window_by_ocr(window):
    """창별 제목 영역을 읽는다. 단계 안내 문구는 영역에서 제외한다."""
    global _ocr_error_logged
    if not TIME_WINDOW_OCR_ENABLED:
        return False, ""
    expected, region = WINDOW_OCR_TITLES[window]
    _last_window_ocr_errors.pop(window, None)
    try:
        image = pyautogui.screenshot(region=region)
        _last_window_ocr_images[window] = image
        if TIME_WINDOW_OCR_SCALE != 1:
            image = image.resize(
                (image.width * TIME_WINDOW_OCR_SCALE, image.height * TIME_WINDOW_OCR_SCALE)
            )
        text = _ocr_recognize_text(image)
        return expected in text, text
    except Exception as exc:
        _last_window_ocr_errors[window] = repr(exc)
        if not _ocr_error_logged:
            _ocr_error_logged = True
            print(f"[OCR] window={window} OCR 사용 불가: {exc!r}")
        return False, ""


def detect_time_window_by_ocr():
    return detect_window_by_ocr("time")


def read_calendar_month_by_ocr():
    """Read the displayed calendar year and month from its heading region."""
    global _calendar_ocr_error_logged
    try:
        image = pyautogui.screenshot(region=CALENDAR_MONTH_OCR_REGION)
        _last_window_ocr_images["calendar_month"] = image
        if TIME_WINDOW_OCR_SCALE != 1:
            image = image.resize(
                (image.width * TIME_WINDOW_OCR_SCALE, image.height * TIME_WINDOW_OCR_SCALE)
            )
        text = _ocr_recognize_text(image)
    except Exception as exc:
        log_manual_diagnostic(f"calendar-ocr-error error={exc!r}")
        if not _calendar_ocr_error_logged:
            _calendar_ocr_error_logged = True
            print(f"[OCR] window=calendar_month OCR 사용 불가: {exc!r}")
        return None, ""

    match = re.search(r"(\d{4})년(\d{1,2})월", text)
    if match is None:
        return None, text
    return (int(match.group(1)), int(match.group(2))), text


verified_calendar_month = None


def wait_for_calendar_month(target_year, target_month):
    """Wait for the calendar heading to show the first reservation's year/month."""
    global verified_calendar_month
    verified_calendar_month = None
    start = time.monotonic()
    deadline = start + CALENDAR_MONTH_OCR_TIMEOUT_SEC
    detected_month = None
    text = ""
    check_count = 0
    while not emergency_stop:
        read_started = time.monotonic()
        detected_month, text = read_calendar_month_by_ocr()
        check_count += 1
        log_manual_diagnostic(
            f"calendar-ocr check={check_count} expected={target_year:04d}-{target_month:02d} "
            f"detected={detected_month!r} read={text!r} "
            f"matched={detected_month == (target_year, target_month)} "
            f"region={CALENDAR_MONTH_OCR_REGION} "
            f"read_sec={time.monotonic() - read_started:.3f} elapsed_sec={time.monotonic() - start:.3f}"
        )
        if detected_month == (target_year, target_month):
            verified_calendar_month = (target_year, target_month)
            elapsed = time.monotonic() - start
            print(
                f"[CALENDAR-MONTH] result=PASS "
                f"expected={target_year:04d}-{target_month:02d} "
                f"detected={detected_month[0]:04d}-{detected_month[1]:02d} "
                f"read={text!r} region={CALENDAR_MONTH_OCR_REGION} "
                f"elapsed={elapsed:.3f}s"
            )
            return True

        remaining = deadline - time.monotonic()
        if remaining <= 0:
            break
        if not safe_sleep(min(CALENDAR_MONTH_OCR_INTERVAL_SEC, remaining)):
            return False

    if emergency_stop:
        return False
    elapsed = time.monotonic() - start
    detected_text = (
        f"{detected_month[0]:04d}-{detected_month[1]:02d}"
        if detected_month is not None
        else "unreadable"
    )
    detail = (
        f"expected={target_year:04d}-{target_month:02d} "
        f"detected={detected_text} read={text!r} "
        f"region={CALENDAR_MONTH_OCR_REGION} elapsed={elapsed:.3f}s"
    )
    print(f"[CALENDAR-MONTH] result=FAIL {detail}")
    log_manual_diagnostic(f"calendar-result=FAIL checks={check_count} {detail}")
    save_window_detection_diagnostic("calendar_month", detail)
    return False


def check_window_open_with_ocr(window, marker_matched):
    """마커 실패 시에만 제목 OCR을 실행하고 판정 근거를 반환한다."""
    expected, region = WINDOW_OCR_TITLES[window]
    if marker_matched:
        return True, "source=marker (OCR 미실행)"
    if not TIME_WINDOW_OCR_ENABLED:
        return False, "source=none OCR=disabled"
    matched, text = detect_window_by_ocr(window)
    return matched, (
        f"source={'ocr' if matched else 'none'} expected={expected!r} "
        f"read={text!r} matched={matched} region={region}"
    )


def cleanup_window_diagnostic_screenshots():
    cutoff = time.time() - WINDOW_DIAGNOSTIC_RETENTION_SEC
    pattern = re.compile(
        r"\d{8}_\d{6}_\d{6}_(?:calendar_month|time|court|usage|people|payment)"
        r"_(?:last_ocr|after_timeout)\.png"
    )
    removed = 0
    try:
        with os.scandir(WINDOW_DIAGNOSTIC_DIR) as entries:
            for entry in entries:
                try:
                    if not pattern.fullmatch(entry.name) or not entry.is_file(follow_symlinks=False):
                        continue
                    if entry.stat(follow_symlinks=False).st_mtime < cutoff:
                        os.remove(entry.path)
                        removed += 1
                except FileNotFoundError:
                    continue
                except OSError as exc:
                    print(f"[WINDOW-DIAG-CLEANUP] path={entry.path!r} error={exc!r}")
    except FileNotFoundError:
        return
    except OSError as exc:
        print(f"[WINDOW-DIAG-CLEANUP] directory={WINDOW_DIAGNOSTIC_DIR!r} error={exc!r}")
    if removed:
        print(f"[WINDOW-DIAG-CLEANUP] removed={removed} retention_hours=3")


def window_diagnostic_cleanup_tick():
    try:
        cleanup_window_diagnostic_screenshots()
    finally:
        root.after(WINDOW_DIAGNOSTIC_CLEANUP_INTERVAL_MS, window_diagnostic_cleanup_tick)


def save_window_detection_diagnostic(window, detail):
    """마지막 OCR 입력과 시간 초과 직후 화면을 구분하여 저장한다."""
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    try:
        os.makedirs(WINDOW_DIAGNOSTIC_DIR, exist_ok=True)
        base = os.path.join(WINDOW_DIAGNOSTIC_DIR, f"{stamp}_{window}")
        image = _last_window_ocr_images.get(window)
        if image is not None:
            image.save(base + "_last_ocr.png")
        pyautogui.screenshot().save(base + "_after_timeout.png")
        print(f"[WINDOW-DIAG] window={window} path={base!r} {detail}")
    except (OSError, RuntimeError) as exc:
        print(f"[WINDOW-DIAG] window={window} save_failed={exc!r}")


def wait_for_window_open_detection(
    window,
    sample_markers,
    timeout,
    save_diagnostic=True,
    use_ocr=True,
):
    """Poll markers at a fixed interval, then use one OCR fallback.

    Only the time window is capped at WINDOW_OPEN_MARKER_MAX_WAIT_SEC (its late-open
    grace handles slow opens); other windows wait their full configured timeout.
    """
    start = time.monotonic()
    marker_wait = max(0.0, timeout)
    if window == "time":
        marker_wait = min(marker_wait, WINDOW_OPEN_MARKER_MAX_WAIT_SEC)
    marker_deadline = start + marker_wait
    next_marker_check = start
    samples = []
    ocr_detail = "not_run"
    ocr_count = 0
    marker_count = 0
    _last_window_ocr_images.pop(window, None)
    _last_window_ocr_errors.pop(window, None)

    def detail(source):
        return (
            f"source={source} elapsed={time.monotonic() - start:.3f}s "
            f"marker_checks={marker_count} ocr_checks={ocr_count} "
            f"ocr=[{ocr_detail}]"
        )

    while True:
        if emergency_stop:
            return False, samples, detail("interrupted")
        wait_for_check = next_marker_check - time.monotonic()
        if wait_for_check > 0 and not safe_sleep(wait_for_check):
            return False, samples, detail("interrupted")
        if emergency_stop:
            return False, samples, detail("interrupted")

        marker_matched, samples = sample_markers()
        marker_count += 1
        if marker_matched:
            return True, samples, detail("marker")
        if emergency_stop:
            return False, samples, detail("interrupted")

        checked_at = time.monotonic()
        if checked_at >= marker_deadline:
            break
        next_marker_check = min(
            max(
                next_marker_check + WINDOW_OPEN_RETRY_DELAY_SEC,
                checked_at + WINDOW_OPEN_RETRY_DELAY_SEC,
            ),
            marker_deadline,
        )

    if TIME_WINDOW_OCR_ENABLED and use_ocr and not emergency_stop:
        ocr_started = time.monotonic()
        ocr_matched, text = detect_window_by_ocr(window)
        ocr_count = 1
        ocr_detail = (
            f"purpose=fallback expected={WINDOW_OCR_TITLES[window][0]!r} "
            f"read={text!r} matched={ocr_matched} "
            f"error={_last_window_ocr_errors.get(window, '')!r} "
            f"started={ocr_started - start:.3f}s "
            f"duration={time.monotonic() - ocr_started:.3f}s "
            f"region={WINDOW_OCR_TITLES[window][1]}"
        )
        if emergency_stop:
            return False, samples, detail("interrupted")
        if ocr_matched:
            return True, samples, detail("ocr")

    result_detail = detail("none")
    if save_diagnostic:
        save_window_detection_diagnostic(window, result_detail)
    return False, samples, result_detail


def wait_for_window_late_open(window, detector, debug):
    """After a failed open check, poll markers briefly for a late-opening window.

    Returns True if the window opened, False if it stayed closed, None if interrupted.
    """
    start = time.monotonic()
    deadline = start + WINDOW_LATE_OPEN_GRACE_SEC
    checks = 0
    while True:
        if emergency_stop:
            return None
        checks += 1
        if detector():
            print(
                f"[WINDOW-LATE-OPEN] window={window} result=PASS "
                f"elapsed={time.monotonic() - start:.3f}s checks={checks} "
                f"markers=[{debug()}] → 단계 계속 진행"
            )
            return True
        if time.monotonic() >= deadline:
            break
        if not safe_sleep(WINDOW_OPEN_RETRY_DELAY_SEC):
            return None
    print(
        f"[WINDOW-LATE-OPEN] window={window} result=FAIL "
        f"grace={WINDOW_LATE_OPEN_GRACE_SEC:.2f}s checks={checks} "
        f"markers=[{debug()}]"
    )
    return False


def wait_for_named_window_open(window, detector, debug, timeout):
    matched, _, detail = wait_for_window_open_detection(
        window, lambda: (detector(), []), timeout, save_diagnostic=False
    )
    log_color_detection(
        f"{window}-window", matched, detail=f"{detail} markers=[{debug()}]"
    )
    if matched:
        return True
    if emergency_stop:
        return False
    late_open = wait_for_window_late_open(window, detector, debug)
    if late_open:
        return True
    if late_open is False and not emergency_stop:
        save_window_detection_diagnostic(window, detail)
    return False


def rgb_to_hsv_deg(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    return (h * 360.0, s, v)


def hsv_close(hsv, target_hsv, h_tol=16.0, s_tol=0.28, v_tol=0.28):
    h, s, v = hsv
    th, ts, tv = target_hsv
    dh = abs(h - th)
    hue_diff = min(dh, 360.0 - dh)
    return (hue_diff <= h_tol and abs(s - ts) <= s_tol and abs(v - tv) <= v_tol)


import pyperclip

def activate_kakao():
    hwnd = ctypes.windll.user32.FindWindowW(None, "카카오톡")
    if hwnd == 0:
        print("❌ 카카오톡 창을 찾을 수 없습니다.")
        return False

    ctypes.windll.user32.SetForegroundWindow(hwnd)
    time.sleep(0.3)
    return True

def send_kakao_message(text):
    if not kakao_notify_var.get():
        return

    if not activate_kakao():
        return

    # 채팅방 이미지 탐색
    target = pyautogui.locateOnScreen(
        r"C:\Users\Desktop\AUTO\kakao\minyonggi.png",
        confidence=0.8
    )

    if target is None:
        print("❌ 화면에서 '민용기' 채팅방을 찾지 못했습니다.")
        return

    center_pos = pyautogui.center(target)

    # 채팅방 열기
    logged_click(center_pos, double=True)
    time.sleep(0.4)

    # ★ 메시지 입력창 자동 포커스됨

    # ★★★ 줄바꿈은 Shift+Enter 로 처리 ★★★
    lines = text.split("\n")
    for line in lines:
        pyautogui.write(line, interval=0.01)
        pyautogui.hotkey("shift", "enter")  # ← 줄바꿈

    time.sleep(0.2)

    pyautogui.press("enter")  # 최종 전송
    time.sleep(0.2)


class POINT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

def instant_move(x, y):
    ctypes.windll.user32.SetCursorPos(x, y)

def get_hwnd_by_click(x, y):
    instant_move(x, y)
    logged_click()
    pt = POINT(x, y)
    hwnd = ctypes.windll.user32.WindowFromPoint(pt)
    ctypes.windll.user32.SetForegroundWindow(hwnd)
    return hwnd

def get_browser_hwnd_by_click():
    x, y = 807, 248   # 브라우저 탭/타이틀바 좌표
    instant_move(x, y)
    logged_click()
    pt = POINT(x, y)
    hwnd = ctypes.windll.user32.WindowFromPoint(pt)
    ctypes.windll.user32.SetForegroundWindow(hwnd)
    return hwnd

def get_browser_hwnd():
    return ctypes.windll.user32.FindWindowW(None, "광명도시공사")

def focus_reservation_window(allow_click_fallback=True):
    """Bring the reservation browser window to foreground before automation."""
    hwnd = get_browser_hwnd()
    if hwnd:
        ctypes.windll.user32.SetForegroundWindow(hwnd)
        time.sleep(0.05)
        return True

    if not allow_click_fallback:
        print("[FOCUS-FAIL] 예약 브라우저를 찾지 못했습니다 - 좌표 클릭 생략")
        return False

    # Fallback: use known browser title/tab coordinates to recover focus.
    try:
        get_browser_hwnd_by_click()
        time.sleep(0.05)
        return True
    except Exception:
        return False


def send_pageup_to_reservation_window(
    action,
    click_page=True,
    focus_click_position=(REFRESH_FOCUS_X, REFRESH_FOCUS_Y),
    focused_window_only=False,
    focus_wait_sec=0.05,
):
    log_manual_recovery_trace(
        f"pageup=begin action={action} click_page={click_page} "
        f"focus_click_position={focus_click_position}"
    )
    hwnd = (
        ctypes.windll.user32.GetForegroundWindow()
        if focused_window_only
        else get_browser_hwnd()
    )
    if not hwnd and click_page and not focused_window_only:
        try:
            hwnd = get_browser_hwnd_by_click()
        except Exception:
            hwnd = None
    log_manual_recovery_trace(f"pageup=target-resolved target_hwnd={hwnd}")
    if not hwnd:
        print(f"[PAGEUP-FAIL] action={action} reason=reservation-window-not-found")
        return False

    if click_page and not focus_reservation_window():
        log_manual_recovery_trace("pageup=focus-failed")
        print(f"[PAGEUP-FAIL] action={action} reason=focus-failed")
        return False

    if not focused_window_only:
        ctypes.windll.user32.SetForegroundWindow(hwnd)
    focus_wait_started = time.monotonic()
    if not safe_sleep(focus_wait_sec):
        log_manual_recovery_trace(
            f"pageup=cancelled-during-focus-wait elapsed_sec="
            f"{time.monotonic() - focus_wait_started:.3f}"
        )
        return False

    initial_foreground_hwnd = ctypes.windll.user32.GetForegroundWindow()
    log_manual_recovery_trace(
        f"pageup=foreground-checked target_hwnd={hwnd} "
        f"foreground_hwnd={initial_foreground_hwnd} "
        f"matches={initial_foreground_hwnd == hwnd}"
    )
    if initial_foreground_hwnd != hwnd:
        print(
            f"[PAGEUP-FAIL] action={action} reason=window-not-foreground "
            f"target_hwnd={hwnd} foreground_hwnd={initial_foreground_hwnd}"
        )
        return False

    if click_page:
        log_manual_recovery_trace(
            f"pageup=focus-click-begin coord={focus_click_position}"
        )
        logged_click(
            focus_click_position[0],
            focus_click_position[1],
            action="PageUp 웹페이지 포커스",
        )
        log_manual_recovery_trace(
            f"pageup=focus-click-complete coord={focus_click_position}"
        )
        pre_pageup_wait_started = time.monotonic()
        if not safe_sleep(REFRESH_PRE_F5_DELAY_SEC):
            log_manual_recovery_trace(
                f"pageup=cancelled-during-webpage-focus-wait "
                f"elapsed_sec={time.monotonic() - pre_pageup_wait_started:.3f}"
            )
            return False
        log_manual_recovery_trace(
            f"pageup=webpage-focused coord={focus_click_position} "
            f"wait_sec={REFRESH_PRE_F5_DELAY_SEC:.3f} "
            f"elapsed_sec={time.monotonic() - pre_pageup_wait_started:.3f}"
        )
    post_focus_hwnd = ctypes.windll.user32.GetForegroundWindow()
    log_manual_window_state(f"pageup-before-key action={action}", hwnd)
    if post_focus_hwnd != hwnd:
        log_manual_diagnostic(
            f"pageup-focus-mismatch action={action} target_hwnd={hwnd} "
            f"pre_key_foreground_hwnd={post_focus_hwnd} key_will_be_sent=True"
        )

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    try:
        pyautogui.press("pageup")
        log_manual_recovery_trace(
            f"pageup=key-sent timestamp={timestamp} method=pyautogui "
            f"target_hwnd={hwnd} initial_foreground_hwnd={initial_foreground_hwnd} "
            f"pre_key_foreground_hwnd={post_focus_hwnd}"
        )
        print(
            f"[KEY] {timestamp} key=pageup count=1/1 method=pyautogui "
            f"target_hwnd={hwnd} initial_foreground_hwnd={initial_foreground_hwnd} "
            f"post_focus_hwnd={post_focus_hwnd}"
        )
    except Exception:
        try:
            keyboard.send("page up")
            log_manual_recovery_trace(
                f"pageup=key-sent timestamp={timestamp} method=keyboard.send"
            )
            print(f"[KEY] {timestamp} key=pageup count=1/1 method=keyboard.send")
        except Exception:
            try:
                keyboard.press_and_release("page up")
                log_manual_recovery_trace(
                    f"pageup=key-sent timestamp={timestamp} "
                    "method=keyboard.press_and_release"
                )
                print(
                    f"[KEY] {timestamp} key=pageup count=1/1 "
                    "method=keyboard.press_and_release"
                )
            except Exception as exc:
                print(
                    f"[PAGEUP-FAIL] action={action} reason=key-send-error error={exc}"
                )
                return False

    post_key_foreground_hwnd = ctypes.windll.user32.GetForegroundWindow()
    log_manual_window_state(f"pageup-after-key action={action}", hwnd)
    log_manual_recovery_trace(
        f"pageup=complete target_hwnd={hwnd} "
        f"post_key_foreground_hwnd={post_key_foreground_hwnd}"
    )
    print(
        f"[PAGEUP] {datetime.datetime.now():%Y-%m-%d %H:%M:%S} "
        f"action={action} target_hwnd={hwnd} "
        f"initial_foreground_hwnd={initial_foreground_hwnd} "
        f"post_focus_hwnd={post_focus_hwnd}"
    )
    return True


def send_refresh_f5():
    """Use the proven refresh order: focus click -> short wait -> F5."""
    try:
        if not safe_sleep(0):
            return False
        logged_click(REFRESH_FOCUS_X, REFRESH_FOCUS_Y, action="새로고침")
        if not safe_sleep(REFRESH_PRE_F5_DELAY_SEC):
            return False
        pyautogui.press("f5")
        return True
    except Exception:
        pass

    try:
        keyboard.send("f5")
        return True
    except Exception:
        pass

    try:
        keyboard.press_and_release("f5")
        return True
    except Exception:
        return False


def enforce_browser_zoom_100():
    """Normalize browser zoom to 100% so fixed coordinates remain valid."""
    try:
        pyautogui.hotkey("ctrl", "0")
        return True
    except Exception:
        return False


def warmup_browser_interaction():
    """Stabilize first input frame before reservation steps."""
    try:
        logged_click(REFRESH_FOCUS_X, REFRESH_FOCUS_Y)
    except Exception:
        return False
    return safe_sleep(RECOVERY_WARMUP_DELAY_SEC)


def auto_recover_context(reason="unknown"):
    """Recover focus/zoom/input readiness with bounded retries."""
    if not AUTO_RECOVERY_ENABLED:
        return False

    for _ in range(RECOVERY_RETRY_LIMIT):
        focused = focus_reservation_window()
        if focused:
            enforce_browser_zoom_100()
            warmup_browser_interaction()
            # Re-check focus after warmup click.
            if focus_reservation_window():
                return True
        if not safe_sleep(0.03):
            return False

    print(f"[RECOVERY-FAIL] 환경 자동 보정 실패 reason={reason}")
    return False


def run_startup_strong_precheck(warmup_click=True):
    """One-time strong precheck before list execution starts."""
    if not STARTUP_STRONG_PRECHECK_ENABLED:
        return True

    if focus_reservation_window():
        enforce_browser_zoom_100()
        if warmup_click and not warmup_browser_interaction():
            return False
        return True

    return auto_recover_context(reason="startup_precheck")


def run_reservation_light_check():
    """Per-reservation lightweight environment check."""
    if not RESERVATION_LIGHT_CHECK_ENABLED:
        return True

    if focus_reservation_window(allow_click_fallback=False):
        return True

    return False


def sync_pc_time():
    """PC 시간 동기화"""
    try:
        result = subprocess.run(
            ["w32tm", "/resync", "/rediscover"],
            capture_output=True,
            text=True,
            encoding="cp949",
            timeout=15
        )

        output = (result.stdout + result.stderr).strip()

        if output:
            print(output)

        print(f"[DEBUG] w32tm return code = {result.returncode}")

        success_keywords = [
            "명령이 성공적으로 완료되었습니다.",
            "The command completed successfully."
        ]

        return (
            result.returncode == 0
            and any(keyword in output for keyword in success_keywords)
        )

    except subprocess.TimeoutExpired:
        print("[TIME-SYNC] timeout (15초 초과)")
        return False

    except Exception as e:
        print(f"[DEBUG] Exception = {e}")
        return False

# ============================
# F2 메시지 방식
# ============================
def press_f2(hwnd):
    WM_KEYDOWN = 0x0100
    WM_KEYUP = 0x0101
    VK_F2 = 0x71
    ctypes.windll.user32.PostMessageW(hwnd, WM_KEYDOWN, VK_F2, 0)
    time.sleep(0.05)
    ctypes.windll.user32.PostMessageW(hwnd, WM_KEYUP, VK_F2, 0)

def press_f2_scancode():
    KEYEVENTF_SCANCODE = 0x0008
    KEYEVENTF_KEYUP = 0x0002
    SCAN_F2 = 0x3C
    ctypes.windll.user32.keybd_event(0, SCAN_F2, KEYEVENTF_SCANCODE, 0)
    ctypes.windll.user32.keybd_event(0, SCAN_F2, KEYEVENTF_SCANCODE | KEYEVENTF_KEYUP, 0)

def send_f2():
    keyboard.send("f2")

# ============================
# 긴급정지 플래그
# ============================
emergency_stop = False
running = False
ignore_esc_until = 0.0
esc_pressed_at = None
esc_stop_triggered = False
ESC_HOLD_THRESHOLD_SEC = 0.5
pause_requested = False

# ============================
# 딜레이 변수 (UI에서 실제로 초기화)
# ============================
click_delay_var = None
press_delay_var = None
page_delay_var = None
pay_delay_var = None
calendar_delay_var = None
court_delay_var = None

# ============================
# 안전 래퍼 함수
# ============================
def check_esc_hold_runtime():
    """실행 중과 대기 중에 같은 ESC 짧게 정지/0.5초 취소 상태를 사용한다."""
    global esc_pressed_at, esc_stop_triggered

    if time.time() < ignore_esc_until:
        esc_pressed_at = None
        esc_stop_triggered = False
        return emergency_stop

    now = time.monotonic()
    pressed = keyboard.is_pressed("esc")
    if pressed and esc_pressed_at is None:
        esc_pressed_at = now
        esc_stop_triggered = False

    if esc_pressed_at is not None:
        held_sec = now - esc_pressed_at
        if not esc_stop_triggered and held_sec >= ESC_HOLD_THRESHOLD_SEC:
            esc_stop_triggered = True
            stop_all_automation("⛔ ESC 0.5초 이상 - 전체 자동 실행 취소")
        elif not pressed and not esc_stop_triggered:
            toggle_pause_resume()

    if not pressed:
        esc_pressed_at = None
        esc_stop_triggered = False
    return emergency_stop


def safe_sleep(sec):
    global emergency_stop, pause_requested
    end_time = time.monotonic() + sec
    while True:
        if check_esc_hold_runtime() or emergency_stop:
            return False

        if pause_requested:
            paused_at = time.monotonic()
            while pause_requested and not emergency_stop:
                if check_esc_hold_runtime():
                    return False
                root.update_idletasks()
                root.update()
                time.sleep(SAFE_SLEEP_TICK_SEC)
            end_time += time.monotonic() - paused_at

        if emergency_stop:
            return False

        root.update_idletasks()
        root.update()
        if pause_requested:
            continue
        if emergency_stop:
            return False
        remaining = end_time - time.monotonic()
        if remaining <= 0:
            return True
        time.sleep(min(SAFE_SLEEP_TICK_SEC, remaining))

def safe_click(x, y, before_click=None, after_click=None, action=None):
    if not safe_sleep(0):
        return False
    if before_click is not None and not before_click():
        print(f"[CLICK-SKIP] 클릭 직전 감지 실패 coord=({x},{y})")
        return False
    logged_click(x, y, action=action)
    if after_click is not None:
        after_click()
    return safe_sleep(click_delay_var.get())

def is_reservation_available(res):
    t = res["time"]
    candidates = [time_positions.get(t), summer_chuseok_backup_time_positions.get(t)]
    for pos in candidates:
        if not pos:
            continue
        tx, ty = pos
        r, g, b = fast_pixel_strong(tx, ty)
        if color_close(r, g, b, TARGET_COLOR, tol=15):
            return True
    return False

def safe_press(key):
    if not safe_sleep(0):
        return False
    pyautogui.press(key)
    return safe_sleep(press_delay_var.get())

def press_many(key, count):
    for _ in range(count):
        if emergency_stop:
            return False
        if not safe_press(key):
            return False
        if not safe_sleep(page_delay_var.get()):
            return False
    return True

def close_popup_with_esc(method="keyboard"):
    """Close popups using ESC without triggering the emergency monitor."""
    global ignore_esc_until
    if not safe_sleep(0):
        return False
    ignore_esc_until = time.time() + 0.8
    for count in range(1, 3):
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        print(f"[KEY] {timestamp} key=esc count={count}/2 method={method}")
        if method == "pyautogui":
            pyautogui.press("esc")
        else:
            keyboard.send("esc")
        time.sleep(POPUP_ESC_INTERVAL_SEC)
    return True

STAGE_WINDOW_CLOSE_BUTTONS = {
    "time": (682, 206),
    "court": (681, 162),
    "usage": (682, 193),
    "people": (681, 182),
    "payment": (683, 117),
}
STAGE_WINDOW_X_CLICK_MAX_ATTEMPTS = 2
STAGE_WINDOW_CLOSE_CHECK_ORDER = ("payment", "people", "usage", "court", "time")


def _stage_window_functions(stage):
    """Return (detect_open, wait_close) for a reservation stage window."""
    return {
        "time": (detect_time_window_open, wait_for_time_window_close),
        "court": (detect_court_window_open, wait_for_court_window_close),
        "usage": (detect_usage_window_open, wait_for_usage_window_close),
        "people": (detect_people_window_open, wait_for_people_window_close),
        "payment": (detect_payment_window_open, wait_for_payment_window_close),
    }[stage]


def _stage_windows_closed(stage):
    """Wait until both the given stage window and the time window are closed."""
    _, wait_stage_close = _stage_window_functions(stage)
    if stage != "time" and not wait_stage_close():
        return False
    return wait_for_time_window_close(timeout=TIME_WINDOW_CLOSE_TIMEOUT_SEC)


def close_stage_window_by_x(stage):
    """Click the stage window's X button and verify that window closed."""
    x, y = STAGE_WINDOW_CLOSE_BUTTONS[stage]
    detect_open, wait_close = _stage_window_functions(stage)
    for attempt in range(1, STAGE_WINDOW_X_CLICK_MAX_ATTEMPTS + 1):
        if emergency_stop:
            return False
        if not detect_open():
            return True
        print(f"[WINDOW-X] stage={stage} X 클릭 coord=({x},{y}) attempt={attempt}")
        if not safe_click(x, y):
            return False
        if wait_close():
            print(f"[WINDOW-X] stage={stage} 닫힘 확인 attempt={attempt}")
            return True
    print(f"[WINDOW-X] stage={stage} X 클릭 후에도 닫힘 미확인")
    return False


def close_stage_window_with_fallback(stage="time"):
    """Retry the full ESC/X cleanup sequence once when the first pass fails."""
    for cleanup_attempt in range(1, 3):
        if not close_popup_with_esc():
            return False
        if _stage_windows_closed(stage):
            print(
                f"[WINDOW-CLOSE] stage={stage} cleanup_attempt={cleanup_attempt} "
                "ESC로 닫힘 확인"
            )
            return True
        if emergency_stop:
            return False

        print(
            f"[WINDOW-CLOSE] stage={stage} cleanup_attempt={cleanup_attempt} "
            "ESC로 닫힘 미확인 → 단계별 X 버튼 클릭"
        )
        order = (stage,) + tuple(
            s for s in STAGE_WINDOW_CLOSE_CHECK_ORDER if s != stage
        )
        for open_stage in order:
            if emergency_stop:
                return False
            detect_open, _ = _stage_window_functions(open_stage)
            if detect_open():
                close_stage_window_by_x(open_stage)

        if _stage_windows_closed(stage):
            print(
                f"[WINDOW-CLOSE] stage={stage} cleanup_attempt={cleanup_attempt} "
                "X 버튼으로 닫힘 확인"
            )
            return True
        if emergency_stop:
            return False
        if cleanup_attempt < 2:
            print(
                f"[WINDOW-CLOSE-RETRY] stage={stage} "
                "ESC/X 정리 실패 → 정리 절차 전체 재시도"
            )

    print(
        f"[WINDOW-CLOSE-FAIL] stage={stage} ESC/X 정리 2회 모두 실패 "
        f"time_markers=[{get_time_marker_debug()}] - 다음 예약으로 진행"
    )
    return False


def cancel_time_selection_with_fallback(stage="time"):
    """Close the current reservation window (ESC, then X button) before continuing."""
    return close_stage_window_with_fallback(stage)

TIME_WINDOW_CLOSE_BUTTON_X, TIME_WINDOW_CLOSE_BUTTON_Y = STAGE_WINDOW_CLOSE_BUTTONS["time"]
TIME_WINDOW_CLOSE_CLICK_MAX_ATTEMPTS = 2
TIME_WINDOW_CANCEL_COORDINATES = ((410, 810), (410, 760))


def close_time_window_by_click_and_continue():
    """Click the time window close button, verify it closed, then allow the next reservation."""
    for attempt in range(1, TIME_WINDOW_CLOSE_CLICK_MAX_ATTEMPTS + 1):
        if not safe_click(TIME_WINDOW_CLOSE_BUTTON_X, TIME_WINDOW_CLOSE_BUTTON_Y):
            return False
        if wait_for_time_window_close(timeout=TIME_WINDOW_CLOSE_TIMEOUT_SEC):
            print(f"[TIME-CLOSE] 시간창 닫기 클릭 성공 attempt={attempt} → 다음 예약")
            return True
        print(
            f"[TIME-CLOSE] 시간창 닫힘 미확인 attempt={attempt} "
            f"markers=[{get_time_marker_debug()}] - 닫기 재클릭"
        )

    print("[TIME-CLOSE-FAIL] 시간창 닫힘 미확인 - 호출 흐름에 따라 다음 예약으로 진행합니다")
    return False


def cancel_time_window_by_coordinates_and_continue():
    """Try the primary and backup cancel coordinates, verifying the window closes."""
    for attempt, (x, y) in enumerate(TIME_WINDOW_CANCEL_COORDINATES, start=1):
        if not safe_click(x, y):
            return False
        if wait_for_time_window_close(timeout=TIME_WINDOW_CLOSE_TIMEOUT_SEC):
            print(
                f"[TIME-CANCEL-COORD] 취소 좌표 클릭 성공 attempt={attempt} "
                f"coord=({x},{y}) → 다음 예약"
            )
            return True
        print(
            f"[TIME-CANCEL-COORD] 시간창 닫힘 미확인 attempt={attempt} "
            f"coord=({x},{y}) markers=[{get_time_marker_debug()}]"
        )

    print("[TIME-CANCEL-COORD-FAIL] 취소 좌표 모두 실패 - 호출 흐름에 따라 다음 예약으로 진행합니다")
    return False


def cancel_time_window_at_coordinate_and_continue(x, y, label):
    """Use one flow-specific cancel coordinate, then verify or clean up the window."""
    if not safe_click(x, y, action=label):
        print(
            f"[TIME-CANCEL-COORD] {label} 클릭 실패 coord=({x},{y}) "
            "→ ESC/X 정리 시도"
        )
        return cancel_time_selection_with_fallback("time")
    if wait_for_time_window_close(timeout=TIME_WINDOW_CLOSE_TIMEOUT_SEC):
        print(f"[TIME-CANCEL-COORD] {label} 닫힘 확인 coord=({x},{y})")
        return True
    print(
        f"[TIME-CANCEL-COORD] {label} 닫힘 미확인 coord=({x},{y}) "
        "→ ESC/X 정리 시도"
    )
    return cancel_time_selection_with_fallback("time")


def cancel_time_window_and_continue():
    """Send ESC twice; if the time window stays open, click its X button."""
    return close_stage_window_with_fallback("time")

def reset_after_reservation():
    """결제 완료 후 다음 예약이 달력 화면에서 시작되도록 모달을 닫는다."""
    if emergency_stop:
        return False
    if not cancel_time_selection_with_fallback():
        return False
    return safe_sleep(NEXT_RESERVATION_TRANSITION_DELAY_SEC)


def wait_for_next_reservation_transition():
    """Allow the calendar to settle after a failed reservation closes its time window."""
    print(
        "[NEXT-RESERVATION] 시간창 닫힘 후 달력 전환 대기 "
        f"{NEXT_RESERVATION_TRANSITION_DELAY_SEC:.2f}초"
    )
    return safe_sleep(NEXT_RESERVATION_TRANSITION_DELAY_SEC)


# ============================
# 시간 / 코트 좌표
# ============================
time_positions = {
    "06:00": (317, 465),
    "08:00": (483, 466),
    "10:00": (651, 472),
    "12:00": (315, 566),
    "14:00": (483, 565),
    "16:00": (655, 568),
    "18:00": (313, 672),
    "20:00": (485, 668),
    "07:00": (317, 465),
    "09:00": (483, 466),
    "11:00": (651, 472),
    "13:00": (315, 566),
    "15:00": (483, 565),
    "17:00": (655, 568),
    "19:00": (313, 672),
}

# 하절기 추석 백업좌표 (기본 시간표 감지 실패 시 사용)
summer_chuseok_backup_time_positions = {
    "08:00": (270, 543),
    "10:00": (440, 543),
    "12:00": (604, 541),
    "14:00": (263, 642),
    "16:00": (436, 641),
}

court_positions = {
    1: (279, 514), 2: (384, 515), 3: (484, 517), 4: (587, 513), 5: (692, 515),
    6: (282, 613), 7: (383, 614), 8: (485, 616), 9: (589, 620), 10: (689, 620),
    11: (282, 713), 12: (380, 715), 13: (484, 714),
}

# 예약 가능 칸 기준색: 딥 블루 (#3E4A8C)
TARGET_COLOR = (62, 74, 140)
# 선택 완료 기준색: 진한 마젠타 (#CF0A67)
SELECTED_COLOR = (207, 10, 103)

# 화면 안티앨리어싱/렌더링 차이를 흡수하기 위한 보조 기준색
WINDOW_OPEN_COLOR = (56, 89, 153)
TIME_WINDOW_OPEN_COLOR = (56, 90, 155)
TIME_AVAILABLE_COLORS = [TARGET_COLOR, (56, 89, 153)]
TIME_AVAILABLE_HSV_COLORS = [rgb_to_hsv_deg(*c) for c in TIME_AVAILABLE_COLORS]
TIME_SLOT_GRAY_COLOR = (204, 204, 204)
WINDOW_OPEN_HSV = rgb_to_hsv_deg(*WINDOW_OPEN_COLOR)
TIME_WINDOW_OPEN_HSV = rgb_to_hsv_deg(*TIME_WINDOW_OPEN_COLOR)
SELECTED_HSV = rgb_to_hsv_deg(*SELECTED_COLOR)

# ============================
# 코트 감지 (속도+안정성 절충안: 중앙 1픽셀만 fast_pixel_strong)
# ============================
def color_match_area(
    x,
    y,
    targets,
    tol=12,
    radius=1,
    min_hits=3,
    use_strong=True,
    hsv_targets=None,
    h_tol=16.0,
    s_tol=0.28,
    v_tol=0.28,
):
    """(x,y) 주변 영역에서 목표색 다중 샘플 매칭."""
    if isinstance(targets, tuple):
        targets = [targets]

    if hsv_targets is None:
        hsv_targets = []
    elif isinstance(hsv_targets, tuple):
        hsv_targets = [hsv_targets]

    hits = 0
    total = 0
    reader = fast_pixel_strong if use_strong else fast_pixel

    for dx in range(-radius, radius + 1):
        for dy in range(-radius, radius + 1):
            total += 1
            r, g, b = reader(x + dx, y + dy)
            matched = False

            for target in targets:
                if color_close(r, g, b, target, tol=tol):
                    hits += 1
                    matched = True
                    break

            if (not matched) and hsv_targets:
                hsv = rgb_to_hsv_deg(r, g, b)
                for target_hsv in hsv_targets:
                    if hsv_close(hsv, target_hsv, h_tol=h_tol, s_tol=s_tol, v_tol=v_tol):
                        hits += 1
                        break

    return hits >= min_hits, hits, total


def temporal_color_confirm(sample_count=2, required=1, interval=0.0, **match_kwargs):
    """연속 프레임 중 required회 이상 매칭되면 성공."""
    matched, _, _, _ = temporal_color_confirm_details(
        sample_count=sample_count,
        required=required,
        interval=interval,
        **match_kwargs,
    )
    return matched


def temporal_color_confirm_details(sample_count=2, required=1, interval=0.0, **match_kwargs):
    """Return the match result and the sample that satisfied the color check."""
    success = 0
    last_hits = 0
    last_total = 0
    for sample in range(1, sample_count + 1):
        if emergency_stop:
            return False, last_hits, last_total, sample
        matched, hits, total = color_match_area(**match_kwargs)
        last_hits = hits
        last_total = total
        if matched:
            success += 1
            if success >= required:
                return True, hits, total, sample
        if interval > 0:
            if not safe_sleep(interval):
                return False, last_hits, last_total, sample
    return False, last_hits, last_total, sample_count


def detect_court_available(court_num):
    x, y = court_positions[court_num]
    matched, hits, total, sample = temporal_color_confirm_details(
        sample_count=2,
        required=1,
        interval=0.0,
        x=x,
        y=y,
        targets=TIME_AVAILABLE_COLORS,
        tol=16,
        radius=0,
        min_hits=1,
        use_strong=False,
        hsv_targets=TIME_AVAILABLE_HSV_COLORS,
        h_tol=20.0,
        s_tol=0.35,
        v_tol=0.35,
    )
    r, g, b = fast_pixel(x, y)
    log_color_detection(
        "court-available",
        matched,
        coords=(x, y),
        rgb=(r, g, b),
        target=TIME_AVAILABLE_COLORS,
        detail=f"court={court_num} hits={hits}/{total} sample={sample}/2",
    )
    return matched

def find_available_court(start_court):
    # 1) start_court 이후 먼저 검사
    for c in range(start_court, 14):
        if detect_court_available(c):
            return c

    # 2) 그 다음 1~start_court-1 검사
    for c in range(1, start_court):
        if detect_court_available(c):
            return c

    return None

# ============================
# 달력 좌표
# ============================
CALENDAR_COLUMN_X = (100, 232, 364, 496, 628, 760, 892)
CALENDAR_LAST_ROW_Y = 765
CALENDAR_ROW_STEP_Y = 120
MANUAL_DATE_HOVER_RESET_POSITION = (15, 1000)
MANUAL_DATE_HOVER_RESET_WAIT_SEC = 0.1

def get_date_position(year, month, day):
    date = datetime.date(year, month, day)
    first = date.replace(day=1)
    next_month = (first.replace(day=28) + datetime.timedelta(days=4)).replace(day=1)
    last_day = (next_month - datetime.timedelta(days=1)).day
    first_col = (first.weekday() + 1) % 7
    week_count = (first_col + last_day + 6) // 7
    row = (first_col + day - 1) // 7
    col = (date.weekday() + 1) % 7
    return (
        CALENDAR_COLUMN_X[col],
        CALENDAR_LAST_ROW_Y - (week_count - 1 - row) * CALENDAR_ROW_STEP_Y,
    )


def is_verified_calendar_month(date_text):
    date = datetime.date.fromisoformat(str(date_text))
    expected = (date.year, date.month)
    if verified_calendar_month != expected:
        message = (
            f"❌ 예약 달력 연·월 미확인 (목표 {date.year:04d}-{date.month:02d}) "
            "- 날짜 클릭 중단"
        )
        status.set(message)
        print(
            f"[CALENDAR-MONTH] result=FAIL expected={date:%Y-%m} "
            f"verified={verified_calendar_month} next=stop"
        )
        return False
    return True

# ============================
# F2 실행시간 관련
# ============================
TIME_FILE = settings_path("time_settings.txt")
UI_STATE_FILE = settings_path("ui_state_settings.json")
CALIBRATION_FILE = settings_path("calibration_settings.json")
DEFAULT_SYNC_OFFSET_MIN = -10
DEFAULT_REFRESH_STOP_OFFSET_MIN = -10


def _clamp(value, minimum, maximum):
    return max(minimum, min(maximum, value))


def _to_float(value, fallback):
    try:
        return float(value)
    except Exception:
        return float(fallback)


def _sanitize_timeout(value, baseline):
    return round(_clamp(_to_float(value, baseline), 0.50, 2.20), 2)


def _stage_baselines():
    return {
        "time": {
            "open_a": 0.50,
            "open_b": 0.50,
        },
        "court": {
            "open": 1.0,
            "close": 1.0,
        },
        "usage": {
            "open": 1.0,
            "close": 1.0,
        },
        "people": {
            "open": 1.0,
            "close": 1.0,
        },
        "payment": {
            "open": 1.0,
            "close": 1.0,
        },
    }


def default_calibration_state():
    base = _stage_baselines()
    return {
        "version": 1,
        "baseline": base,
        "adaptive": {
            "time": dict(base["time"]),
            "court": dict(base["court"]),
            "usage": dict(base["usage"]),
            "people": dict(base["people"]),
            "payment": dict(base["payment"]),
        },
        "history": {
            "time": [],
            "court": [],
            "usage": [],
            "people": [],
            "payment": [],
        },
        "fail_streak": {
            "time": 0,
            "court": 0,
            "usage": 0,
            "people": 0,
            "payment": 0,
        },
        "last_increase_prev": {},
    }


calibration_state = default_calibration_state()


def apply_calibration_runtime():
    global TIME_WINDOW_OPEN_TIMEOUT_STEPS_SEC
    global COURT_WINDOW_OPEN_TIMEOUT_SEC, COURT_WINDOW_CLOSE_TIMEOUT_SEC
    global USAGE_WINDOW_OPEN_TIMEOUT_SEC, USAGE_WINDOW_CLOSE_TIMEOUT_SEC
    global PEOPLE_WINDOW_OPEN_TIMEOUT_SEC, PEOPLE_NEXT_STEP_MARKER_TIMEOUT_SEC
    global PAYMENT_WINDOW_OPEN_TIMEOUT_SEC, PAYMENT_WINDOW_CLOSE_TIMEOUT_SEC

    adaptive = calibration_state.get("adaptive", {})
    baseline = calibration_state.get("baseline", _stage_baselines())

    t_base = baseline.get("time", {"open_a": 0.50, "open_b": 0.50})
    t_adapt = adaptive.get("time", dict(t_base))
    ta = _sanitize_timeout(t_adapt.get("open_a", t_base.get("open_a", 0.50)), t_base.get("open_a", 0.50))
    tb = _sanitize_timeout(t_adapt.get("open_b", t_base.get("open_b", 0.50)), t_base.get("open_b", 0.50))
    if tb < ta:
        tb = ta
    adaptive["time"] = {"open_a": ta, "open_b": tb}
    TIME_WINDOW_OPEN_TIMEOUT_STEPS_SEC = [ta, tb]

    for stage_name, open_global, close_global in (
        ("court", "COURT_WINDOW_OPEN_TIMEOUT_SEC", "COURT_WINDOW_CLOSE_TIMEOUT_SEC"),
        ("usage", "USAGE_WINDOW_OPEN_TIMEOUT_SEC", "USAGE_WINDOW_CLOSE_TIMEOUT_SEC"),
        ("people", "PEOPLE_WINDOW_OPEN_TIMEOUT_SEC", "PEOPLE_NEXT_STEP_MARKER_TIMEOUT_SEC"),
        ("payment", "PAYMENT_WINDOW_OPEN_TIMEOUT_SEC", "PAYMENT_WINDOW_CLOSE_TIMEOUT_SEC"),
    ):
        s_base = baseline.get(stage_name, {})
        s_adapt = adaptive.get(stage_name, dict(s_base))
        o = _sanitize_timeout(s_adapt.get("open", s_base.get("open", 1.0)), s_base.get("open", 1.0))
        c = _sanitize_timeout(s_adapt.get("close", s_base.get("close", 1.0)), s_base.get("close", 1.0))
        adaptive[stage_name] = {"open": o, "close": c}
        globals()[open_global] = o
        globals()[close_global] = c


def save_calibration_state():
    try:
        with open(CALIBRATION_FILE, "w", encoding="utf-8") as f:
            json.dump(calibration_state, f, ensure_ascii=False)
    except Exception:
        pass


def load_calibration_state():
    global calibration_state
    state = default_calibration_state()
    if os.path.exists(CALIBRATION_FILE):
        try:
            with open(CALIBRATION_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
            if isinstance(raw, dict):
                for key in ("baseline", "adaptive", "history", "fail_streak", "last_increase_prev"):
                    if isinstance(raw.get(key), dict):
                        state[key].update(raw[key])
        except Exception:
            state = default_calibration_state()

    # Saved baselines can be stale; always use the code-defined minimums.
    state["baseline"] = _stage_baselines()

    for stage in ("time", "court", "usage", "people", "payment"):
        hist = state.get("history", {}).get(stage, [])
        if not isinstance(hist, list):
            hist = []
        state["history"][stage] = [bool(x) for x in hist][-30:]
        try:
            state["fail_streak"][stage] = int(state["fail_streak"].get(stage, 0))
        except Exception:
            state["fail_streak"][stage] = 0

    calibration_state = state
    apply_calibration_runtime()


def _update_stage_adaptive(stage):
    history = calibration_state["history"].get(stage, [])
    if len(history) < 5:
        return

    recent = history[-10:]
    fail_count = sum(1 for ok in recent if not ok)
    fail_rate = fail_count / len(recent)
    adaptive = calibration_state["adaptive"]
    baseline = calibration_state["baseline"]
    prev_map = calibration_state["last_increase_prev"]

    if stage == "time":
        a = adaptive["time"]
        b = baseline["time"]
        if fail_rate >= 0.40:
            prev_map[stage] = dict(a)
            a["open_a"] = round(_clamp(a["open_a"] + 0.03, 0.20, 0.90), 2)
            a["open_b"] = round(_clamp(a["open_b"] + 0.05, 0.25, 1.00), 2)
        elif fail_rate <= 0.10 and len(recent) >= 8:
            a["open_a"] = round(max(b["open_a"], a["open_a"] - 0.01), 2)
            a["open_b"] = round(max(b["open_b"], a["open_b"] - 0.02), 2)

        if calibration_state["fail_streak"].get(stage, 0) >= 4 and isinstance(prev_map.get(stage), dict):
            a.update(prev_map[stage])
            prev_map.pop(stage, None)
    else:
        a = adaptive[stage]
        b = baseline[stage]
        if fail_rate >= 0.40:
            prev_map[stage] = dict(a)
            a["open"] = round(_clamp(a["open"] + 0.08, 0.35, 2.20), 2)
            a["close"] = round(_clamp(a["close"] + 0.08, 0.35, 2.20), 2)
        elif fail_rate <= 0.10 and len(recent) >= 8:
            a["open"] = round(max(b["open"], a["open"] - 0.03), 2)
            a["close"] = round(max(b["close"], a["close"] - 0.03), 2)

        if calibration_state["fail_streak"].get(stage, 0) >= 4 and isinstance(prev_map.get(stage), dict):
            a.update(prev_map[stage])
            prev_map.pop(stage, None)


def record_stage_outcome(stage, ok):
    if stage not in ("time", "court", "usage", "people", "payment"):
        return
    if not ok:
        record_run_stage_fail(stage)

    hist = calibration_state["history"][stage]
    hist.append(bool(ok))
    calibration_state["history"][stage] = hist[-30:]
    if ok:
        calibration_state["fail_streak"][stage] = 0
    else:
        calibration_state["fail_streak"][stage] = calibration_state["fail_streak"].get(stage, 0) + 1

    _update_stage_adaptive(stage)
    apply_calibration_runtime()
    save_calibration_state()


TARGET_TIME_ERROR = "목표시간 입력 오류 - 시 0~23, 분/초 0~59 확인"


def get_target_time():
    try:
        h = int(hour_var.get())
        m = int(min_var.get())
        s = int(sec_var.get())
    except (ValueError, tk.TclError):
        return None
    if not (0 <= h <= 23 and 0 <= m <= 59 and 0 <= s <= 59):
        return None
    return h, m, s


def get_next_target_datetime():
    target_time = get_target_time()
    if target_time is None:
        return None

    now = datetime.datetime.now()
    target_dt = now.replace(
        hour=target_time[0], minute=target_time[1], second=target_time[2],
        microsecond=0,
    )
    if target_dt <= now:
        target_dt += datetime.timedelta(days=1)
    return target_dt


def get_sync_datetime():
    target_dt = get_next_target_datetime()
    if target_dt is None:
        return None

    try:
        offset_min = int(sync_offset_var.get())
    except:
        offset_min = DEFAULT_SYNC_OFFSET_MIN

    return target_dt + datetime.timedelta(minutes=offset_min)


def get_refresh_stop_datetime():
    target_dt = get_next_target_datetime()
    if target_dt is None:
        return None

    # 목표시각 10분 전에 마지막 새로고침을 실행하고 반복을 종료한다.
    return target_dt + datetime.timedelta(minutes=DEFAULT_REFRESH_STOP_OFFSET_MIN)

def auto_calculate_times():
    sync_dt = get_sync_datetime()
    if sync_dt is None:
        status.set(TARGET_TIME_ERROR)
        return

    if status.get() == TARGET_TIME_ERROR:
        status.set("대기 중")
    sync_hour_var.set(f"{sync_dt.hour:02d}")
    sync_min_var.set(f"{sync_dt.minute:02d}")

def save_time_settings():
    with open(TIME_FILE, "w", encoding="utf-8") as f:
        f.write(f"{hour_var.get()},{min_var.get()},{sec_var.get()}")

def load_time_settings():
    if not os.path.exists(TIME_FILE):
        return
    with open(TIME_FILE, "r", encoding="utf-8") as f:
        raw = f.read().strip()
    if raw:
        h, m, s = raw.split(",")
        hour_var.set(h)
        min_var.set(m)
        sec_var.set(s)

# ============================
# 창 열림 감지 (공통 파란색, 초고속)
# ============================
def wait_for_window(x, y, timeout=TIME_WINDOW_OPEN_TIMEOUT_SEC):
    # 공통 창 열림 기준색: 중간 톤 네이비 블루 (#385999)
    start = time.time()
    stable_hits = 0
    while time.time() - start < timeout:
        if is_window_marker_open(x, y):
            stable_hits += 1
            if stable_hits >= WINDOW_OPEN_STABLE_HITS:
                return True
        else:
            stable_hits = 0
        if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
            return False
    return False


def wait_for_window_close(x, y, timeout=TIME_WINDOW_OPEN_TIMEOUT_SEC, stable_hits_required=WINDOW_CLOSE_STABLE_HITS):
    """지정 좌표의 창 열림 마커가 연속으로 사라질 때까지 대기한다."""
    start = time.time()
    stable_hits = 0
    while time.time() - start < timeout:
        if not is_window_marker_open(x, y):
            stable_hits += 1
            if stable_hits >= stable_hits_required:
                return True
        else:
            stable_hits = 0
        if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
            return False
    return False


def people_test_log(msg):
    if PEOPLE_STAGE_TEST_LOG_ENABLED:
        print(msg)


def _is_window_marker_open_from_rgb(rgb, target_color, target_hsv):
    r, g, b = rgb
    if color_close(r, g, b, target_color, tol=18):
        return True
    return hsv_close(
        rgb_to_hsv_deg(r, g, b),
        target_hsv,
        h_tol=20.0,
        s_tol=0.35,
        v_tol=0.35,
    )


def is_window_marker_open(x, y, target_color=WINDOW_OPEN_COLOR):
    target_hsv = WINDOW_OPEN_HSV if target_color == WINDOW_OPEN_COLOR else rgb_to_hsv_deg(*target_color)
    return _is_window_marker_open_from_rgb(fast_pixel(x, y), target_color, target_hsv)


def detect_payment_window_open(required_hits=PAYMENT_WINDOW_MARKER_REQUIRED_HITS):
    hits = 0
    for mx, my in PAYMENT_WINDOW_MARKERS:
        if is_window_marker_open(mx, my):
            hits += 1
            if hits >= required_hits:
                return True
    return False


def sample_time_window_markers(required_hits=TIME_WINDOW_MARKER_REQUIRED_HITS):
    """Return the open decision and the exact RGB samples used to make it."""
    hits = 0
    samples = []
    for mx, my in TIME_WINDOW_MARKERS:
        r, g, b = fast_pixel(mx, my)
        matched = _is_window_marker_open_from_rgb(
            (r, g, b),
            TIME_WINDOW_OPEN_COLOR,
            TIME_WINDOW_OPEN_HSV,
        )
        samples.append((mx, my, (r, g, b), matched))
        if matched:
            hits += 1
            if hits >= required_hits:
                break
    return hits >= required_hits, samples


def format_time_window_samples(samples):
    return " | ".join(
        f"({mx},{my}):RGB={rgb} matched={matched}"
        for mx, my, rgb, matched in samples
    )


def detect_time_window_open(required_hits=TIME_WINDOW_MARKER_REQUIRED_HITS):
    matched, _ = sample_time_window_markers(required_hits)
    return matched


def detect_court_window_open(required_hits=COURT_WINDOW_MARKER_REQUIRED_HITS):
    hits = 0
    for mx, my in COURT_WINDOW_MARKERS:
        if is_window_marker_open(mx, my):
            hits += 1
            if hits >= required_hits:
                return True
    return False


def detect_usage_window_open(required_hits=USAGE_WINDOW_MARKER_REQUIRED_HITS):
    hits = 0
    for mx, my in USAGE_WINDOW_MARKERS:
        if is_window_marker_open(mx, my):
            hits += 1
            if hits >= required_hits:
                return True
    return False


def detect_people_window_open(required_hits=PEOPLE_WINDOW_MARKER_REQUIRED_HITS):
    hits = 0
    for mx, my in PEOPLE_WINDOW_MARKERS:
        if is_window_marker_open(mx, my):
            hits += 1
            if hits >= required_hits:
                return True
    return False


def get_payment_marker_debug():
    """결제창 다점 마커의 좌표/RGB/판정 상태를 문자열로 반환한다."""
    parts = []
    for mx, my in PAYMENT_WINDOW_MARKERS:
        r, g, b = fast_pixel(mx, my)
        open_flag = _is_window_marker_open_from_rgb((r, g, b), WINDOW_OPEN_COLOR, WINDOW_OPEN_HSV)
        parts.append(f"({mx},{my}):RGB=({r},{g},{b}) open={open_flag}")
    return " | ".join(parts)


def get_time_marker_debug():
    """시간창 다점 마커의 좌표/RGB/판정 상태를 문자열로 반환한다."""
    parts = []
    for mx, my in TIME_WINDOW_MARKERS:
        r, g, b = fast_pixel(mx, my)
        open_flag = _is_window_marker_open_from_rgb((r, g, b), WINDOW_OPEN_COLOR, WINDOW_OPEN_HSV)
        parts.append(f"({mx},{my}):RGB=({r},{g},{b}) open={open_flag}")
    return " | ".join(parts)


def get_court_marker_debug():
    """코트창 다점 마커의 좌표/RGB/판정 상태를 문자열로 반환한다."""
    parts = []
    for mx, my in COURT_WINDOW_MARKERS:
        r, g, b = fast_pixel(mx, my)
        open_flag = _is_window_marker_open_from_rgb((r, g, b), WINDOW_OPEN_COLOR, WINDOW_OPEN_HSV)
        parts.append(f"({mx},{my}):RGB=({r},{g},{b}) open={open_flag}")
    return " | ".join(parts)


def get_usage_marker_debug():
    """이용유형창 다점 마커의 좌표/RGB/판정 상태를 문자열로 반환한다."""
    parts = []
    for mx, my in USAGE_WINDOW_MARKERS:
        r, g, b = fast_pixel(mx, my)
        open_flag = _is_window_marker_open_from_rgb((r, g, b), WINDOW_OPEN_COLOR, WINDOW_OPEN_HSV)
        parts.append(f"({mx},{my}):RGB=({r},{g},{b}) open={open_flag}")
    return " | ".join(parts)


def get_people_marker_debug():
    """인원창 다점 마커의 좌표/RGB/판정 상태를 문자열로 반환한다."""
    parts = []
    for mx, my in PEOPLE_WINDOW_MARKERS:
        r, g, b = fast_pixel(mx, my)
        open_flag = _is_window_marker_open_from_rgb((r, g, b), WINDOW_OPEN_COLOR, WINDOW_OPEN_HSV)
        parts.append(f"({mx},{my}):RGB=({r},{g},{b}) open={open_flag}")
    return " | ".join(parts)


def log_color_detection(stage, matched, coords=None, rgb=None, target=None, detail=""):
    """Print one concise color-detection result with its sampled values."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    coord_text = f"coord={coords}" if coords is not None else ""
    rgb_text = f"RGB={rgb}" if rgb is not None else ""
    target_text = f"target={target}" if target is not None else ""
    detail_text = f" {detail}" if detail else ""
    fields = " ".join(value for value in (coord_text, rgb_text, target_text) if value)
    print(
        f"[COLOR] {timestamp} stage={stage} result={'PASS' if matched else 'FAIL'} "
        f"{fields}{detail_text}"
    )


class WhiteTransitionLogger:
    def __init__(self, stage, markers):
        self.stage = stage
        self.markers = markers
        self.started_at = time.monotonic()
        self.detected = False
        self.last_samples = []

    def sample(self):
        if self.detected:
            return

        self.last_samples = []
        for x, y in self.markers:
            rgb = fast_pixel(x, y)
            self.last_samples.append(((x, y), rgb))
            if rgb == (255, 255, 255):
                elapsed = time.monotonic() - self.started_at
                timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
                print(
                    f"[TRANSITION-WHITE] {timestamp} stage={self.stage} "
                    f"result=DETECTED coord=({x},{y}) RGB={rgb} "
                    f"click_to_white={elapsed:.3f}s"
                )
                self.detected = True
                return

    def finish(self):
        if self.detected:
            return

        elapsed = time.monotonic() - self.started_at
        samples = " | ".join(
            f"({x},{y}):RGB={rgb}" for (x, y), rgb in self.last_samples
        )
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        print(
            f"[TRANSITION-WHITE] {timestamp} stage={self.stage} "
            f"result=NOT_DETECTED elapsed={elapsed:.3f}s last_samples=[{samples}]"
        )
        self.detected = True


def click_and_wait_for_window_transition(
    stage,
    close_stage,
    markers,
    old_window_open,
    next_window_open,
    click_action,
    close_debug,
    timeout,
):
    for attempt in range(WINDOW_TRANSITION_MAX_RECLICKS + 1):
        if attempt > 0:
            if next_window_open():
                log_color_detection(
                    close_stage, True,
                    detail=f"reason=next-window-open-before-reclick markers=[{close_debug()}]",
                )
                return True
            if not old_window_open():
                log_color_detection(
                    close_stage, True,
                    detail=f"reason=previous-window-closed-before-reclick markers=[{close_debug()}]",
                )
                return True

        transition_log = WhiteTransitionLogger(stage, markers)
        if not click_action(transition_log.sample):
            transition_log.finish()
            print(
                f"[TRANSITION-CLICK] stage={stage} result=CLICK_FAILED "
                f"attempt={attempt + 1}/{WINDOW_TRANSITION_MAX_RECLICKS + 1}"
            )
            return False
        if transition_log.detected:
            log_color_detection(
                close_stage, True,
                detail=f"reason=white-detected-on-click markers=[{close_debug()}]",
            )
            return True

        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            transition_log.sample()
            if transition_log.detected:
                log_color_detection(
                    close_stage, True,
                    detail=f"reason=white-detected markers=[{close_debug()}]",
                )
                return True
            if next_window_open():
                transition_log.finish()
                log_color_detection(
                    close_stage, True,
                    detail=f"reason=next-window-open markers=[{close_debug()}]",
                )
                return True
            if not old_window_open():
                transition_log.finish()
                log_color_detection(
                    close_stage, True,
                    detail=f"reason=previous-window-marker-cleared markers=[{close_debug()}]",
                )
                return True
            if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
                transition_log.finish()
                return False

        transition_log.finish()
        if attempt < WINDOW_TRANSITION_MAX_RECLICKS:
            print(
                f"[TRANSITION-RECLICK] stage={stage} "
                f"attempt={attempt + 1}/{WINDOW_TRANSITION_MAX_RECLICKS} "
                "previous_window_open=True next_window_open=False"
            )
            continue

    log_color_detection(
        close_stage, False,
        detail=f"reason=retries-exhausted max_reclicks={WINDOW_TRANSITION_MAX_RECLICKS} "
        f"markers=[{close_debug()}]",
    )
    return False


def wait_for_people_window_open(timeout=PEOPLE_WINDOW_OPEN_TIMEOUT_SEC):
    return wait_for_named_window_open(
        "people", detect_people_window_open, get_people_marker_debug,
        timeout,
    )


def wait_for_time_window_open(timeout=TIME_WINDOW_OPEN_TIMEOUT_SEC, use_ocr=True):
    global last_time_window_ocr
    matched, samples, last_time_window_ocr = wait_for_window_open_detection(
        "time",
        sample_time_window_markers,
        timeout,
        save_diagnostic=False,
        use_ocr=use_ocr,
    )
    return matched, samples


def wait_for_time_window_late_open(log_context=""):
    """After a failed open check, keep polling markers briefly for a late-opening window.

    Returns True if the window opened, False if it stayed closed, None if interrupted.
    """
    start = time.monotonic()
    deadline = start + TIME_WINDOW_LATE_OPEN_GRACE_SEC
    checks = 0
    context_text = f"context={log_context} " if log_context else ""
    while True:
        if emergency_stop:
            return None
        checks += 1
        if detect_time_window_open():
            print(
                f"[TIME-LATE-OPEN] {context_text}result=PASS "
                f"elapsed={time.monotonic() - start:.3f}s checks={checks} "
                f"markers=[{get_time_marker_debug()}] → 시간 선택 계속 진행"
            )
            return True
        if time.monotonic() >= deadline:
            break
        if not safe_sleep(WINDOW_OPEN_RETRY_DELAY_SEC):
            return None
    print(
        f"[TIME-LATE-OPEN] {context_text}result=FAIL "
        f"grace={TIME_WINDOW_LATE_OPEN_GRACE_SEC:.2f}s checks={checks} "
        f"markers=[{get_time_marker_debug()}]"
    )
    return False


def wait_for_time_window_ready(
    max_attempts=TIME_WINDOW_OPEN_MAX_RETRIES,
    log_context="",
    save_diagnostic_on_failure=True,
    use_ocr=True,
):
    """Run one marker-first time-window check with a single OCR fallback."""
    max_attempts = max(0, min(max_attempts, TIME_WINDOW_OPEN_MAX_RETRIES))
    for attempt in range(max_attempts):
        if emergency_stop:
            return False
        if attempt < len(TIME_WINDOW_OPEN_TIMEOUT_STEPS_SEC):
            attempt_timeout = TIME_WINDOW_OPEN_TIMEOUT_STEPS_SEC[attempt]
        else:
            attempt_timeout = TIME_WINDOW_OPEN_TIMEOUT_SEC

        attempt_started = time.monotonic()
        marker_open, decision_samples = wait_for_time_window_open(
            timeout=attempt_timeout,
            use_ocr=use_ocr,
        )
        if emergency_stop:
            return False
        bright_open = is_time_window_open() if TIME_WINDOW_USE_BRIGHTNESS_FALLBACK else False
        elapsed = time.monotonic() - attempt_started
        post_check_markers = get_time_marker_debug()
        context_text = f"context={log_context} " if log_context else ""
        log_color_detection(
            "time-window",
            marker_open or bright_open,
            target=TIME_WINDOW_OPEN_COLOR,
            detail=(
                f"{context_text}attempt={attempt + 1}/{max_attempts} "
                f"elapsed={elapsed:.3f}s "
                f"window_open={marker_open} brightness_open={bright_open} "
                f"ocr=[{last_time_window_ocr}] "
                f"decision_markers=[{format_time_window_samples(decision_samples)}] "
                f"post_check_markers=[{post_check_markers}]"
            ),
        )
        if marker_open or bright_open:
            record_time_window_open_result(True)
            return True
        if not safe_sleep(TIME_WINDOW_OPEN_RETRY_GAP_SEC):
            return False
    if max_attempts > 0 and not emergency_stop:
        late_open = wait_for_time_window_late_open(log_context)
        if late_open is None:
            return False
        if late_open:
            record_time_window_open_result(True)
            return True
    record_time_window_open_result(False)
    if save_diagnostic_on_failure and not emergency_stop:
        save_window_detection_diagnostic(
            "time",
            f"reason=all-attempts-failed attempts={max_attempts} "
            f"last_ocr=[{last_time_window_ocr}] "
            f"markers=[{get_time_marker_debug()}]",
        )
    return False


def wait_for_court_window_open(timeout=COURT_WINDOW_OPEN_TIMEOUT_SEC):
    return wait_for_named_window_open(
        "court", detect_court_window_open, get_court_marker_debug,
        timeout,
    )


def wait_for_usage_window_open(timeout=USAGE_WINDOW_OPEN_TIMEOUT_SEC):
    return wait_for_named_window_open(
        "usage", detect_usage_window_open, get_usage_marker_debug,
        timeout,
    )


def wait_for_time_window_close(
    timeout=TIME_WINDOW_CLOSE_TIMEOUT_SEC, transition_log=None
):
    start = time.time()
    stable_hits = 0
    while time.time() - start < timeout:
        if transition_log is not None:
            transition_log.sample()
        if not detect_time_window_open():
            stable_hits += 1
            if stable_hits >= WINDOW_CLOSE_STABLE_HITS:
                log_color_detection(
                    "time-window-close", True, detail=f"markers=[{get_time_marker_debug()}]"
                )
                if transition_log is not None:
                    transition_log.finish()
                return True
        else:
            stable_hits = 0

        if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
            if transition_log is not None:
                transition_log.finish()
            return False
    if transition_log is not None:
        transition_log.finish()
    log_color_detection(
        "time-window-close", False, detail=f"markers=[{get_time_marker_debug()}]"
    )
    return False


def wait_for_court_window_close(
    timeout=COURT_WINDOW_CLOSE_TIMEOUT_SEC, transition_log=None
):
    start = time.time()
    stable_hits = 0
    while time.time() - start < timeout:
        if transition_log is not None:
            transition_log.sample()
        if not detect_court_window_open():
            stable_hits += 1
            if stable_hits >= WINDOW_CLOSE_STABLE_HITS:
                log_color_detection(
                    "court-window-close", True, detail=f"markers=[{get_court_marker_debug()}]"
                )
                if transition_log is not None:
                    transition_log.finish()
                return True
        else:
            stable_hits = 0

        if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
            if transition_log is not None:
                transition_log.finish()
            return False
    if transition_log is not None:
        transition_log.finish()
    log_color_detection(
        "court-window-close", False, detail=f"markers=[{get_court_marker_debug()}]"
    )
    return False


def wait_for_usage_window_close(
    timeout=USAGE_WINDOW_CLOSE_TIMEOUT_SEC, transition_log=None
):
    start = time.time()
    stable_hits = 0
    while time.time() - start < timeout:
        if transition_log is not None:
            transition_log.sample()
        if not detect_usage_window_open():
            stable_hits += 1
            if stable_hits >= WINDOW_CLOSE_STABLE_HITS:
                log_color_detection(
                    "usage-window-close", True, detail=f"markers=[{get_usage_marker_debug()}]"
                )
                if transition_log is not None:
                    transition_log.finish()
                return True
        else:
            stable_hits = 0

        if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
            if transition_log is not None:
                transition_log.finish()
            return False
    if transition_log is not None:
        transition_log.finish()
    log_color_detection(
        "usage-window-close", False, detail=f"markers=[{get_usage_marker_debug()}]"
    )
    return False


def wait_for_people_window_close(
    timeout=PEOPLE_NEXT_STEP_MARKER_TIMEOUT_SEC, transition_log=None
):
    start = time.time()
    stable_hits = 0
    while time.time() - start < timeout:
        if transition_log is not None:
            transition_log.sample()
        if not detect_people_window_open():
            stable_hits += 1
            if stable_hits >= WINDOW_CLOSE_STABLE_HITS:
                log_color_detection(
                    "people-window-close", True, detail=f"markers=[{get_people_marker_debug()}]"
                )
                if transition_log is not None:
                    transition_log.finish()
                return True
        else:
            stable_hits = 0

        if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
            if transition_log is not None:
                transition_log.finish()
            return False
    if transition_log is not None:
        transition_log.finish()
    log_color_detection(
        "people-window-close", False, detail=f"markers=[{get_people_marker_debug()}]"
    )
    return False


def wait_for_payment_window(timeout=PAYMENT_WINDOW_OPEN_TIMEOUT_SEC):
    """결제창 전용 판정: 결제창 마커는 열리고, 인원창 마커는 닫혀야 한다."""
    def sample():
        payment_open = detect_payment_window_open()
        people_open = detect_people_window_open()
        return payment_open and not people_open, []

    matched, _, detail = wait_for_window_open_detection(
        "payment", sample, timeout, save_diagnostic=False
    )
    log_color_detection(
        "payment-window",
        matched,
        detail=(
            f"{detail} "
            f"payment_markers=[{get_payment_marker_debug()}] "
            f"people_markers=[{get_people_marker_debug()}]"
        ),
    )
    if matched:
        return True
    if emergency_stop:
        return False
    late_open = wait_for_window_late_open(
        "payment",
        lambda: sample()[0],
        lambda: (
            f"payment=[{get_payment_marker_debug()}] "
            f"people=[{get_people_marker_debug()}]"
        ),
    )
    if late_open:
        return True
    if late_open is False and not emergency_stop:
        save_window_detection_diagnostic("payment", detail)
    return False


def wait_for_payment_window_close(
    timeout=PAYMENT_WINDOW_CLOSE_TIMEOUT_SEC, transition_log=None
):
    start = time.monotonic()
    stable_hits = 0
    while time.monotonic() - start < timeout:
        if transition_log is not None:
            transition_log.sample()
        payment_open = detect_payment_window_open()
        if not payment_open:
            stable_hits += 1
            if stable_hits >= WINDOW_CLOSE_STABLE_HITS:
                log_color_detection(
                    "payment-window-close", True,
                    detail=f"markers=[{get_payment_marker_debug()}]",
                )
                if transition_log is not None:
                    transition_log.finish()
                return True
        else:
            stable_hits = 0

        if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
            log_color_detection(
                "payment-window-close", False,
                detail=(
                    f"reason=interrupted elapsed={time.monotonic() - start:.3f}s "
                    f"markers=[{get_payment_marker_debug()}]"
                ),
            )
            if transition_log is not None:
                transition_log.finish()
            return False

    if transition_log is not None:
        transition_log.finish()
    log_color_detection(
        "payment-window-close",
        False,
        detail=(
            f"reason=timeout elapsed={time.monotonic() - start:.3f}s "
            f"markers=[{get_payment_marker_debug()}]"
        ),
    )
    return False


def get_window_open_flags():
    """현재 인원창/결제창 열림 상태를 함께 반환한다."""
    payment_open = detect_payment_window_open()
    people_open = detect_people_window_open()
    return payment_open, people_open

def is_time_window_open():
    # 색상 고정값 비교가 아니라, 좌표 (610, 262)의 밝기만으로 창 가시성을 판단한다.
    r, g, b = fast_pixel_strong(610, 262)
    return (r > 150 and g > 150 and b > 150)


def wait_for_usage_type_window(timeout=USAGE_WINDOW_OPEN_TIMEOUT_SEC):
    return wait_for_usage_window_open(timeout)


def detect_usage_type_selected():
    # 이용유형 선택 완료 색: 빨강 (#FF0000)
    for mx, my in USAGE_TYPE_SELECTED_MARKERS:
        if temporal_color_confirm(
            sample_count=2,
            required=1,
            interval=0.0,
            x=mx,
            y=my,
            targets=(255, 0, 0),
            tol=18,
            radius=0,
            min_hits=1,
            use_strong=False,
            hsv_targets=[rgb_to_hsv_deg(255, 0, 0)],
            h_tol=22.0,
            s_tol=0.40,
            v_tol=0.40,
        ):
            return True
    return False


def wait_for_usage_type_selected(timeout=1.2):
    start = time.time()
    while time.time() - start < timeout:
        if detect_usage_type_selected():
            markers = " | ".join(
                f"({mx},{my}):RGB={fast_pixel(mx, my)}"
                for mx, my in USAGE_TYPE_SELECTED_MARKERS
            )
            log_color_detection(
                "usage-type-selected", True, target=(255, 0, 0),
                detail=f"markers=[{markers}]",
            )
            return True
        if emergency_stop:
            return False
        if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
            return False
    markers = " | ".join(
        f"({mx},{my}):RGB={fast_pixel(mx, my)}"
        for mx, my in USAGE_TYPE_SELECTED_MARKERS
    )
    log_color_detection(
        "usage-type-selected", False, target=(255, 0, 0), detail=f"markers=[{markers}]"
    )
    return False


def detect_people_input_completed():
    # 인원 입력 완료 색: 어두운 회색 (#555555)
    r, g, b = fast_pixel_strong(495, 775)
    return (
        abs(r - 85) < 6 and
        abs(g - 85) < 6 and
        abs(b - 85) < 6
    )


def wait_for_people_input_completed(timeout=0.5):
    start = time.time()
    while time.time() - start < timeout:
        if detect_people_input_completed():
            return True
        if emergency_stop:
            return False
        if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
            return False
    return False


def page_down_and_fix(date_str, reservation_id=None, check_white=True):
    if not is_verified_calendar_month(date_str):
        return None
    if not safe_sleep(DATE_CLICK_PREP_DELAY_SEC):
        return

    # 회색 감지(#5F5F5F) → 날짜 클릭 진행
    r, g, b = fast_pixel_strong(91, 894)
    if abs(r-95) < 5 and abs(g-95) < 5 and abs(b-95) < 5:
        pass

    y, m, d = map(int, date_str.split("-"))
    dx, dy = get_date_position(y, m, d)

    if check_white:
        pyautogui.moveTo(*MANUAL_DATE_HOVER_RESET_POSITION)
        if not safe_sleep(MANUAL_DATE_HOVER_RESET_WAIT_SEC):
            return
        rgb = fast_pixel(dx, dy)
        matched = rgb == (255, 255, 255)
        log_popup_event(
            f"[AUTO-LIST-DATE-COLOR] reservation={reservation_id} date={date_str} "
            f"coord=({dx},{dy}) pointer={MANUAL_DATE_HOVER_RESET_POSITION} "
            f"detection=pixel-only rgb={rgb} target=(255,255,255) matched={matched} "
            f"next={'click-date' if matched else 'next-reservation'}"
        )
        if not matched:
            status.set(f"{reservation_id}번 날짜 흰색 미감지 RGB={rgb} → 다음 예약")
            return False

    if not safe_sleep(DATE_CLICK_BEFORE_CLICK_DELAY_SEC):
        return

    logged_date_click(date_str, dx, dy, reservation_id)

    if not safe_sleep(calendar_delay_var.get()):
        return
    return True

# ============================
# 색상 비교 헬퍼 (안정화 버전)
# ============================
def color_close(r, g, b, target, tol=8):
    return (
        abs(r - target[0]) <= tol and
        abs(g - target[1]) <= tol and
        abs(b - target[2]) <= tol
    )


def log_time_detection_debug(target_time):
    """시간칸 감지 실패 원인 분석용 상세 로그."""
    default_pos = time_positions.get(target_time)
    backup_pos = summer_chuseok_backup_time_positions.get(target_time)

    if default_pos:
        dx, dy = default_pos
        dr, dg, db = fast_pixel_strong(dx, dy)
        default_match, default_hits, default_total = color_match_area(
            dx,
            dy,
            TIME_AVAILABLE_COLORS,
            tol=18,
            radius=1,
            min_hits=2,
            use_strong=True,
            hsv_targets=TIME_AVAILABLE_HSV_COLORS,
            h_tol=20.0,
            s_tol=0.35,
            v_tol=0.35,
        )
        print(
            f"[TIME-DEBUG] 기본표 {target_time} ({dx},{dy}) "
            f"RGB=({dr},{dg},{db}) TARGETS={TIME_AVAILABLE_COLORS} "
            f"tol=18 area={default_hits}/{default_total} match={default_match}"
        )
    else:
        print(f"[TIME-DEBUG] 기본표 {target_time} 좌표 없음")

    if backup_pos:
        bx, by = backup_pos
        br, bg, bb = fast_pixel(bx, by)
        backup_match, backup_hits, backup_total = color_match_area(
            bx,
            by,
            TIME_AVAILABLE_COLORS,
            tol=20,
            radius=1,
            min_hits=2,
            use_strong=False,
            hsv_targets=TIME_AVAILABLE_HSV_COLORS,
            h_tol=22.0,
            s_tol=0.40,
            v_tol=0.40,
        )
        print(
            f"[TIME-DEBUG] 하절기 추석 백업표 {target_time} ({bx},{by}) "
            f"RGB=({br},{bg},{bb}) TARGETS={TIME_AVAILABLE_COLORS} "
            f"tol=20 area={backup_hits}/{backup_total} match={backup_match}"
        )
    else:
        print(f"[TIME-DEBUG] 하절기 추석 백업표 {target_time} 좌표 없음")

def click_and_confirm_selection(x, y, timeout=0.5, selected_color=SELECTED_COLOR,
                                skip_if_selected=False, before_click=None, label="selection",
                                click_action=None):
    selected_hsv = rgb_to_hsv_deg(*selected_color)
    for attempt in range(1, 4):
        if emergency_stop:
            return False
        if skip_if_selected:
            selected, hits, total, sample = temporal_color_confirm_details(
                sample_count=2,
                required=1,
                interval=0.0,
                x=x,
                y=y,
                targets=selected_color,
                tol=14,
                radius=0,
                min_hits=1,
                use_strong=False,
                hsv_targets=[selected_hsv],
                h_tol=18.0,
                s_tol=0.30,
                v_tol=0.30,
            )
            if selected:
                r, g, b = fast_pixel(x, y)
                log_color_detection(
                    label, True, coords=(x, y), rgb=(r, g, b), target=selected_color,
                    detail=f"already_selected=True hits={hits}/{total} sample={sample}/2",
                )
                return True
        if not safe_click(x, y, before_click=before_click, action=click_action):
            return False
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if emergency_stop:
                return False
            selected, hits, total, sample = temporal_color_confirm_details(
                sample_count=2,
                required=1,
                interval=0.0,
                x=x,
                y=y,
                targets=selected_color,
                tol=14,
                radius=0,
                min_hits=1,
                use_strong=False,
                hsv_targets=[selected_hsv],
                h_tol=18.0,
                s_tol=0.30,
                v_tol=0.30,
            )
            if selected:
                r, g, b = fast_pixel(x, y)
                log_color_detection(
                    label, True, coords=(x, y), rgb=(r, g, b), target=selected_color,
                    detail=f"attempt={attempt} hits={hits}/{total} sample={sample}/2",
                )
                return True
            if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
                return False
    r, g, b = fast_pixel(x, y)
    log_color_detection(
        label, False, coords=(x, y), rgb=(r, g, b), target=selected_color,
        detail=f"attempts=3 hits={hits}/{total} sample={sample}/2",
    )
    return False

def select_payment_options():
    for label, x, y in (("약관 동의", 263, 567), ("신용카드", 311, 745)):
        # 결제 옵션 선택 확인색: 파란색 (#005CC8)
        if not click_and_confirm_selection(x, y, selected_color=(0, 92, 200),
                                           skip_if_selected=True, label=f"payment-{label}"):
            if not emergency_stop:
                print(f"[FAIL] {label} 색상 2회 클릭 후 미감지 - 다음 예약")
            return False
    return True

# ============================
# 준비 색상 감지 함수
# ============================
def check_ready_color():
    x, y = 427, 739
    r, g, b = pyautogui.pixel(x, y)
    # 준비 기준색: 진한 마젠타 (#CF0A67)
    return color_close(r, g, b, (207, 10, 103), tol=8)

# ============================
# 상태 머신 정의
# ============================
STATE_CALENDAR = 0
STATE_TIME = 1
STATE_COURT = 2
STATE_TYPE = 3
STATE_PEOPLE = 4
STATE_PAYMENT = 5
STATE_DONE = 6

def detect_already_reserved_strong():
    return detect_already_reserved()

def detect_already_reserved():
    x, y = ALREADY_RESERVED_POPUP_POSITION
    r, g, b = fast_pixel_strong(x, y)
    return (r, g, b) == ALREADY_RESERVED_POPUP_COLOR

def detect_full_agree_popup():
    # 전체동의 팝업 기준색: 주황색 (#F85E13)
    x, y = 305, 819
    r, g, b = fast_pixel_strong(x, y)
    return abs(r-248) < 12 and abs(g-94) < 12 and abs(b-19) < 12

def wait_payment_result(timeout=2.0, transition_log=None):
    start = time.time()
    while time.time() - start < timeout:
        if transition_log is not None:
            transition_log.sample()
        if emergency_stop:
            return "STOP"
        if detect_already_reserved():
            return "ALREADY_RESERVED"
        if detect_full_agree_popup():
            return "FULL_AGREE"
        if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
            return "STOP"
    return "UNKNOWN"


def detect_time_slot_color_state(target_time, position, source):
    """Classify a time coordinate as available, gray, or neither."""
    if position is None:
        log_color_detection(
            f"time-slot-{source}", False, target=TIME_AVAILABLE_COLORS,
            detail=f"time={target_time} coord=missing state=unavailable",
        )
        return "unavailable"

    x, y = position
    is_backup = source == "backup"
    matched, hits, total, sample = temporal_color_confirm_details(
        sample_count=2,
        required=1,
        interval=0.0,
        x=x,
        y=y,
        targets=TIME_AVAILABLE_COLORS,
        tol=20 if is_backup else 18,
        radius=1,
        min_hits=2,
        use_strong=not is_backup,
        hsv_targets=TIME_AVAILABLE_HSV_COLORS,
        h_tol=22.0 if is_backup else 20.0,
        s_tol=0.40 if is_backup else 0.35,
        v_tol=0.40 if is_backup else 0.35,
    )
    rgb = fast_pixel(x, y) if is_backup else fast_pixel_strong(x, y)
    state = "available" if matched else "unavailable"
    if matched:
        label = "time-slot-backup" if is_backup else "time-slot-default"
        log_color_detection(
            label, True, coords=position, rgb=rgb,
            target=TIME_AVAILABLE_COLORS,
            detail=f"time={target_time} hits={hits}/{total} sample={sample}/2 state={state}",
        )
        return state

    gray, gray_hits, gray_total, gray_sample = temporal_color_confirm_details(
        sample_count=2,
        required=1,
        interval=0.0,
        x=x,
        y=y,
        targets=TIME_SLOT_GRAY_COLOR,
        tol=0,
        radius=0,
        min_hits=1,
        use_strong=False,
    )
    gray_rgb = fast_pixel(x, y)
    if gray:
        state = "gray"
    label = "time-slot-backup" if is_backup else "time-slot-default"
    log_color_detection(
        label, gray, coords=position, rgb=gray_rgb,
        target=TIME_SLOT_GRAY_COLOR,
        detail=(
            f"time={target_time} blue_hits={hits}/{total} "
            f"gray_hits={gray_hits}/{gray_total} sample={gray_sample}/2 state={state}"
        ),
    )
    return state


def time_ocr_colon_is_visible(image, box):
    """Verify a two-dot colon when OCR reads it as the digit 1."""
    left, top, right, bottom = box
    width, height = right - left, bottom - top
    if width < 10 or height < 9:
        return False
    for x in range(left + width * 2 // 5, left + width * 3 // 5):
        bands = []
        for start, end in ((0, height // 3), (height // 3, 2 * height // 3),
                           (2 * height // 3, height)):
            bands.append(any(
                min(image.getpixel((x, top + y))[:3]) >= 235
                for y in range(start, end)
            ))
        if bands == [True, False, True]:
            return True
    return False


def time_ocr_word_matches(text, target_time, image, box):
    text = "".join(text.split())
    if text == target_time:
        return True
    hour, separator, minute = target_time.partition(":")
    return (
        separator == ":"
        and text == f"{hour}1{minute}"
        and time_ocr_colon_is_visible(image, box)
    )


def find_time_slot_in_ocr_image(image, result, target_time, scale):
    """Find one unambiguous time word and a solid button-background pixel."""
    boxes = []
    for line in result.lines:
        for word in line.words:
            rect = word.bounding_rect
            left = int(rect.x / scale)
            top = int(rect.y / scale)
            right = math.ceil((rect.x + rect.width) / scale)
            bottom = math.ceil((rect.y + rect.height) / scale)
            if not (0 < left < right < image.width and 0 < top < bottom < image.height):
                continue
            box = (left, top, right, bottom)
            if time_ocr_word_matches(word.text, target_time, image, box):
                boxes.append(box)
    if len(boxes) > 1:
        print(f"[TIME-OCR] time={target_time} 일치 개수={len(boxes)} - 클릭하지 않음")
        return None, "ambiguous"
    if not boxes:
        print(f"[TIME-OCR] time={target_time} 일치하는 시간 없음")
        return None, "unavailable"

    left, top, right, bottom = boxes[0]
    y = (top + bottom) // 2
    for offset in (12, 16, 20, 8, 24):
        x = left - offset
        if x < 1 or y < 1 or x + 1 >= image.width or y + 1 >= image.height:
            continue
        pixels = [
            image.getpixel((x + dx, y + dy))[:3]
            for dx in (-1, 0, 1) for dy in (-1, 0, 1)
        ]
        if all(any(color_close(*pixel, target, tol=18)
                   for target in TIME_AVAILABLE_COLORS) for pixel in pixels):
            return (x, y), "available"
        if all(pixel == TIME_SLOT_GRAY_COLOR for pixel in pixels):
            return (x, y), "gray"
    print(f"[TIME-OCR] time={target_time} box={boxes[0]} 버튼 배경색 미확인")
    return None, "unavailable"


def detect_time_slot_position(target_time):
    """Locate the requested time by OCR inside the configured screen region."""
    try:
        image = pyautogui.screenshot(region=TIME_SLOT_OCR_REGION).convert("RGB")
        for scale in (TIME_WINDOW_OCR_SCALE, 1):
            ocr_image = image.resize((image.width * scale, image.height * scale))
            result = _ocr_recognize(ocr_image)
            position, state = find_time_slot_in_ocr_image(image, result, target_time, scale)
            if position is not None or state == "ambiguous" or scale == 1:
                break
            print(f"[TIME-OCR] time={target_time} 원본 크기로 재검색")
    except Exception as exc:
        print(f"[TIME-OCR-FAIL] time={target_time} error={exc!r} - 클릭하지 않음")
        return None, "unavailable"
    if position is None:
        return None, state
    x = TIME_SLOT_OCR_REGION[0] + position[0]
    y = TIME_SLOT_OCR_REGION[1] + position[1]
    print(f"[TIME-OCR] time={target_time} coord=({x},{y}) state={state}")
    return (x, y), state


def detect_time_window_layout():
    """Determine which existing next/cancel button row is visible."""
    candidates = [
        source for source, y in (("default", 812), ("backup", 762))
        if is_window_marker_open(478, y, TIME_WINDOW_OPEN_COLOR)
    ]
    if len(candidates) != 1:
        print(f"[TIME-LAYOUT] 버튼 행 판별 실패: {candidates}")
        return None
    return candidates[0]

def confirm_time_slot_before_click(x, y):
    """Require the actual click point to match an available color in both samples."""
    matched, hits, total, sample = temporal_color_confirm_details(
        sample_count=2,
        required=2,
        interval=0.0,
        x=x,
        y=y,
        targets=TIME_AVAILABLE_COLORS,
        tol=20,
        radius=0,
        min_hits=1,
        use_strong=False,
    )
    r, g, b = fast_pixel(x, y)
    log_color_detection(
        "time-slot-before-click", matched, coords=(x, y), rgb=(r, g, b),
        target=TIME_AVAILABLE_COLORS,
        detail=f"hits={hits}/{total} sample={sample}/2",
    )
    return matched

# ============================
# 예약 실행
# ============================
@track_reservation_activity
def run_reservation(res, time_window_confirmed=False, monitor_manual_stall=False):
    global emergency_stop
    status.set(f"{res['id']}번 예약 실행 중...")

    stage_recorded = set()

    def mark_stage(stage_name, ok):
        if stage_name in stage_recorded:
            return
        record_stage_outcome(stage_name, ok)
        stage_recorded.add(stage_name)

    def close_failed_window_and_skip(stage_name):
        print(
            f"[WINDOW-OPEN-FAIL] stage={stage_name} "
            "→ ESC/X 정리 후 다음 예약 (확인 횟수는 위 window/LATE-OPEN 로그 참고)"
        )
        if not cancel_time_selection_with_fallback(stage_name):
            if emergency_stop:
                return "STOP"
            print(
                f"[WINDOW-OPEN-FAIL] stage={stage_name} "
                "정리 재시도까지 실패 - 다음 예약으로 진행"
            )
        return NEXT_RESERVATION_AFTER_ESC

    if not run_reservation_light_check():
        print("❌ 예약 시작 전 환경 점검/보정 실패 → 다음 예약")
        return "NEXT_RESERVATION"

    state = STATE_TIME
    manual_stage = None
    manual_stage_visits = 0

    while state != STATE_DONE and not emergency_stop:
        if monitor_manual_stall and f2_mode_var.get() == "manual":
            manual_stage_visits = manual_stage_visits + 1 if state == manual_stage else 1
            manual_stage = state
            if manual_stage_visits > MANUAL_STALL_FAILURE_LIMIT:
                log_popup_event(
                    f"[MANUAL-STALL] reservation={res['id']} stage={state} "
                    f"failures={MANUAL_STALL_FAILURE_LIMIT} next=pageup-restart"
                )
                return "MANUAL_STALLED"

        # ============================
        # 이미 예약됨 팝업 감지
        # ============================
        if detect_already_reserved():
            print("⚠ 이미 예약됨 팝업 감지 → 다음 예약으로 이동")
            if state == STATE_TIME:
                if not cancel_time_window_and_continue():
                    if emergency_stop:
                        return "STOP"
                    print("[ALREADY-RESERVED] 시간창 정리 재시도까지 실패 - 다음 예약으로 진행")
                return NEXT_RESERVATION_AFTER_ESC
            safe_click(665, 207)
            close_popup_with_esc()
            return "NEXT_RESERVATION"

        # ============================
        # 1) 시간 선택 단계
        # ============================
        if state == STATE_TIME:

            time_window_opened = time_window_confirmed or wait_for_time_window_ready()
            time_window_confirmed = False
            if emergency_stop:
                return "STOP"

            if not time_window_opened:
                mr, mg, mb = fast_pixel(478, 812)
                bright_r, bright_g, bright_b = fast_pixel(610, 262)
                print(
                    "❌ 시간창 미오픈(예약불가 날짜 가능성) → 다음 예약으로 이동 "
                    f"markerCoord=(478,812) markerRGB=({mr},{mg},{mb}) "
                    f"brightnessCoord=(610,262) rgb=({bright_r},{bright_g},{bright_b}) "
                    f"post_failure_diagnostic_markers=[{get_time_marker_debug()}]"
                )
                mark_stage("time", False)
                if not cancel_time_window_and_continue():
                    if emergency_stop:
                        return "STOP"
                    print("[TIME-WINDOW-FAIL] 시간창 정리 재시도까지 실패 - 다음 예약으로 진행")
                if f2_mode_var.get() == "manual":
                    if not safe_click(15, 1000, action="시간창 미오픈 후 예약화면 포커스"):
                        return "STOP"
                    print("[TIME-WINDOW-FOCUS] 수동모드 포커스 클릭 coord=(15,1000)")
                return NEXT_RESERVATION_AFTER_ESC

            selected_pos, slot_state = detect_time_slot_position(res["time"])
            if emergency_stop:
                return "STOP"

            if selected_pos is None:
                print("❌ 시간 OCR 또는 버튼 배경색 확인 실패 → 창 정리 후 다음 예약")
                mark_stage("time", False)
                if not cancel_time_window_and_continue():
                    if emergency_stop:
                        return "STOP"
                    print("[TIME-SLOT-FAIL] 시간창 정리 재시도까지 실패 - 다음 예약으로 진행")
                return NEXT_RESERVATION_AFTER_ESC

            selected_source = detect_time_window_layout()
            if selected_source is None:
                print("❌ 시간창 버튼 행 미확인 → 시간 클릭 없이 창 정리 후 다음 예약")
                mark_stage("time", False)
                if not cancel_time_window_and_continue():
                    if emergency_stop:
                        return "STOP"
                    print("[TIME-LAYOUT-FAIL] 시간창 정리 재시도까지 실패 - 다음 예약으로 진행")
                return NEXT_RESERVATION_AFTER_ESC

            if slot_state == "gray":
                x, y = (
                    TIME_WINDOW_CANCEL_COORDINATES[0]
                    if selected_source == "default"
                    else TIME_WINDOW_CANCEL_COORDINATES[1]
                )
                label = (
                    "기본 시간좌표 회색 취소"
                    if selected_source == "default"
                    else "백업 시간좌표 회색 취소"
                )
                print(
                    f"[TIME-SLOT-GRAY] time={res['time']} source={selected_source} "
                    f"next_cancel=({x},{y})"
                )
                mark_stage("time", False)
                if not cancel_time_window_at_coordinate_and_continue(x, y, label):
                    if emergency_stop:
                        return "STOP"
                    print("[TIME-SLOT-GRAY] 시간창 정리 재시도까지 실패 - 다음 예약으로 진행")
                return NEXT_RESERVATION_AFTER_ESC

            tx, ty = selected_pos
            if not click_and_confirm_selection(
                tx, ty, timeout=1.2,
                before_click=lambda: confirm_time_slot_before_click(tx, ty),
                label=f"time-slot-{res['time']}",
            ):
                if emergency_stop:
                    return "STOP"
                print(f"[FAIL] {res['time']} 시간 클릭 전/선택 색상 미감지 - 시간창 닫기 클릭 후 다음 예약")
                mark_stage("time", False)
                if not close_time_window_by_click_and_continue():
                    if emergency_stop:
                        return "STOP"
                    print("[TIME-SELECT-FAIL] 시간창 정리 재시도까지 실패 - 다음 예약으로 진행")
                return NEXT_RESERVATION_AFTER_ESC
            if selected_source == "backup":
                if not safe_sleep(0.2):
                    return "STOP"
                time_click = lambda after_click: safe_click(
                    520, 760, after_click=after_click
                )
            else:
                time_click = lambda after_click: safe_click(
                    520, 810, after_click=after_click
                )
            if not click_and_wait_for_window_transition(
                stage="time",
                close_stage="time-window-close",
                markers=TIME_WINDOW_MARKERS,
                old_window_open=detect_time_window_open,
                next_window_open=detect_court_window_open,
                click_action=time_click,
                close_debug=get_time_marker_debug,
                timeout=TIME_WINDOW_CLOSE_TIMEOUT_SEC,
            ):
                print("❌ 시간창 닫힘 확인 실패 - 다음 예약")
                print(f"[TIME-DEBUG] markers=[{get_time_marker_debug()}]")
                mark_stage("time", False)
                if not cancel_time_window_and_continue():
                    if emergency_stop:
                        return "STOP"
                    print("[TIME-TRANSITION-FAIL] 시간창 정리 재시도까지 실패 - 다음 예약으로 진행")
                return NEXT_RESERVATION_AFTER_ESC
            if not wait_for_court_window_open(timeout=COURT_WINDOW_OPEN_TIMEOUT_SEC):
                mark_stage("court", False)
                return close_failed_window_and_skip("court")

            mark_stage("time", True)

            state = STATE_COURT

        # ============================
        # 2) 코트 선택 단계
        # ============================
        elif state == STATE_COURT:
            # 완전 오름차순 순환 검색
            target_court = find_available_court(res["court"])

            if not target_court:
                print("❌ 코트 없음 → 다음 예약")
                safe_click(411, 807)
                mark_stage("court", False)
                return "NEXT_RESERVATION"

            cx, cy = court_positions[target_court]
            if not click_and_confirm_selection(
                cx, cy, timeout=1.2, label=f"court-{target_court}-selected",
                click_action=f"court-{target_court}",
            ):
                if emergency_stop:
                    return "STOP"
                cr, cg, cb = fast_pixel_strong(cx, cy)
                print(
                    f"[COURT-DEBUG] {target_court}번 ({cx},{cy}) RGB=({cr},{cg},{cb}) "
                    f"selected_target={SELECTED_COLOR}"
                )
                print(f"[FAIL] {target_court}번 코트 선택 색상 2회 클릭 후 미감지 - 다음 예약")
                mark_stage("court", False)
                cancel_time_selection_with_fallback("court")
                return "NEXT_RESERVATION"
            safe_sleep(court_delay_var.get())

            if not click_and_wait_for_window_transition(
                stage="court",
                close_stage="court-window-close",
                markers=COURT_WINDOW_MARKERS,
                old_window_open=detect_court_window_open,
                next_window_open=detect_usage_window_open,
                click_action=lambda after_click: safe_click(
                    532, 856, after_click=after_click
                ),
                close_debug=get_court_marker_debug,
                timeout=COURT_WINDOW_CLOSE_TIMEOUT_SEC,
            ):
                print("❌ 코트창 닫힘 확인 실패 - 다음 예약")
                print(f"[COURT-DEBUG] markers=[{get_court_marker_debug()}]")
                mark_stage("court", False)
                return "NEXT_RESERVATION"

            mark_stage("court", True)

            state = STATE_TYPE

        # ============================
        # 3) 이용유형 선택
        # ============================
        elif state == STATE_TYPE:

            # 창 열림 좌표는 클릭하지 않고 색상으로만 감지한다.
            if not wait_for_usage_type_window(timeout=USAGE_WINDOW_OPEN_TIMEOUT_SEC):
                ur, ug, ub = fast_pixel_strong(494, 821)
                print(f"[USAGE-DEBUG] (494,821) RGB=({ur},{ug},{ub}) expected~{WINDOW_OPEN_COLOR}")
                print(f"[USAGE-DEBUG] markers=[{get_usage_marker_debug()}]")
                print("❌ 이용유형 창 열림 색상 감지 실패")
                mark_stage("usage", False)
                return close_failed_window_and_skip("usage")

            for _ in range(2):
                if emergency_stop:
                    return "STOP"
                if not safe_click(529, 545):
                    if emergency_stop:
                        return "STOP"
                    print("[FAIL] 이용유형 클릭 실패 - 다음 예약")
                    mark_stage("usage", False)
                    return "NEXT_RESERVATION"
                if wait_for_usage_type_selected(timeout=1.2):
                    break
                if emergency_stop:
                    return "STOP"
            else:
                print("[FAIL] 이용유형 선택 색상 2회 클릭 후 미감지 - 다음 예약")
                mark_stage("usage", False)
                return "NEXT_RESERVATION"

            if not click_and_wait_for_window_transition(
                stage="usage",
                close_stage="usage-window-close",
                markers=USAGE_WINDOW_MARKERS,
                old_window_open=detect_usage_window_open,
                next_window_open=detect_people_window_open,
                click_action=lambda after_click: safe_click(
                    530, 820, after_click=after_click
                ),
                close_debug=get_usage_marker_debug,
                timeout=USAGE_WINDOW_CLOSE_TIMEOUT_SEC,
            ):
                print("❌ 이용유형창 닫힘 확인 실패 - 다음 예약")
                print(f"[USAGE-DEBUG] markers=[{get_usage_marker_debug()}]")
                mark_stage("usage", False)
                return "NEXT_RESERVATION"

            mark_stage("usage", True)

            state = STATE_PEOPLE

        # ============================
        # 4) 인원 선택 (최종 안정화)
        # ============================
        elif state == STATE_PEOPLE:

            # 창 열림 여부는 좌표 색상으로만 확인한다.
            if not wait_for_people_window_open(timeout=PEOPLE_WINDOW_OPEN_TIMEOUT_SEC):
                print("❌ 인원선택 창 열림 색상 감지 실패")
                print(f"[PEOPLE-DEBUG] markers=[{get_people_marker_debug()}]")
                mark_stage("people", False)
                return close_failed_window_and_skip("people")
            pr, pg, pb = fast_pixel(498, 1003)
            people_open_now = detect_people_window_open()
            people_test_log(
                "[TEST-PEOPLE][1] 인원창 열림 감지 성공 "
                f"coord=(498,1003) rgb=({pr},{pg},{pb}) people_open={people_open_now} markers=[{get_people_marker_debug()}]"
            )

            # 요청한 고정 순서:
            # 1) TAB 1회
            # 2) ENTER
            # 3) 현재 예약 항목의 인원값 입력
            # 4) ENTER
            # 5) 다음단계 클릭 ([엔터 기록] 좌표: 530,1003)
            if emergency_stop:
                return "STOP"

            if not safe_press("tab"):
                print("❌ [TEST-PEOPLE][2] TAB 입력 실패")
                return "STOP"
            people_test_log("[TEST-PEOPLE][2] TAB 입력 성공")
            if not safe_sleep(0.05):
                return "STOP"

            if not safe_press("enter"):
                print("❌ [TEST-PEOPLE][3] ENTER 입력 실패")
                return "STOP"
            if not safe_sleep(0.03):
                return "STOP"
            people_test_log("[TEST-PEOPLE][3] ENTER 입력 성공")

            people_text = str(res["people"]).strip()
            people_test_log(f"[TEST-PEOPLE][4] 예약 인원값 사용 people={people_text}")

            if people_text == "2":
                if not safe_press("2"):
                    print("❌ [TEST-PEOPLE][5] 인원 숫자 입력 실패 key=2")
                    return "STOP"
                people_test_log("[TEST-PEOPLE][5] 인원 숫자 입력 성공 people=2")
            elif people_text == "4":
                if not safe_press("4"):
                    print("❌ [TEST-PEOPLE][5] 인원 숫자 입력 실패 key=4")
                    return "STOP"
                people_test_log("[TEST-PEOPLE][5] 인원 숫자 입력 성공 people=4")
            else:
                for ch in people_text:
                    if not safe_press(ch):
                        print(f"❌ [TEST-PEOPLE][5] 인원 숫자 입력 실패 key={ch}")
                        return "STOP"
                people_test_log(f"[TEST-PEOPLE][5] 인원 숫자 입력 성공 people={people_text}")
            if not safe_sleep(0.03):
                return "STOP"

            if not safe_press("enter"):
                print("❌ [TEST-PEOPLE][6] ENTER 입력 실패")
                return "STOP"
            if not safe_sleep(0.05):
                return "STOP"
            people_test_log("[TEST-PEOPLE][6] ENTER 입력 성공")

            if not click_and_wait_for_window_transition(
                stage="people",
                close_stage="people-window-close",
                markers=PEOPLE_WINDOW_MARKERS,
                old_window_open=detect_people_window_open,
                next_window_open=lambda: (
                    detect_payment_window_open() and not detect_people_window_open()
                ),
                click_action=lambda after_click: safe_click(
                    530, 1003, after_click=after_click
                ),
                close_debug=get_people_marker_debug,
                timeout=PEOPLE_NEXT_STEP_MARKER_TIMEOUT_SEC,
            ):
                if emergency_stop:
                    return "STOP"
                print("❌ [TEST-PEOPLE][7] 다음단계 전환 실패 coord=(530,1003)")
                mark_stage("people", False)
                return "NEXT_RESERVATION"
            people_test_log("[TEST-PEOPLE][7] 다음단계 클릭 성공 coord=(530,1003)")
            pr, pg, pb = fast_pixel(498, 1003)
            people_open_now = detect_people_window_open()
            people_test_log(
                "[TEST-PEOPLE][8] 인원창 닫힘 감지 성공 "
                f"coord=(498,1003) rgb=({pr},{pg},{pb}) people_open={people_open_now} markers=[{get_people_marker_debug()}]"
            )

            mark_stage("people", True)

            state = STATE_PAYMENT

        # ============================
        # 5) 결제 단계
        # ============================
        elif state == STATE_PAYMENT:

            if not wait_for_payment_window(timeout=PAYMENT_WINDOW_OPEN_TIMEOUT_SEC):
                pr, pg, pb = fast_pixel_strong(492, 899)
                qr, qg, qb = fast_pixel_strong(574, 893)
                hr, hg, hb = fast_pixel_strong(498, 1003)
                payment_open, people_open = get_window_open_flags()
                marker_debug = get_payment_marker_debug()
                people_marker_debug = get_people_marker_debug()
                print(
                    "❌ 결제단계 진입 차단(창상태 불일치) "
                    f"payment_open={payment_open} people_open={people_open} "
                    f"payCoord=(492,899) payRGB=({pr},{pg},{pb}) "
                    f"payCoord2=(574,893) payRGB2=({qr},{qg},{qb}) "
                    f"peopleCoord=(498,1003) peopleRGB=({hr},{hg},{hb}) "
                    f"paymentMarkers=[{marker_debug}] peopleMarkers=[{people_marker_debug}]"
                )
                mark_stage("payment", False)
                return close_failed_window_and_skip("payment")

            # 대기 모드: 약관/카드 선택만 하고 결제창 닫은 뒤 다음 예약으로 이동
            if mode_var.get() == "wait":
                if not select_payment_options():
                    if emergency_stop:
                        return "STOP"
                    mark_stage("payment", False)
                    cancel_time_selection_with_fallback("payment")
                    return "NEXT_RESERVATION"
                safe_click(682, 125)
                if not wait_for_payment_window_close(timeout=PAYMENT_WINDOW_CLOSE_TIMEOUT_SEC):
                    print("⚠ 결제창 닫힘 확인 실패(대기 모드) - 다음 예약 진행")
                mark_stage("payment", True)
                return "NEXT_RESERVATION"

            # 결제 모드: 결제 클릭 후 정상/이미예약완료 분기 처리
            if detect_already_reserved():
                print("⚠ 결제단계에서 이미 예약됨 → 다음 예약")
                safe_click(665, 207)
                close_popup_with_esc()
                return "NEXT_RESERVATION"

            if not select_payment_options():
                if emergency_stop:
                    return "STOP"
                mark_stage("payment", False)
                cancel_time_selection_with_fallback("payment")
                return "NEXT_RESERVATION"
            payment_transition_log = WhiteTransitionLogger(
                "payment", PAYMENT_WINDOW_MARKERS
            )
            safe_click(530, 895, after_click=payment_transition_log.sample)

            pay_result = wait_payment_result(
                timeout=2.0, transition_log=payment_transition_log
            )

            if pay_result == "STOP":
                payment_transition_log.finish()
                return "STOP"

            if pay_result == "ALREADY_RESERVED":
                print("⚠ 결제 클릭 후 이미 예약됨 팝업 감지 → 다음 예약")
                safe_click(665, 207)
                close_popup_with_esc()
                payment_transition_log.finish()
                return "NEXT_RESERVATION"

            if pay_result == "FULL_AGREE":
                safe_click(807, 247)

            if not wait_for_payment_window_close(
                timeout=PAYMENT_WINDOW_CLOSE_TIMEOUT_SEC,
                transition_log=payment_transition_log,
            ):
                print("⚠ 결제창 닫힘 확인 실패(결제 모드) - 예약 완료로 계속 진행")

            status.set(f"{res['id']}번 예약 완료!")

            mark_stage("payment", True)

            state = STATE_DONE

    if emergency_stop:
        return "STOP"

    return "DONE"
# ============================
# 선택 예약 실행
# ============================
def click_selected_reservation_date(res):
    try:
        date = datetime.date.fromisoformat(str(res["date"]))
    except ValueError:
        status.set(f"❌ 예약 날짜 형식 오류 ({res['date']}) - 예약 중단")
        return False
    dx, dy = get_date_position(date.year, date.month, date.day)
    print(
        f"[SELECTED-DATE] date={date:%Y-%m-%d} coord=({dx},{dy}) "
        "calendar-month-unverified"
    )
    if not safe_sleep(DATE_CLICK_PREP_DELAY_SEC):
        return False
    if not safe_sleep(DATE_CLICK_BEFORE_CLICK_DELAY_SEC):
        return False
    logged_date_click(str(res["date"]), dx, dy, res["id"])
    return safe_sleep(calendar_delay_var.get())


def run_selected():
    global emergency_stop, running, next_auto_run_at, auto_repeat_armed, added_cooldown_until, pause_requested, verified_calendar_month

    if running:
        return
    start_run_summary("run_selected")
    running = True
    emergency_stop = False
    pause_requested = False

    # 선택 예약 실행 시에는 예약반복대기를 강제로 OFF 처리한다.
    auto_on_var.set(False)
    auto_off_var.set(True)
    auto_repeat_enabled.set(False)
    auto_repeat_armed = False
    next_auto_run_at = None
    added_cooldown_until = None
    with open(settings_path("repeat_settings.txt"), "w") as f:
        f.write("OFF")

    selected = tree.selection()
    if not selected:
        status.set("실행할 예약을 선택하세요")
        running = False
        return

    item = selected[0]
    values = tree.item(item)["values"]

    res = {
        "id": values[0],
        "date": values[1],
        "time": values[2],
        "court": int(values[3]),
        "people": int(values[4]),
    }

    verified_calendar_month = None
    if not click_selected_reservation_date(res):
        running = False
        print_run_summary_once("run_selected_end")
        return

    status.set(f"{res['id']}번 예약 시작 ({res['date']} {res['time']})")
    started_at = time.monotonic()
    try:
        result = run_reservation(res)
    except Exception:
        record_run_attempt("EXCEPTION", time.monotonic() - started_at, had_exception=True)
        print_run_summary_once("run_selected_exception")
        raise
    record_run_attempt(result, time.monotonic() - started_at)

    if result in ("NEXT_RESERVATION", NEXT_RESERVATION_AFTER_ESC):
        status.set(f"{res['id']}번 예약 불가")
        running = False
        print_run_summary_once("run_selected_end")
        return

    if emergency_stop:
        status.set("⛔ ESC로 전체 실행 취소됨")
        running = False
        print_run_summary_once("run_selected_end")
        return "STOP"

    tree.item(item, tags=("done",))
    running = False
    print_run_summary_once("run_selected_end")

# ============================
# 전체 예약 실행
# ============================
import subprocess

def check_ready_color_limited(max_try=5):
    """준비 색상 감지를 최대 max_try 회만 시도"""
    for _ in range(max_try):
        if emergency_stop:
            return False
        if check_ready_color():
            return True
        if not safe_sleep(0.1):
            return False
    return False


def wait_for_auto_start_response():
    """Check retry colors before loading on each polling iteration."""
    started_at = time.monotonic()
    deadline = started_at + AUTO_START_LOADING_TIMEOUT_SEC
    loading_started = None
    while True:
        if emergency_stop:
            return "STOP"
        if detect_auto_start_not_period_color():
            return "RETRY"
        color = fast_pixel(AUTO_START_LOADING_CHECK_X, AUTO_START_LOADING_CHECK_Y)
        now = time.monotonic()
        if now > deadline:
            result = "LOADING_TIMEOUT" if loading_started is not None else "NO_LOADING"
            print(
                f"[AUTO-START-LOADING] result={result} "
                f"elapsed={now - started_at:.3f}s RGB={color}"
            )
            return result
        loading_color_matched = color_close(
            *color,
            target=AUTO_START_LOADING_COLOR,
            tol=AUTO_START_LOADING_COLOR_TOL,
        )
        if loading_color_matched and loading_started is None:
            loading_started = now
            print(
                "[AUTO-START-LOADING] result=STARTED "
                f"coord=({AUTO_START_LOADING_CHECK_X},{AUTO_START_LOADING_CHECK_Y}) "
                f"RGB={color} target={AUTO_START_LOADING_COLOR} "
                f"tol={AUTO_START_LOADING_COLOR_TOL} elapsed={now - started_at:.3f}s"
            )
        elif not loading_color_matched and loading_started is not None:
            if detect_auto_start_not_period_color():
                return "RETRY"
            print(
                "[AUTO-START-LOADING] result=COMPLETED "
                f"elapsed={now - loading_started:.3f}s "
                f"total_elapsed={now - started_at:.3f}s RGB={color}"
            )
            ready_at = time.monotonic() + AUTO_START_AFTER_LOADING_DELAY_SEC
            while True:
                if emergency_stop:
                    return "STOP"
                if detect_auto_start_not_period_color():
                    return "RETRY"
                remaining = ready_at - time.monotonic()
                if remaining <= 0:
                    return "READY"
                if not safe_sleep(min(AUTO_START_LOADING_POLL_SEC, remaining)):
                    return "STOP"
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            result = "LOADING_TIMEOUT" if loading_started is not None else "NO_LOADING"
            print(
                f"[AUTO-START-LOADING] result={result} "
                f"elapsed={time.monotonic() - started_at:.3f}s RGB={color}"
            )
            return result
        if not safe_sleep(min(AUTO_START_LOADING_POLL_SEC, remaining)):
            return "STOP"


def detect_auto_start_not_period_color(colors=AUTO_START_NOT_PERIOD_COLORS):
    """지정한 재시도 색상과 정확히 일치하는지 확인한다."""
    color = fast_pixel(
        AUTO_START_NOT_PERIOD_CHECK_X,
        AUTO_START_NOT_PERIOD_CHECK_Y,
    )
    if color in colors:
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        log_popup_event(
            f"[AUTO-START-RETRY-COLOR] {timestamp} "
            f"coord=({AUTO_START_NOT_PERIOD_CHECK_X},{AUTO_START_NOT_PERIOD_CHECK_Y}) "
            f"RGB={color} result=MATCH"
        )
        return True
    return False


def get_first_reservation_date_position():
    """예약리스트 1번 예약의 날짜 좌표를 반환한다. 없으면 None."""
    items = get_tree_items_sorted_by_id()
    if not items:
        return None

    first_values = tree.item(items[0]).get("values", [])
    if len(first_values) < 2:
        return None

    date_text = str(first_values[1]).strip()
    try:
        y, m, d = map(int, date_text.split("-"))
    except Exception:
        return None

    return get_date_position(y, m, d)


def get_first_reservation_target_month():
    """Return the year and month of the first reservation in the list."""
    items = get_tree_items_sorted_by_id()
    if not items:
        return None
    values = tree.item(items[0]).get("values", [])
    if len(values) < 2:
        return None
    try:
        date_value = datetime.date.fromisoformat(str(values[1]).strip())
    except (TypeError, ValueError):
        return None
    return date_value.year, date_value.month


def recover_manual_blue_popup():
    begin_manual_recovery_trace("blue-popup")
    status.set("파란색 팝업 감지 → 완료 표시 유지, 미완료 예약부터 재시작 준비")
    popup_position = (AUTO_START_NOT_PERIOD_CHECK_X, AUTO_START_NOT_PERIOD_CHECK_Y)

    def wait_after(stage):
        started = time.monotonic()
        log_manual_recovery_trace(f"wait=begin stage={stage} configured_sec=1.000")
        completed = safe_sleep(1.0)
        log_manual_recovery_trace(
            f"wait={'complete' if completed else 'cancelled'} stage={stage} "
            f"elapsed_sec={time.monotonic() - started:.3f}"
        )
        if completed:
            return True
        log_popup_event(f"[MANUAL-POPUP] type=blue result=STOP stage={stage}")
        discard_manual_recovery_trace(stage)
        status.set("⚠ ESC로 취소됨")
        return False

    if not wait_after("current-reservation-stopped"):
        return "STOP"
    logged_click(*popup_position)
    if not wait_after("first-popup-click"):
        return "STOP"
    popup_rgb = fast_pixel(*popup_position)
    still_detected = popup_rgb == AUTO_START_RETRY_BLUE_COLOR
    log_manual_recovery_trace(
        f"popup-redetect coord={popup_position} rgb={popup_rgb} "
        f"target={AUTO_START_RETRY_BLUE_COLOR} matched={still_detected}"
    )
    if not wait_after("popup-redetect"):
        return "STOP"
    if still_detected:
        logged_click(*popup_position)
        if not wait_after("second-popup-click"):
            return "STOP"
    else:
        log_manual_recovery_trace("popup-click-2=skipped reason=popup-not-detected")

    for attempt in (1, 2):
        logged_click(15, 1000, action="파란색 팝업 복구 PageUp 포커스")
        if not wait_after(f"focus-click-{attempt}"):
            return "STOP"
        action = f"manual-blue-retry-{attempt}"
        if not send_pageup_to_reservation_window(action, click_page=False):
            log_popup_event(f"[MANUAL-POPUP] type=blue result=STOP stage=pageup-{attempt}")
            discard_manual_recovery_trace(f"pageup-{attempt}-failed-or-cancelled")
            status.set(f"❌ 파란색 팝업 복구 PageUp {attempt}회차 실패 또는 취소")
            return "STOP"
        if not wait_after(f"pageup-{attempt}"):
            return "STOP"

    log_popup_event(
        "[MANUAL-POPUP] type=blue result=READY pageup_count=2 next=restart-from-first-pending"
    )
    return "RESTART_ALL"


def clear_manual_start_popup():
    """수동 팝업 처리 결과를 READY/CLEARED/RESTART_ALL/STOP으로 반환한다."""
    if not safe_sleep(0):
        return "STOP"
    if detect_auto_start_not_period_color((AUTO_START_RETRY_BLUE_COLOR,)):
        return recover_manual_blue_popup()
    popup = None
    for name, position, color in (
        ("error", MANUAL_ERROR_POPUP_POSITION, MANUAL_ERROR_POPUP_COLOR),
        ("devtools", MANUAL_DEV_POPUP_POSITION, MANUAL_DEV_POPUP_COLOR),
    ):
        if name != "error":
            pyautogui.moveTo(*position)
        rgb = fast_pixel(*position)
        active_colors = (
            (color, MANUAL_ERROR_POPUP_HOVER_COLOR) if name == "error" else (color,)
        )
        matched = rgb in active_colors
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        log_popup_event(
            f"[MANUAL-POPUP-CHECK] {timestamp} type={name} "
            f"coord=({position[0]},{position[1]}) RGB={rgb} "
            f"target={color} active_colors={active_colors} matched={matched}"
        )
        if matched:
            popup = (name, position, color, active_colors)
            break
    if popup is None:
        return "READY"

    name, position, color, active_colors = popup
    status.set(f"수동 시작 팝업 감지 ({name}) → 복구 절차 진행")
    log_popup_event(f"[MANUAL-POPUP] 감지 type={name} coord={position} RGB={color}")
    if name == "devtools":
        begin_manual_recovery_trace("devtools-popup")
        log_popup_event(
            "[MANUAL-DEVTOOLS-RECOVERY] event=popup-detected "
            f"wait_sec={MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC:.1f}"
        )
        if not safe_sleep(MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC):
            discard_manual_recovery_trace("after-detection-wait-cancelled")
            return "STOP"
        log_manual_recovery_trace(
            "event=current-reservation-work-stopped "
            f"wait_sec={MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC:.1f}"
        )
        if not safe_sleep(MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC):
            discard_manual_recovery_trace("after-stop-wait-cancelled")
            return "STOP"
        log_manual_recovery_trace(
            f"popup-click-1=begin coord={position}"
        )
        logged_click(*position)
        if not safe_sleep(MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC):
            discard_manual_recovery_trace("after-first-popup-click-cancelled")
            return "STOP"
        pyautogui.moveTo(*position)
        popup_rgb = fast_pixel(*position)
        popup_still_detected = popup_rgb in active_colors
        log_manual_recovery_trace(
            f"popup-redetect coord={position} "
            f"rgb={popup_rgb} matched={popup_still_detected}"
        )
        if not safe_sleep(MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC):
            discard_manual_recovery_trace("after-popup-redetection-wait-cancelled")
            return "STOP"
        if popup_still_detected:
            log_manual_recovery_trace(
                f"popup-click-2=begin coord={position}"
            )
            logged_click(*position)
            if not safe_sleep(MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC):
                discard_manual_recovery_trace("after-second-popup-click-cancelled")
                return "STOP"
        else:
            log_manual_recovery_trace("popup-click-2=skipped reason=popup-not-detected")

        log_manual_recovery_trace("focus-click=begin coord=(15, 1000)")
        logged_click(15, 1000, action="개발자도구 복구 PageUp 포커스")
        if not safe_sleep(MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC):
            discard_manual_recovery_trace("after-focus-click-cancelled")
            return "STOP"
        if not send_pageup_to_reservation_window(
            "manual-devtools-recovery",
            click_page=False,
            focused_window_only=True,
        ):
            status.set("❌ 개발자도구 복구 PageUp 실패 - 수동 예약 중단")
            log_popup_event("[MANUAL-DEVTOOLS-RECOVERY] result=STOP stage=pageup")
            discard_manual_recovery_trace("pageup-failed-or-cancelled")
            return "STOP"
        if not safe_sleep(MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC):
            discard_manual_recovery_trace("after-pageup-wait-cancelled")
            return "STOP"
        log_popup_event(
            "[MANUAL-DEVTOOLS-RECOVERY] result=READY pageup_count=1 "
            "next=restart-from-first-pending"
        )
        return "RESTART_ALL"

    status.set(f"수동 시작 팝업 감지 ({name}) → 0.1초 간격 2회 클릭")
    if name == "error":
        log_popup_event("[MANUAL-POPUP] 오류창 감지 후 0.1초 대기 → 첫 클릭")
        if not safe_sleep(MANUAL_POPUP_RECLICK_DELAY_SEC):
            return "STOP"
    if not safe_sleep(0):
        return "STOP"
    logged_click(*position)
    if not safe_sleep(MANUAL_POPUP_RECLICK_DELAY_SEC):
        return "STOP"
    logged_click(*position)
    if not safe_sleep(MANUAL_POPUP_RECLICK_DELAY_SEC):
        return "STOP"

    deadline = time.monotonic() + MANUAL_START_POPUP_CLOSE_TIMEOUT_SEC
    stable_hits = 0
    while time.monotonic() < deadline:
        if not safe_sleep(0):
            return "STOP"
        if fast_pixel(*position) in active_colors:
            stable_hits = 0
        else:
            stable_hits += 1
            if stable_hits >= WINDOW_CLOSE_STABLE_HITS:
                if not send_pageup_to_reservation_window(
                    f"manual-{name}-close", click_page=False
                ):
                    log_popup_event(f"[MANUAL-POPUP] type={name} result=STOP stage=pageup")
                    status.set("❌ PageUp 전송 실패 또는 취소 - 수동 시작 중단")
                    return "STOP"
                if not safe_sleep(MANUAL_START_RETRY_AFTER_PAGE_UP_DELAY_SEC):
                    return "STOP"
                log_popup_event(
                    f"[MANUAL-POPUP] 닫힘 확인 type={name} coord={position} "
                    "pageup=True → 시작 전 검사부터 재시작",
                    persist=True,
                )
                return "CLEARED"
        if not safe_sleep(WINDOW_DETECT_POLL_INTERVAL_SEC):
            return "STOP"

    status.set(f"❌ 팝업 닫힘 미확인 ({name}) - 수동 시작 중단")
    log_popup_event(
        f"[MANUAL-POPUP] 닫힘 확인 실패 type={name} "
        "- 다음 클릭/PageUp 없이 수동 시작 중단"
    )
    return "STOP"


def click_manual_date_with_retry(date_text, reservation_id, date_position=None):
    """Check popups and white date pixels; return SKIP_DATE for unavailable dates."""
    if not is_verified_calendar_month(date_text):
        return None
    if date_position is None:
        try:
            year, month, day = map(int, str(date_text).split("-"))
        except ValueError:
            status.set(f"❌ 예약 날짜 형식이 잘못되어 {reservation_id}번 예약을 중단합니다")
            return None
        date_position = get_date_position(year, month, day)

    dx, dy = date_position
    def date_is_available(attempt):
        pyautogui.moveTo(*MANUAL_DATE_HOVER_RESET_POSITION)
        if not safe_sleep(MANUAL_DATE_HOVER_RESET_WAIT_SEC):
            status.set("⚠ ESC로 취소됨")
            return None
        rgb = fast_pixel(dx, dy)
        matched = rgb == (255, 255, 255)
        log_manual_diagnostic(
            f"date-color reservation={reservation_id} date={date_text} "
            f"attempt={attempt} coord=({dx},{dy}) rgb={rgb} "
            f"pointer={MANUAL_DATE_HOVER_RESET_POSITION} detection=pixel-only "
            f"target=(255,255,255) matched={matched} "
            f"next={'click-date' if matched else 'next-reservation'}"
        )
        if not matched:
            status.set(f"{reservation_id}번 날짜 흰색 미감지 RGB={rgb} → 다음 예약")
        return matched

    popup_result = clear_manual_start_popup()
    if popup_result != "READY":
        return popup_result if popup_result == "RESTART_ALL" else (
            "RESTART" if popup_result == "CLEARED" else None
        )
    available = date_is_available(1)
    if available is None:
        return None
    if not available:
        return "SKIP_DATE"
    logged_date_click(str(date_text), dx, dy, reservation_id, attempt=1)
    if not safe_sleep(0.5):
        status.set("⚠ ESC로 취소됨")
        return None
    if wait_for_time_window_ready(
        max_attempts=1,
        log_context=f"manual-date reservation={reservation_id} first-click",
        save_diagnostic_on_failure=False,
    ):
        return True
    if emergency_stop:
        status.set("⚠ ESC로 취소됨")
        return None

    print(
        f"[MANUAL-DATE-RETRY] 시간창 미오픈 → 날짜 재클릭 "
        f"reservation={reservation_id} coord=({dx},{dy})"
    )
    popup_result = clear_manual_start_popup()
    if popup_result != "READY":
        return popup_result if popup_result == "RESTART_ALL" else (
            "RESTART" if popup_result == "CLEARED" else None
        )
    available = date_is_available(2)
    if available is None:
        return None
    if not available:
        return "SKIP_DATE"
    logged_date_click(str(date_text), dx, dy, reservation_id, attempt=2)
    return False


def wait_for_manual_start_response():
    """수동 시작 후 파란색을 우선 검사하며 팝업과 로딩을 확인한다."""
    popup_check_at = time.monotonic() + AUTO_START_AFTER_FIRST_CLICK_DELAY_SEC
    loading_deadline = time.monotonic() + AUTO_START_LOADING_TIMEOUT_SEC
    popup_checked = False
    while True:
        if emergency_stop:
            return "STOP"
        if detect_auto_start_not_period_color((AUTO_START_RETRY_BLUE_COLOR,)):
            return "RETRY"
        loading_color = fast_pixel(AUTO_START_LOADING_CHECK_X, AUTO_START_LOADING_CHECK_Y)
        if not popup_checked and time.monotonic() >= popup_check_at:
            popup_result = clear_manual_start_popup()
            if popup_result != "READY":
                return popup_result
            popup_checked = True
            continue
        if popup_checked and not color_close(
            *loading_color,
            target=AUTO_START_LOADING_COLOR,
            tol=AUTO_START_LOADING_COLOR_TOL,
        ):
            break
        if time.monotonic() >= loading_deadline:
            log_popup_event("[MANUAL-START] stage=loading result=TIMEOUT")
            return "TIMEOUT"
        if not safe_sleep(AUTO_START_LOADING_POLL_SEC):
            return "STOP"

    ready_at = time.monotonic() + AUTO_START_AFTER_FIRST_CLICK_DELAY_SEC
    while True:
        if emergency_stop:
            return "STOP"
        if detect_auto_start_not_period_color((AUTO_START_RETRY_BLUE_COLOR,)):
            return "RETRY"
        remaining = ready_at - time.monotonic()
        if remaining <= 0:
            return "READY"
        if not safe_sleep(min(AUTO_START_LOADING_POLL_SEC, remaining)):
            return "STOP"


def run_manual_start_flow(items=None):
    """수동 시작 시 예약 화면에 진입하고 예약리스트 첫 날짜를 선택한다."""
    if items is None:
        items = get_tree_items_sorted_by_id()
    if not items:
        status.set("❌ 예약리스트가 비어 있어 수동 시작을 중단합니다")
        return None

    first_values = tree.item(items[0]).get("values", [])
    if len(first_values) < 2:
        status.set("❌ 예약리스트 1번 날짜를 찾지 못해 수동 시작을 중단합니다")
        return None
    try:
        y, m, d = map(int, str(first_values[1]).split("-"))
    except ValueError:
        status.set("❌ 예약 날짜 형식이 잘못되어 수동 시작을 중단합니다")
        return None
    date_pos = get_date_position(y, m, d)
    if date_pos is None:
        status.set("❌ 예약 날짜 좌표를 찾지 못해 수동 시작을 중단합니다")
        return None

    failed_stage = None
    failure_count = 0
    start_attempt = 0
    while True:
        if emergency_stop:
            status.set("⚠ ESC로 취소됨")
            return None

        start_attempt += 1
        log_manual_diagnostic(
            f"start-attempt={start_attempt} first_id={first_values[0]} "
            f"date={first_values[1]} expected={y:04d}-{m:02d} "
            f"previous_failed_stage={failed_stage} failures={failure_count}"
        )
        popup_result = clear_manual_start_popup()
        log_manual_diagnostic(f"start-attempt={start_attempt} popup-result={popup_result}")
        if popup_result == "STOP":
            if emergency_stop:
                status.set("⚠ ESC로 취소됨")
            return None
        if popup_result == "RESTART_ALL":
            return "RESTART_ALL"
        if popup_result == "CLEARED":
            continue

        print("[MANUAL-START] 시작 전 팝업 미감지 → (235,325) 클릭 후 정상 진행")
        status.set("수동 시작흐름 실행 중...")
        log_manual_recovery_trace(
            f"restart-click=begin coord=({AUTO_START_FIRST_CLICK_X},"
            f"{AUTO_START_FIRST_CLICK_Y}) next_id={first_values[0]}"
        )
        try:
            logged_click(
                AUTO_START_FIRST_CLICK_X,
                AUTO_START_FIRST_CLICK_Y,
                pause_after=False,
            )
        except Exception:
            discard_manual_recovery_trace("restart-click-error")
            raise
        if _manual_recovery_trace is not None:
            log_manual_recovery_trace(
                f"restart-click=sent coord=({AUTO_START_FIRST_CLICK_X},"
                f"{AUTO_START_FIRST_CLICK_Y}) next_id={first_values[0]}"
            )
            persist_manual_recovery_trace()
        response_started = time.monotonic()
        response = wait_for_manual_start_response()
        log_manual_diagnostic(
            f"start-attempt={start_attempt} loading-response={response} "
            f"elapsed_sec={time.monotonic() - response_started:.3f}"
        )
        if response == "STOP":
            if emergency_stop:
                status.set("⚠ ESC로 취소됨")
            return None
        if response == "RETRY":
            response = recover_manual_blue_popup()
            if response == "STOP":
                return None
        if response == "RESTART_ALL":
            return "RESTART_ALL"
        if response == "CLEARED":
            continue
        if response == "TIMEOUT":
            failure_count = failure_count + 1 if failed_stage == "loading" else 1
            failed_stage = "loading"
            log_popup_event(
                f"[MANUAL-STALL-CHECK] stage=loading failures={failure_count}/"
                f"{MANUAL_STALL_FAILURE_LIMIT}"
            )
            if failure_count >= MANUAL_STALL_FAILURE_LIMIT:
                return "RESTART" if recover_manual_stall("loading") else None
            continue

        logged_click(AUTO_START_NEXT_MONTH_CLICK_X, AUTO_START_NEXT_MONTH_CLICK_Y)
        if not safe_sleep(AUTO_START_AFTER_NEXT_CLICK_DELAY_SEC):
            status.set("⚠ ESC로 취소됨")
            return None

        if not wait_for_calendar_month(y, m):
            if emergency_stop:
                status.set("⚠ ESC로 취소됨")
                return None
            status.set(
                f"달력 연·월 미확인 (목표 {y:04d}-{m:02d}) → "
                "관내우선예약 업데이트부터 재시도"
            )
            print(
                f"[MANUAL-START] calendar-month result=FAIL "
                f"expected={y:04d}-{m:02d} next=restart-from-update"
            )
            failure_count = failure_count + 1 if failed_stage == "calendar-month" else 1
            failed_stage = "calendar-month"
            log_popup_event(
                f"[MANUAL-STALL-CHECK] stage=calendar-month failures={failure_count}/"
                f"{MANUAL_STALL_FAILURE_LIMIT} expected={y:04d}-{m:02d}"
            )
            if failure_count >= MANUAL_STALL_FAILURE_LIMIT:
                return "RESTART" if recover_manual_stall("calendar-month") else None
            continue

        pyautogui.press("pagedown")
        if not safe_sleep(MANUAL_START_AFTER_PAGE_DOWN_DELAY_SEC):
            status.set("⚠ ESC로 취소됨")
            return None

        time_window_confirmed = click_manual_date_with_retry(
            first_values[1], first_values[0], date_position=date_pos
        )
        if time_window_confirmed is None:
            return None
        if time_window_confirmed == "RESTART_ALL":
            return "RESTART_ALL"
        if time_window_confirmed == "RESTART":
            return "RESTART"
        return True, time_window_confirmed


def get_manual_pending_items():
    """Return unfinished reservations in ID order without modifying tags."""
    return [
        item for item in get_tree_items_sorted_by_id()
        if "done" not in tree.item(item)["tags"]
    ]


def recover_manual_stall(stage):
    if not safe_sleep(0):
        return False
    begin_manual_recovery_trace(stage)
    all_items = get_tree_items_sorted_by_id()
    items = get_manual_pending_items()
    completed_count = len(all_items) - len(items)
    first_id = (
        tree.item(items[0], "values")[0]
        if items and tree.item(items[0], "values")
        else None
    )
    log_manual_recovery_trace(
        f"completion-preserved count={completed_count} "
        f"reservation_count={len(all_items)} pending_count={len(items)} restart_first_id={first_id}"
    )
    status.set(f"진행 정체 감지 ({stage}) → 완료 표시 유지 후 PageUp, 미완료 예약부터 재시작")
    log_popup_event(
        f"[MANUAL-STALL] stage={stage} failures={MANUAL_STALL_FAILURE_LIMIT} "
        f"action=preserve-done-tags count={completed_count} pageup-restart"
    )
    before_pageup_started = time.monotonic()
    log_manual_recovery_trace(
        f"wait-before-pageup=begin configured_sec="
        f"{MANUAL_STALL_BEFORE_PAGE_UP_DELAY_SEC:.3f}"
    )
    if not safe_sleep(MANUAL_STALL_BEFORE_PAGE_UP_DELAY_SEC):
        log_manual_recovery_trace(
            f"wait-before-pageup=cancelled elapsed_sec="
            f"{time.monotonic() - before_pageup_started:.3f}"
        )
        log_popup_event(f"[MANUAL-STALL] stage={stage} result=STOP reason=before-pageup-cancelled")
        discard_manual_recovery_trace("before-pageup-cancelled")
        return False
    log_manual_recovery_trace(
        f"wait-before-pageup=complete configured_sec="
        f"{MANUAL_STALL_BEFORE_PAGE_UP_DELAY_SEC:.3f} "
        f"elapsed_sec={time.monotonic() - before_pageup_started:.3f}"
    )
    if not send_pageup_to_reservation_window(
        "manual-stall-recovery", focus_click_position=(15, 1000)
    ):
        status.set("❌ 정체 복구 PageUp 실패 또는 취소 - 수동 예약 중단")
        log_popup_event(f"[MANUAL-STALL] stage={stage} result=STOP reason=pageup")
        discard_manual_recovery_trace("pageup-failed-or-cancelled")
        return False
    after_pageup_started = time.monotonic()
    log_manual_recovery_trace(
        f"wait-after-pageup-1=begin configured_sec="
        f"{MANUAL_START_RETRY_AFTER_PAGE_UP_DELAY_SEC:.3f}"
    )
    if not safe_sleep(MANUAL_START_RETRY_AFTER_PAGE_UP_DELAY_SEC):
        log_manual_recovery_trace(
            f"wait-after-pageup-1=cancelled elapsed_sec="
            f"{time.monotonic() - after_pageup_started:.3f}"
        )
        log_popup_event(f"[MANUAL-STALL] stage={stage} result=STOP reason=cancelled")
        discard_manual_recovery_trace("after-first-pageup-cancelled")
        return False
    log_manual_recovery_trace(
        f"wait-after-pageup-1=complete configured_sec="
        f"{MANUAL_START_RETRY_AFTER_PAGE_UP_DELAY_SEC:.3f} "
        f"elapsed_sec={time.monotonic() - after_pageup_started:.3f}"
    )
    if not send_pageup_to_reservation_window(
        "manual-stall-recovery-second", focus_click_position=(15, 1000)
    ):
        status.set("❌ 정체 복구 두 번째 PageUp 실패 또는 취소 - 수동 예약 중단")
        log_popup_event(f"[MANUAL-STALL] stage={stage} result=STOP reason=second-pageup")
        discard_manual_recovery_trace("second-pageup-failed-or-cancelled")
        return False
    after_second_pageup_started = time.monotonic()
    log_manual_recovery_trace(
        f"wait-after-pageup-2=begin configured_sec="
        f"{MANUAL_START_RETRY_AFTER_PAGE_UP_DELAY_SEC:.3f}"
    )
    if not safe_sleep(MANUAL_START_RETRY_AFTER_PAGE_UP_DELAY_SEC):
        log_manual_recovery_trace(
            f"wait-after-pageup-2=cancelled elapsed_sec="
            f"{time.monotonic() - after_second_pageup_started:.3f}"
        )
        log_popup_event(f"[MANUAL-STALL] stage={stage} result=STOP reason=second-pageup-wait-cancelled")
        discard_manual_recovery_trace("after-second-pageup-cancelled")
        return False
    log_manual_recovery_trace(
        f"wait-after-pageup-2=complete configured_sec="
        f"{MANUAL_START_RETRY_AFTER_PAGE_UP_DELAY_SEC:.3f} "
        f"elapsed_sec={time.monotonic() - after_second_pageup_started:.3f}"
    )
    log_popup_event(
        f"[MANUAL-STALL] stage={stage} failures={MANUAL_STALL_FAILURE_LIMIT} "
        f"result=READY preserved_done={completed_count} pageup_count=2 "
        f"next=restart-from-first-pending id={first_id}"
    )
    return True


def run_manual_start_with_restart(items):
    """Restart from the first pending item after a pre-date popup recovery."""
    pending_set = set(items)
    items = [item for item in get_manual_pending_items() if item in pending_set]
    while True:
        if not items:
            status.set("모든 예약 완료 - 미완료 예약 없음")
            discard_manual_recovery_trace("no-pending-reservations")
            return items, None
        result = run_manual_start_flow(items)
        if result == "RESTART_ALL":
            items = get_manual_pending_items()
            if not items:
                status.set("예약리스트가 비어 있어 재시작할 수 없습니다")
                discard_manual_recovery_trace("no-reservations-to-restart")
                return items, None
            log_popup_event(
                f"[MANUAL-POPUP-RESTART-ALL] next_id="
                f"{tree.item(items[0])['values'][0]} skip_done=True"
            )
            continue
        if result != "RESTART":
            discard_manual_recovery_trace("restart-flow-ended-before-click")
            return items, result
        items = [
            item for item in get_tree_items_sorted_by_id()
            if "done" not in tree.item(item)["tags"]
        ]
        if not items:
            status.set("모든 예약 완료 - 수동 시작 중단")
            discard_manual_recovery_trace("no-reservations-to-restart")
            return items, None
        log_popup_event(
            f"[MANUAL-DATE-RESTART] next_id={tree.item(items[0])['values'][0]} "
            "skip_done=True"
        )


@track_reservation_activity
def start_on_enter(
    event=None,
    from_auto=False,
    from_f2=False,
    pending_only=False,
    click_repeat_round=1,
    click_repeat_count=None,
    click_repeat_base=None,
    list_repeat_base=None,
):
    global emergency_stop, auto_repeat_armed, next_auto_run_at, refresh_repeat_enabled, sync_done_for_target, refresh_stop_guard_enabled, pause_requested, verified_calendar_month
    repeat_from_auto = from_auto
    if from_auto and not from_f2 and (pause_requested or emergency_stop):
        return
    if f2_mode_var.get() == "auto" and get_target_time() is None:
        status.set(TARGET_TIME_ERROR)
        return
    emergency_stop = False
    verified_calendar_month = None
    pause_requested = False
    auto_repeat_armed = False

    # 새로고침은 F2 자동 모드에서만 동작한다.
    if not from_auto and not from_f2 and f2_mode_var.get() == "auto":
        arm_scheduled_time_sync()
        if focus_reservation_window() and send_refresh_f5():
            status.set("시작 확인용 새로고침 1회 실행 완료")

            stop_dt = get_refresh_stop_datetime()
            if stop_dt is not None and datetime.datetime.now() >= stop_dt:
                refresh_repeat_enabled = False
                auto_repeat_armed = False
                sync_done_for_target = False
                refresh_stop_guard_enabled = False
                next_auto_run_at = None
                status.set("새로고침 종료 시각(목표 -10분) 경과 - 반복 미시작")
            else:
                refresh_repeat_enabled = True
                auto_repeat_armed = True
                sync_done_for_target = False
                refresh_stop_guard_enabled = True
                next_auto_run_at = time.time() + get_randomized_interval_seconds(
                    get_refresh_interval_seconds(), 10
                )
        else:
            status.set("시작 확인용 새로고침 1회 실패")

    # F2 자동 모드 대기
    if f2_mode_var.get() == "auto" and not from_auto and not from_f2:
        status.set("⏳ F2 자동 모드 — 목표시간 설정까지 대기합니다")
        return

    if list_repeat_base is None:
        list_repeat_base = read_repeat_count_base(list_repeat_count_var, 10)

    if f2_mode_var.get() == "auto":
        click_repeat_base = None
        click_repeat_count = 1
        print(
            "[RESERVATION-START-CLICK-REPEAT-COUNT] "
            "disabled mode=auto reason=list-repeat-only"
        )
    elif click_repeat_count is None:
        click_repeat_base = read_repeat_count_base(
            reservation_click_repeat_count_var, 10
        )
        click_repeat_count = choose_repeat_count(
            click_repeat_base, RESERVATION_START_CLICK_REPEAT_COUNT_JITTER
        )
        print(
            "[RESERVATION-START-CLICK-REPEAT-COUNT] "
            f"base={click_repeat_base} selected={click_repeat_count} "
            f"range={max(1, click_repeat_base - RESERVATION_START_CLICK_REPEAT_COUNT_JITTER)}-"
            f"{click_repeat_base + RESERVATION_START_CLICK_REPEAT_COUNT_JITTER}"
        )
    else:
        click_repeat_count = max(1, int(click_repeat_count))
        if click_repeat_base is None:
            click_repeat_base = read_repeat_count_base(
                reservation_click_repeat_count_var, 10
            )

    # ============================
    # 자동 실행(from_auto) 루틴
    # ============================
    auto_start_date_clicked = False
    manual_start_date_clicked = False
    manual_start_time_window_confirmed = False
    items = get_tree_items_sorted_by_id()
    if pending_only or f2_mode_var.get() == "manual":
        items = [item for item in items if "done" not in tree.item(item)["tags"]]
        if not items:
            status.set("예약반복대기 중 - 모든 예약 완료")
            return
    if f2_mode_var.get() == "manual":
        log_popup_event(
            f"[RESERVATION-START-CLICK-ROUND] "
            f"round={click_repeat_round}/{click_repeat_count} mode=manual"
        )
        items, manual_start_result = run_manual_start_with_restart(items)
        if manual_start_result is None:
            return
        manual_start_date_clicked, manual_start_time_window_confirmed = (
            manual_start_result
        )

    if from_auto:
        if not focus_reservation_window():
            stop_all_automation("❌ 예약 브라우저 포커스 실패 - 자동 시작 클릭 중단")
            return
        reservation_hwnd = get_browser_hwnd()
        foreground_hwnd = ctypes.windll.user32.GetForegroundWindow()
        print(
            "[AUTO-START-FOCUS] focus_attempt=PASS "
            f"reservation_hwnd={reservation_hwnd} foreground_hwnd={foreground_hwnd}"
        )

        target_calendar_month = get_first_reservation_target_month()
        if target_calendar_month is None:
            status.set("❌ 예약 리스트 첫 항목의 날짜를 읽지 못해 자동 시작을 중단합니다")
            emergency_stop = True
            return
        target_year, target_month = target_calendar_month

        attempt = 0
        while True:
            if emergency_stop:
                status.set("⚠ ESC로 취소됨")
                return

            attempt += 1
            status.set(
                f"관내예약 클릭 회차 {click_repeat_round}/{click_repeat_count} "
                f"시작흐름 실행 중... ({attempt})"
            )
            log_popup_event(
                f"[RESERVATION-START-CLICK-ROUND] "
                f"round={click_repeat_round}/{click_repeat_count} "
                f"mode=auto attempt={attempt}"
            )

            logged_click(
                AUTO_START_FIRST_CLICK_X,
                AUTO_START_FIRST_CLICK_Y,
                action=f"관내예약 attempt={attempt}",
                pause_after=False,
            )
            response = wait_for_auto_start_response()
            if response == "NO_LOADING":
                print(
                    "[AUTO-START-LOADING] 로딩 픽셀 미감지 - "
                    "클릭 재시도 대신 달력 목표 월 확인으로 계속 진행"
                )

            if response == "LOADING_TIMEOUT":
                stop_all_automation(
                    "❌ 관내예약 화면 로딩이 제한시간 내 완료되지 않아 중단"
                )
                return

            if response == "RETRY":
                status.set("재시도 색상 감지 → (665, 207) 클릭 후 관내우선예약 재클릭")
                print(
                    "[AUTO-START] coord=(665,207) "
                    "→ 클릭 후 관내우선예약 재클릭"
                )
                logged_click(AUTO_START_NOT_PERIOD_CHECK_X, AUTO_START_NOT_PERIOD_CHECK_Y)
                if not safe_sleep(AUTO_START_RETRY_CLICK_DELAY_SEC):
                    status.set("⚠ ESC로 취소됨")
                    return
                continue

            if response == "STOP":
                status.set("⚠ ESC로 취소됨")
                return

            # 4) 다음달 클릭
            logged_click(AUTO_START_NEXT_MONTH_CLICK_X, AUTO_START_NEXT_MONTH_CLICK_Y)
            if not safe_sleep(AUTO_START_AFTER_NEXT_CLICK_DELAY_SEC):
                status.set("⚠ ESC로 취소됨")
                return

            if not wait_for_calendar_month(target_year, target_month):
                if emergency_stop:
                    status.set("⚠ ESC로 취소됨")
                    return
                status.set(
                    f"달력 연·월 미확인 (목표 {target_year:04d}-{target_month:02d}) "
                    "→ 관내우선예약 업데이트부터 재시도"
                )
                print(
                    f"[AUTO-START] attempt={attempt} step=calendar-month "
                    f"result=FAIL expected={target_year:04d}-{target_month:02d} "
                    "next=restart-from-update"
                )
                continue

            # 5) 페이지다운
            pyautogui.press("pagedown")

            # 6) 대기
            if not safe_sleep(AUTO_START_AFTER_PAGE_DOWN_DELAY_SEC):
                status.set("⚠ ESC로 취소됨")
                return

            # White gates the date click; the opened window is still verified.
            date_pos = get_first_reservation_date_position()
            if date_pos is None:
                status.set("❌ 예약리스트 1번 날짜를 찾지 못해 자동 시작 중단")
                emergency_stop = True
                return

            dx, dy = date_pos
            first_item = get_tree_items_sorted_by_id()[0]
            first_values = tree.item(first_item).get("values", [])
            if not is_verified_calendar_month(first_values[1]):
                return
            pyautogui.moveTo(*MANUAL_DATE_HOVER_RESET_POSITION)
            if not safe_sleep(MANUAL_DATE_HOVER_RESET_WAIT_SEC):
                status.set("⚠ ESC로 취소됨")
                return
            date_rgb = fast_pixel(dx, dy)
            date_available = date_rgb == (255, 255, 255)
            log_popup_event(
                f"[AUTO-START-DATE-COLOR] attempt={attempt} "
                f"reservation={first_values[0]} date={first_values[1]} "
                f"coord=({dx},{dy}) pointer={MANUAL_DATE_HOVER_RESET_POSITION} "
                f"detection=pixel-only rgb={date_rgb} target=(255,255,255) "
                f"matched={date_available} "
                f"next={'date-click-then-window-detection' if date_available else 'pageup-then-restart'}"
            )
            if not date_available:
                status.set(
                    f"첫 예약 날짜 흰색 미감지 RGB={date_rgb} "
                    "→ 시작 흐름 초기화 후 PageUp, 처음부터 재시도"
                )
                log_popup_event(
                    f"[AUTO-START-RECOVERY] attempt={attempt} "
                    "reason=first-date-not-white reset=start-flow"
                )
                if not safe_sleep(0.1):
                    status.set("⚠ ESC로 취소됨")
                    return
                logged_click(
                    900,
                    990,
                    action="자동 첫 날짜 흰색 미감지 복구 포커스",
                )
                if not safe_sleep(0.1):
                    status.set("⚠ ESC로 취소됨")
                    return
                if not send_pageup_to_reservation_window(
                    "auto-first-date-not-white",
                    click_page=False,
                    focused_window_only=True,
                    focus_wait_sec=0.0,
                ):
                    stop_all_automation(
                        "❌ 첫 예약 날짜 색상 확인 실패 후 예약 브라우저 PageUp 실패"
                    )
                    return
                if not safe_sleep(0.5):
                    status.set("⚠ ESC로 취소됨")
                    return
                log_popup_event(
                    f"[AUTO-START] attempt={attempt} step=first-date-color "
                    f"result=NOT_WHITE rgb={date_rgb} "
                    "date-click=skipped reset=start-flow "
                    "wait=0.1 focus-click=(15,1000) focus-wait=0.1 "
                    "pageup-wait=0.5 next=restart-from-start"
                )
                continue

            logged_date_click(
                str(first_values[1]),
                dx,
                dy,
                first_values[0],
                attempt=attempt,
            )
            log_popup_event(
                f"[AUTO-START-DATE-COLOR] attempt={attempt} "
                "result=WHITE date-click=sent next=time-window-detection"
            )
            if not safe_sleep(0.1):
                status.set("⚠ ESC로 취소됨")
                return

            time_window_ready = wait_for_time_window_ready(
                max_attempts=1,
                log_context=f"auto-start outer_attempt={attempt} phase=initial",
                use_ocr=True,
            )

            if time_window_ready:
                log_popup_event(
                    f"[AUTO-START-DATE-COLOR] attempt={attempt} "
                    "time-window=OPEN next=continue-reservation"
                )
                print(
                    f"[AUTO-START] attempt={attempt} "
                    "step=time-window result=PASS → 시간 선택 진행"
                )
                auto_start_date_clicked = True
                break

            if emergency_stop:
                status.set("⚠ ESC로 취소됨")
                return

            status.set(
                f"시간창 열림 미감지 (시도 {attempt}) → 팝업 정리 후 자동 시작 재시도"
            )
            print(
                f"[AUTO-START] attempt={attempt} step=time-window result=FAIL "
                f"post_failure_diagnostic_markers=[{get_time_marker_debug()}]"
            )
            print(f"[AUTO-START] attempt={attempt} step=popup-cleanup result=begin")
            cleanup_succeeded = cancel_time_window_and_continue()
            print(
                f"[AUTO-START] attempt={attempt} step=popup-cleanup "
                f"result={'PASS' if cleanup_succeeded else 'FAIL'}"
            )
            if not cleanup_succeeded:
                if emergency_stop:
                    return
                record_stage_outcome("time", False)
                if len(items) <= 1:
                    status.set(
                        "⚠ 시간창 정리 2회 실패 - 다음 예약 항목이 없어 시작 종료"
                    )
                    return
                skipped_id = tree.item(items[0])["values"][0]
                items = items[1:]
                status.set(
                    f"⚠ {skipped_id}번 예약창 정리 2회 실패 - 다음 예약으로 진행"
                )
                print(
                    f"[AUTO-START] cleanup_failed_after_retry=True "
                    f"skipped_id={skipped_id} next_id={tree.item(items[0])['values'][0]}"
                )
                break

            if not send_pageup_to_reservation_window("auto-time-window-retry"):
                stop_all_automation("❌ 예약 브라우저 포커스 실패 - PageUp 중단")
                return
            print("[AUTO-START] 시간창 정리 후 PageUp 전송 → 관내예약부터 재시작")
            if not safe_sleep(AUTO_START_AFTER_LIST_PAGE_UP_DELAY_SEC):
                status.set("⚠ ESC로 취소됨")
                return

            record_stage_outcome("time", False)
            status.set("시간창 감지 실패 - PageUp 후 관내예약부터 재시작합니다")
            print(
                f"[AUTO-START] attempt={attempt} step=time-window "
                "result=FAIL next=pageup-then-restart-from-start"
            )
            continue

        from_auto = False
        from_f2 = True

    # ============================
    # 시간 저장
    # ============================
    # 시작 흐름에서 날짜를 이미 눌렀으면 안정화 클릭이 날짜 선택을 방해하지 않게 생략한다.
    date_clicked_before_startup = auto_start_date_clicked or manual_start_date_clicked
    if not run_startup_strong_precheck(warmup_click=not date_clicked_before_startup):
        status.set("❌ 시작 전 환경 점검/보정 실패")
        return

    auto_calculate_times()
    save_time_settings()

    # ============================
    # 예약 실행 루프
    # ============================
    repeat_count = list_repeat_base
    print(
        "[RESERVATION-LIST-REPEAT-COUNT] "
        f"count={repeat_count} source=ui-start-value"
    )
    status.set(
        f"예약목록 반복 횟수: {repeat_count}회"
    )

    list_finished = run_reservation_items(
        items,
        repeat_count,
        date_clicked_before_startup,
        auto_start_date_clicked,
        pending_only,
        manual_start_time_window_confirmed,
    )
    if emergency_stop:
        return
    if manual_start_date_clicked and list_finished:
        if not finish_manual_reservation_list():
            return
    if not list_finished:
        return

    if (
        f2_mode_var.get() != "auto"
        and click_repeat_round < click_repeat_count
        and not emergency_stop
    ):
        click_wait_seconds = random.uniform(
            RESERVATION_START_CLICK_REPEAT_WAIT_BASE_SEC
            - RESERVATION_START_CLICK_REPEAT_WAIT_JITTER_SEC,
            RESERVATION_START_CLICK_REPEAT_WAIT_BASE_SEC
            + RESERVATION_START_CLICK_REPEAT_WAIT_JITTER_SEC,
        )
        status.set(
            f"다음 관내예약 클릭 전 대기 중... ({click_wait_seconds:.2f}초)"
        )
        print(
            "[RESERVATION-START-CLICK-REPEAT-WAIT] "
            f"round={click_repeat_round}/{click_repeat_count} "
            f"wait_sec={click_wait_seconds:.2f} "
            f"range_sec="
            f"{RESERVATION_START_CLICK_REPEAT_WAIT_BASE_SEC - RESERVATION_START_CLICK_REPEAT_WAIT_JITTER_SEC:.1f}-"
            f"{RESERVATION_START_CLICK_REPEAT_WAIT_BASE_SEC + RESERVATION_START_CLICK_REPEAT_WAIT_JITTER_SEC:.1f}"
        )
        if not safe_sleep(click_wait_seconds):
            status.set("⚠ ESC로 취소됨")
            return
        start_on_enter(
            from_auto=repeat_from_auto,
            from_f2=True,
            pending_only=False,
            click_repeat_round=click_repeat_round + 1,
            click_repeat_count=click_repeat_count,
            click_repeat_base=click_repeat_base,
            list_repeat_base=list_repeat_base,
        )
        return

    if (
        f2_mode_var.get() == "manual"
        and click_repeat_round >= click_repeat_count
        and not emergency_stop
    ):
        batch_wait_seconds = random.uniform(
            RESERVATION_START_CLICK_REPEAT_BATCH_WAIT_BASE_SEC
            - RESERVATION_START_CLICK_REPEAT_BATCH_WAIT_JITTER_SEC,
            RESERVATION_START_CLICK_REPEAT_BATCH_WAIT_BASE_SEC
            + RESERVATION_START_CLICK_REPEAT_BATCH_WAIT_JITTER_SEC,
        )
        status.set(
            "관내예약 클릭 반복 전체 완료 - 다음 단계 전 "
            f"{batch_wait_seconds:.2f}초 대기 중..."
        )
        print(
            "[RESERVATION-START-CLICK-REPEAT-WAIT] "
            f"phase=after-batch rounds={click_repeat_count} "
            f"wait_sec={batch_wait_seconds:.2f} "
            f"range_sec="
            f"{RESERVATION_START_CLICK_REPEAT_BATCH_WAIT_BASE_SEC - RESERVATION_START_CLICK_REPEAT_BATCH_WAIT_JITTER_SEC:.1f}-"
            f"{RESERVATION_START_CLICK_REPEAT_BATCH_WAIT_BASE_SEC + RESERVATION_START_CLICK_REPEAT_BATCH_WAIT_JITTER_SEC:.1f}"
        )
        if not safe_sleep(batch_wait_seconds):
            status.set("⚠ ESC로 취소됨")
            return

    status.set("전체 예약리스트 처리 종료!" if manual_start_date_clicked else "전체 예약 완료!")

    if f2_mode_var.get() == "manual" and is_auto_repeat_on() and not emergency_stop:
        repeat_seconds = get_repeat_wait_seconds()
        auto_repeat_armed = True
        next_auto_run_at = time.time() + get_randomized_interval_seconds(
            repeat_seconds, 2
        )
    elif f2_mode_var.get() == "auto" and refresh_repeat_enabled and not emergency_stop:
        repeat_seconds = get_repeat_wait_seconds()
        auto_repeat_armed = True
        next_auto_run_at = time.time() + get_randomized_interval_seconds(
            repeat_seconds, 2
        )


def finish_manual_reservation_list():
    """마지막 항목까지 처리한 수동 예약 목록을 페이지업으로 종료한다."""
    if not safe_sleep(AUTO_START_AFTER_LIST_COMPLETE_DELAY_SEC):
        return False
    if not safe_sleep(1.0):
        return False
    if not send_pageup_to_reservation_window(
        "manual-list-finished", focus_click_position=(15, 1000)
    ):
        status.set("❌ 예약 브라우저 포커스 실패 - PageUp 미전송, 반복 중단")
        return False
    print("[MANUAL-END] 예약 목록 처리 종료 - 브라우저 포커스 확인 후 PageUp 전송")
    return safe_sleep(AUTO_START_AFTER_LIST_PAGE_UP_DELAY_SEC)


def run_reservation_items(
    items,
    repeat_count,
    date_clicked_before_startup,
    auto_start_date_clicked,
    pending_only,
    manual_start_time_window_confirmed: Union[bool, str] = False,
):
    start_run_summary(f"run_reservation_items:repeat={repeat_count},pending={int(bool(pending_only))}")
    wait_before_next_manual_reservation = False
    skip_completed = pending_only or f2_mode_var.get() == "manual"
    manual_restart_requested = False
    for round_idx in range(repeat_count):
        round_ended_after_esc = False
        prepared_manual_item = (
            items[0] if items and date_clicked_before_startup and round_idx == 0 else None
        )
        prepared_manual_time_window = manual_start_time_window_confirmed
        index_cursor = 0
        while index_cursor < len(items):
            index = index_cursor
            item = items[index]
            index_cursor += 1

            if emergency_stop:
                status.set("⚠ ESC로 취소됨")
                print_run_summary_once("run_reservation_items_end")
                return
            if skip_completed and "done" in tree.item(item)["tags"]:
                continue

            if wait_before_next_manual_reservation and f2_mode_var.get() == "manual":
                wait_seconds = random.uniform(
                    MANUAL_RESERVATION_WAIT_BASE_SEC - MANUAL_RESERVATION_WAIT_JITTER_SEC,
                    MANUAL_RESERVATION_WAIT_BASE_SEC + MANUAL_RESERVATION_WAIT_JITTER_SEC,
                )
                status.set(f"다음 예약 전 무작위 대기 중... ({wait_seconds:.2f}초)")
                print(f"[MANUAL-NEXT-RESERVATION] 무작위 대기 {wait_seconds:.2f}초")
                if not safe_sleep(wait_seconds):
                    status.set("⚠ ESC로 취소됨")
                    print_run_summary_once("run_reservation_items_end")
                    return
            wait_before_next_manual_reservation = False

            if f2_mode_var.get() == "manual":
                popup_result = (
                    "CLEARED" if manual_restart_requested else clear_manual_start_popup()
                )
                manual_restart_requested = False
                if popup_result == "STOP":
                    status.set("❌ 예약 전 팝업 처리 실패 또는 취소 - 수동 예약 중단")
                    print_run_summary_once("run_reservation_items_end")
                    return
                if popup_result == "RESTART_ALL":
                    items = get_manual_pending_items()
                    if not items:
                        status.set("예약리스트가 비어 있어 재시작할 수 없습니다")
                        print_run_summary_once("run_reservation_items_end")
                        return
                    log_popup_event(
                        f"[MANUAL-POPUP-RESTART-ALL] next_id="
                        f"{tree.item(items[0])['values'][0]} skip_done=True"
                    )
                    items, manual_start_result = run_manual_start_with_restart(items)
                    if manual_start_result is None:
                        print_run_summary_once("run_reservation_items_end")
                        return
                    date_prepared, prepared_manual_time_window = manual_start_result
                    prepared_manual_item = items[0] if date_prepared else None
                    skip_completed = True
                    index_cursor = 0
                    continue
                if popup_result == "CLEARED":
                    items = [
                        candidate for candidate in get_tree_items_sorted_by_id()
                        if "done" not in tree.item(candidate)["tags"]
                    ]
                    if not items:
                        print_run_summary_once("run_reservation_items_end")
                        return True
                    log_popup_event(
                        f"[MANUAL-LIST-RESTART] popup=cleared "
                        f"next_id={tree.item(items[0])['values'][0]} skip_done=True"
                    )
                    items, manual_start_result = run_manual_start_with_restart(items)
                    if manual_start_result is None:
                        print_run_summary_once("run_reservation_items_end")
                        return
                    date_prepared, prepared_manual_time_window = manual_start_result
                    prepared_manual_item = items[0] if date_prepared else None
                    skip_completed = True
                    index_cursor = 0
                    continue

            values = tree.item(item)["values"]

            res = {
                "id": values[0],
                "date": values[1],
                "time": values[2],
                "court": int(values[3]),
                "people": int(values[4]),
            }

            status.set(
                f"[{round_idx + 1}/{repeat_count}] {res['id']}번 예약 시작 ({res['date']} {res['time']})"
            )

            date_already_clicked = (
                date_clicked_before_startup and round_idx == 0 and index == 0
            )
            manual_time_window_confirmed = False
            if f2_mode_var.get() == "manual":
                date_already_clicked = item == prepared_manual_item
                manual_time_window_confirmed = (
                    date_already_clicked and prepared_manual_time_window
                )
                prepared_manual_item = None
            if f2_mode_var.get() == "manual" and not date_already_clicked:
                manual_time_window_confirmed = click_manual_date_with_retry(
                    res["date"], res["id"]
                )
                if manual_time_window_confirmed is None:
                    print_run_summary_once("run_reservation_items_end")
                    return
                if manual_time_window_confirmed == "RESTART_ALL":
                    items = get_manual_pending_items()
                    if not items:
                        status.set("예약리스트가 비어 있어 재시작할 수 없습니다")
                        print_run_summary_once("run_reservation_items_end")
                        return
                    log_popup_event(
                        f"[MANUAL-POPUP-RESTART-ALL] next_id="
                        f"{tree.item(items[0])['values'][0]} skip_done=True"
                    )
                    items, manual_start_result = run_manual_start_with_restart(items)
                    if manual_start_result is None:
                        print_run_summary_once("run_reservation_items_end")
                        return
                    date_prepared, prepared_manual_time_window = manual_start_result
                    prepared_manual_item = items[0] if date_prepared else None
                    skip_completed = True
                    index_cursor = 0
                    continue
                if manual_time_window_confirmed == "RESTART":
                    manual_restart_requested = True
                    index_cursor = 0
                    skip_completed = True
                    continue
            if (
                f2_mode_var.get() == "manual"
                and manual_time_window_confirmed == "SKIP_DATE"
            ):
                continue
            if (
                f2_mode_var.get() != "manual"
                and calendar_click_mode.get() == "auto"
                and not date_already_clicked
            ):
                date_click_result = page_down_and_fix(
                    res["date"],
                    res["id"],
                )
                if date_click_result is False:
                    continue
                if date_click_result is None:
                    print_run_summary_once("run_reservation_items_end")
                    return

            time_window_confirmed = (
                manual_time_window_confirmed
                or (
                    auto_start_date_clicked
                    and round_idx == 0
                    and index == 0
                )
            )
            if time_window_confirmed:
                started_at = time.monotonic()
                try:
                    result = run_reservation(
                        res, time_window_confirmed=True,
                        monitor_manual_stall=f2_mode_var.get() == "manual",
                    )
                except Exception:
                    record_run_attempt("EXCEPTION", time.monotonic() - started_at, had_exception=True)
                    print_run_summary_once("run_reservation_items_exception")
                    raise
            else:
                started_at = time.monotonic()
                try:
                    result = run_reservation(
                        res, monitor_manual_stall=f2_mode_var.get() == "manual"
                    )
                except Exception:
                    record_run_attempt("EXCEPTION", time.monotonic() - started_at, had_exception=True)
                    print_run_summary_once("run_reservation_items_exception")
                    raise
            record_run_attempt(result, time.monotonic() - started_at)
            if result == "MANUAL_STALLED" and f2_mode_var.get() == "manual":
                if not recover_manual_stall("reservation"):
                    print_run_summary_once("run_reservation_items_end")
                    return
                items = get_manual_pending_items()
                manual_restart_requested = True
                prepared_manual_item = None
                skip_completed = True
                index_cursor = 0
                continue
            if result == "MANUAL_LIST_FINISHED":
                print_run_summary_once("run_reservation_items_end")
                return True
            round_ended_after_esc = result == NEXT_RESERVATION_AFTER_ESC

            if result in ("NEXT_RESERVATION", NEXT_RESERVATION_AFTER_ESC):
                if result == "NEXT_RESERVATION" and index < len(items) - 1:
                    if not reset_after_reservation():
                        if emergency_stop:
                            print_run_summary_once("run_reservation_items_end")
                            return
                        status.set("⚠ 예약창 정리 재시도까지 실패 - 다음 예약으로 진행")
                        print(
                            f"[NEXT-RESERVATION] id={res['id']} "
                            "cleanup_failed_after_retry=True next=continue"
                        )
                elif (
                    result == NEXT_RESERVATION_AFTER_ESC
                    and index < len(items) - 1
                    and not wait_for_next_reservation_transition()
                ):
                    status.set("⚠ ESC로 취소됨")
                    print_run_summary_once("run_reservation_items_end")
                    return
                wait_before_next_manual_reservation = True
                continue

            if result == "STOP":
                if (
                    f2_mode_var.get() == "manual"
                    and index == len(items) - 1
                    and not emergency_stop
                ):
                    print_run_summary_once("run_reservation_items_end")
                    return True
                print_run_summary_once("run_reservation_items_end")
                return

            tree.item(item, tags=("done",))

            if index < len(items) - 1:
                if not reset_after_reservation():
                    if emergency_stop:
                        print_run_summary_once("run_reservation_items_end")
                        return
                    status.set("⚠ 예약창 정리 재시도까지 실패 - 다음 예약으로 진행")
                    print(
                        f"[NEXT-RESERVATION] id={res['id']} "
                        "cleanup_failed_after_retry=True next=continue"
                    )
            wait_before_next_manual_reservation = True

        if (
            round_idx < repeat_count - 1
            and not emergency_stop
            and not round_ended_after_esc
        ):
            if not reset_after_reservation():
                if emergency_stop:
                    print_run_summary_once("run_reservation_items_end")
                    return
                status.set("⚠ 예약창 정리 재시도까지 실패 - 다음 반복으로 진행")
                print(
                    f"[NEXT-RESERVATION] round={round_idx + 1} "
                    "cleanup_failed_after_retry=True next=continue-round"
                )
            wait_before_next_manual_reservation = False

    print_run_summary_once("run_reservation_items_end")
    return True


# ============================
# CRUD + UI + 메인 루프
# ============================
reservations = []
SUMMER_TIME_OPTIONS = ["06:00", "08:00", "10:00", "12:00", "14:00", "16:00", "18:00", "20:00"]
WINTER_TIME_OPTIONS = ["07:00", "09:00", "11:00", "13:00", "15:00", "17:00", "19:00"]


def get_seasonal_time_options(reservation_date):
    if reservation_date.month in (12, 1, 2):
        return "동절기", WINTER_TIME_OPTIONS
    return "하절기", SUMMER_TIME_OPTIONS


active_time_season = None
saved_time_selection = []

def get_selected_dates_from_ui():
    indices = date_listbox.curselection()
    if indices:
        return [date_listbox.get(i) for i in indices]
    return []

def get_selected_times_from_ui():
    indices = time_listbox.curselection()
    if indices:
        return [time_listbox.get(i) for i in indices]
    return []

def refresh_date_listbox_height(min_rows=7, max_rows=31):
    rows = date_listbox.size()
    rows = max(min_rows, min(max_rows, rows))
    date_listbox.config(height=rows)

def refresh_time_listbox_height(min_rows=8, max_rows=24):
    rows = time_listbox.size()
    rows = max(min_rows, min(max_rows, rows))
    time_listbox.config(height=rows)


def refresh_seasonal_time_options(event=None):
    global active_time_season, saved_time_selection
    dates = get_selected_dates_from_ui()
    seasons = {
        get_seasonal_time_options(datetime.date.fromisoformat(d))[0]
        for d in dates
    }
    if len(seasons) != 1:
        time_listbox.delete(0, tk.END)
        active_time_season = None
        refresh_time_listbox_height()
        if seasons:
            season_label_var.set("예약 조건 설정 - 계절별로 날짜를 나누어 선택하세요")
            status.set("하절기와 동절기 날짜는 나누어 선택하세요")
        else:
            season_label_var.set("예약 조건 설정 - 예약 날짜를 선택하세요")
        return

    season = seasons.pop()
    if season != active_time_season:
        previous_season = active_time_season
        options = WINTER_TIME_OPTIONS if season == "동절기" else SUMMER_TIME_OPTIONS
        time_listbox.delete(0, tk.END)
        for index, option in enumerate(options):
            time_listbox.insert(tk.END, option)
            if previous_season is None and option in saved_time_selection:
                time_listbox.selection_set(index)
        saved_time_selection = []
        refresh_time_listbox_height()
        active_time_season = season
    month_range = "12~2월" if season == "동절기" else "3~11월"
    season_label_var.set(f"예약 조건 설정 - {season} ({month_range}, 선택 날짜 기준)")


def is_valid_reservation_time(reservation_date, reservation_time):
    _, options = get_seasonal_time_options(datetime.date.fromisoformat(reservation_date))
    return reservation_time in options


def add_date_to_list(date_text):
    if not date_text:
        return
    existing = [date_listbox.get(i) for i in range(date_listbox.size())]
    if date_text in existing:
        return
    existing.append(date_text)
    existing.sort()
    date_listbox.delete(0, tk.END)
    for d in existing:
        date_listbox.insert(tk.END, d)
    refresh_date_listbox_height()
    refresh_seasonal_time_options()

def remove_selected_dates():
    indices = list(date_listbox.curselection())
    if not indices:
        status.set("날짜 리스트에서 제거할 항목을 선택하세요")
        return
    for i in reversed(indices):
        date_listbox.delete(i)
    refresh_date_listbox_height()
    refresh_seasonal_time_options()
    status.set("선택한 날짜를 제거했습니다")

def clear_date_list():
    date_listbox.delete(0, tk.END)
    refresh_date_listbox_height()
    refresh_seasonal_time_options()
    status.set("날짜 리스트를 초기화했습니다")

def clear_date_selection():
    date_listbox.selection_clear(0, tk.END)
    refresh_seasonal_time_options()
    status.set("날짜 선택을 해제했습니다")

def fill_date_list(start_date=None, days=20):
    if start_date is None:
        start_date = datetime.date.today()
    date_listbox.delete(0, tk.END)
    for i in range(days):
        d = start_date + datetime.timedelta(days=i)
        date_listbox.insert(tk.END, d.strftime("%Y-%m-%d"))
    refresh_date_listbox_height()
    refresh_seasonal_time_options()

def fill_date_list_until_day(total_days=17):
    # 당일을 1일로 계산해서 total_days 만큼만 표시
    today = datetime.date.today()
    date_listbox.delete(0, tk.END)
    for i in range(total_days):
        d = today + datetime.timedelta(days=i)
        date_listbox.insert(tk.END, d.strftime("%Y-%m-%d"))
    refresh_date_listbox_height()
    refresh_seasonal_time_options()

def select_date_by_rule(rule):
    date_listbox.selection_clear(0, tk.END)
    for i in range(date_listbox.size()):
        d = date_listbox.get(i)
        dt = datetime.datetime.strptime(d, "%Y-%m-%d").date()
        wd = dt.weekday()  # Mon=0 ... Sun=6

        ok = False
        if rule == "all":
            ok = True
        elif rule == "weekday":
            ok = wd <= 4
        elif rule == "weekend":
            ok = wd >= 5
        elif rule == "wf":
            ok = wd in (2, 4)

        if ok:
            date_listbox.selection_set(i)
    refresh_seasonal_time_options()

def set_next_month_dates(days=8):
    today = datetime.date.today()
    next_month_first = (today.replace(day=1) + datetime.timedelta(days=32)).replace(day=1)
    fill_date_list(next_month_first, days=days)
    select_date_by_rule("all")
    status.set("다음달 날짜 목록으로 변경됨")

def select_time_by_rule(rule):
    time_listbox.selection_clear(0, tk.END)
    for i in range(time_listbox.size()):
        t = time_listbox.get(i)
        hour = int(t.split(":")[0])

        ok = False
        if rule == "all":
            ok = True
        elif rule == "morning":
            ok = hour < 12
        elif rule == "afternoon":
            ok = 12 <= hour < 18
        elif rule == "night":
            ok = hour >= 18
        elif rule == "10to16":
            ok = 10 <= hour <= 16

        if ok:
            time_listbox.selection_set(i)

def add_reservation():
    global next_auto_run_at, added_cooldown_until, auto_repeat_armed
    dates = get_selected_dates_from_ui()
    times = get_selected_times_from_ui()
    # 코트/인원을 선택하지 않으면 "전체"와 동일하게 모든 값을 대상으로 한다.
    courts = [court_var.get()] if court_var.get() else list(court_cb["values"])
    peoples = [people_var.get()] if people_var.get() else list(people_cb["values"])

    if len({get_seasonal_time_options(datetime.date.fromisoformat(d))[0] for d in dates}) > 1:
        status.set("하절기와 동절기 날짜는 나누어 선택하세요")
        return
    if not (dates and times and courts and peoples):
        status.set("날짜/시간/코트/인원을 모두 선택하세요")
        return
    if any(not is_valid_reservation_time(d, t) for d in dates for t in times):
        status.set("선택한 날짜에 맞는 계절별 예약 시간을 선택하세요")
        return

    next_id = len(tree.get_children()) + 1
    added_count = 0

    for d in dates:
        for t in times:
            for c in courts:
                for p in peoples:
                    tree.insert("", "end", values=(next_id, d, t, c, p))
                    reservations.append({
                        "id": next_id,
                        "date": d,
                        "time": t,
                        "court": int(c),
                        "people": int(p),
                    })
                    next_id += 1
                    added_count += 1

    if f2_mode_var.get() == "manual" and is_auto_repeat_on():
        repeat_seconds = get_randomized_interval_seconds(
            get_repeat_wait_seconds(), 2
        )
        added_cooldown_until = time.time() + repeat_seconds
        next_auto_run_at = added_cooldown_until
        auto_repeat_armed = True

    if f2_mode_var.get() == "manual" and is_auto_repeat_on():
        status.set(f"예약 {added_count}건 추가됨 - {repeat_seconds}초 후 미완료 예약 실행")
    else:
        status.set(f"예약 {added_count}건 추가됨")

def modify_reservation():
    selected = tree.selection()
    if not selected:
        status.set("수정할 예약을 선택하세요")
        return

    item = selected[0]
    values = tree.item(item)["values"]

    date_sel = get_selected_dates_from_ui()
    time_sel = get_selected_times_from_ui()
    if len({get_seasonal_time_options(datetime.date.fromisoformat(d))[0] for d in date_sel}) > 1:
        status.set("하절기와 동절기 날짜는 나누어 선택하세요")
        return
    d = date_sel[0] if date_sel else values[1]
    t = time_sel[0] if time_sel else values[2]
    c = court_var.get()
    p = people_var.get()

    if not (d and t and c and p):
        status.set("날짜/시간/코트/인원을 모두 선택하세요")
        return
    if not is_valid_reservation_time(d, t):
        status.set("선택한 날짜에 맞는 계절별 예약 시간을 선택하세요")
        return

    tree.item(item, values=(values[0], d, t, c, p))

    for r in reservations:
        if r["id"] == values[0]:
            r["date"] = d
            r["time"] = t
            r["court"] = int(c)
            r["people"] = int(p)

    status.set(f"예약 {values[0]}번 수정 완료")

def delete_reservation():
    selected = tree.selection()
    if not selected:
        status.set("삭제할 예약을 선택하세요")
        return

    # 선택된 모든 예약의 ID를 수집
    del_ids = []
    for item in selected:
        values = tree.item(item)["values"]
        del_ids.append(values[0])

    # 선택된 예약들을 삭제
    global reservations
    reservations = [r for r in reservations if r["id"] not in del_ids]

    # ID 재정렬
    for idx, r in enumerate(reservations, start=1):
        r["id"] = idx

    # 트리 뷰 초기화 후 재구성
    for row in tree.get_children():
        tree.delete(row)

    for r in reservations:
        tree.insert("", "end", values=(r["id"], r["date"], r["time"], r["court"], r["people"]))

    deleted_count = len(del_ids)
    status.set(f"예약 {deleted_count}건 삭제 완료")

def delete_all_reservations():
    items = tree.get_children()
    if not items:
        status.set("삭제할 예약이 없습니다")
        return

    tree.delete(*items)
    reservations.clear()
    status.set(f"예약 전체 {len(items)}건 삭제 완료")

def open_calendar():
    cal_win = tk.Toplevel(root)
    cal_win.title("날짜 선택")
    cal = Calendar(cal_win, selectmode='day', date_pattern="yyyy-mm-dd")
    cal.pack(padx=10, pady=10)

    def select_date(event=None):
        date_var.set(cal.get_date())
        add_date_to_list(cal.get_date())
        cal_win.destroy()
        root.after(100, lambda: root.focus_force())

    cal.bind("<<CalendarSelected>>", select_date)

    ttk.Button(cal_win, text="날짜 추가", command=select_date).pack(pady=5)

# ============================
# UI
# ============================
ensure_admin()
root = tk.Tk()
root.title("도시공사 예약 자동화 — 초고속 최종 버전")

root.rowconfigure(0, weight=1)
root.columnconfigure(0, weight=1)
ui_canvas = tk.Canvas(root, highlightthickness=0)
ui_y_scroll = ttk.Scrollbar(root, orient="vertical", command=ui_canvas.yview)
ui_x_scroll = ttk.Scrollbar(root, orient="horizontal", command=ui_canvas.xview)
ui_canvas.configure(yscrollcommand=ui_y_scroll.set, xscrollcommand=ui_x_scroll.set)
ui_canvas.grid(row=0, column=0, sticky="nsew")
ui_y_scroll.grid(row=0, column=1, sticky="ns")
ui_x_scroll.grid(row=1, column=0, sticky="ew")
ui_content = ttk.Frame(ui_canvas)
ui_content_window = ui_canvas.create_window((0, 0), window=ui_content, anchor="nw")


def update_ui_scroll_region(event=None):
    ui_canvas.itemconfigure(
        ui_content_window, width=max(ui_content.winfo_reqwidth(), ui_canvas.winfo_width())
    )
    ui_canvas.configure(scrollregion=ui_canvas.bbox("all"))


def scroll_main_ui(event):
    if event.widget.winfo_toplevel() != root:
        return
    if event.widget.winfo_class() in ("Listbox", "Treeview", "Text", "TCombobox", "Spinbox", "TSpinbox"):
        return
    if not event.delta:
        return
    steps = -int(event.delta / 120) if abs(event.delta) >= 120 else (-1 if event.delta > 0 else 1)
    if event.state & 0x0001:
        ui_canvas.xview_scroll(steps, "units")
    else:
        ui_canvas.yview_scroll(steps, "units")
    return "break"


ui_content.bind("<Configure>", update_ui_scroll_region)
ui_canvas.bind("<Configure>", update_ui_scroll_region)
root.bind("<MouseWheel>", scroll_main_ui, add="+")

combo_style = ttk.Style(root)
if "clam" in combo_style.theme_names():
    combo_style.theme_use("clam")
combo_style.configure("Court.TCombobox", padding=2)
combo_style.map(
    "Court.TCombobox",
    fieldbackground=[("readonly", "#E3F2FD")],
    selectbackground=[("readonly", "#BBDEFB")],
    selectforeground=[("readonly", "#000000")],
)
combo_style.configure("People.TCombobox", padding=2)
combo_style.map(
    "People.TCombobox",
    fieldbackground=[("readonly", "#E8F5E9")],
    selectbackground=[("readonly", "#C8E6C9")],
    selectforeground=[("readonly", "#000000")],
)

def place_window_top_right(margin_x=12, margin_y=10):
    # 위젯 배치 후 실제 창 크기를 기준으로 우상단 위치를 계산한다.
    root.update_idletasks()
    win_w = min(ui_content.winfo_reqwidth() + ui_y_scroll.winfo_reqwidth(), root.winfo_screenwidth() - 40)
    win_h = min(ui_content.winfo_reqheight() + ui_x_scroll.winfo_reqheight(), root.winfo_screenheight() - 100)
    scr_w = root.winfo_screenwidth()
    x = max(0, scr_w - win_w - margin_x)
    y = max(0, margin_y)
    root.geometry(f"{win_w}x{win_h}+{x}+{y}")


def format_points(points):
    return ", ".join(f"({x},{y})" for x, y in points)


def build_process_coordinate_summary_text():
    lines = []
    lines.append("[도시공사 예약 자동화 - 전체공정 좌표 정리]")
    lines.append("UI 이동: 오른쪽/아래 스크롤바, 마우스 휠(세로), Shift+휠(가로). 목록 위에서는 목록 자체 스크롤.")
    lines.append("")
    lines.append("1) 공통/초기")
    lines.append(f"- 브라우저 포커스 클릭 좌표: ({click_x_var.get()},{click_y_var.get()})")
    lines.append(f"- 브라우저 탭/타이틀바 클릭 좌표: (807,248)")
    lines.append(f"- 새로고침 포커스 좌표: ({REFRESH_FOCUS_X},{REFRESH_FOCUS_Y})")
    lines.append(f"- F5 전 대기: {REFRESH_PRE_F5_DELAY_SEC:.2f}초")
    lines.append("")
    lines.append("2) 달력 단계")
    lines.append(f"- 날짜 좌표: 일~토 X={CALENDAR_COLUMN_X}")
    for weeks in (4, 5, 6):
        ys = tuple(CALENDAR_LAST_ROW_Y - (weeks - 1 - row) * CALENDAR_ROW_STEP_Y for row in range(weeks))
        lines.append(f"- {weeks}주 달력 Y={ys} (예약 연·월 기준 자동 계산)")
    lines.append("- 날짜 클릭 전 OCR로 확인한 달력 연·월과 예약 연·월이 일치해야 함.")
    lines.append("- 자동 시작 첫 날짜: 흰색 미감지 시 날짜를 클릭하지 않고 시작 흐름을 재시도.")
    lines.append("- 자동 예약목록 날짜: 흰색 미감지 시 날짜를 클릭하지 않고 다음 항목으로 진행.")
    lines.append("")
    lines.append("3) 시간 단계")
    lines.append(f"- 시간창 열림 마커: {format_points(TIME_WINDOW_MARKERS)}")
    lines.append(f"- 시간창 열림 대기: {TIME_WINDOW_OPEN_TIMEOUT_SEC:.2f}초")
    lines.append(f"- 시간창 닫힘 대기: {TIME_WINDOW_CLOSE_TIMEOUT_SEC:.2f}초")
    lines.append(
        f"- 창 열림 감지: 마커 {WINDOW_OPEN_RETRY_DELAY_SEC:.2f}초 간격 "
        f"시간창 최대 {WINDOW_OPEN_MARKER_MAX_WAIT_SEC:.2f}초(다른 창은 각 열림 대기값), 이후 OCR 1회, "
        f"실패 시 마커 {WINDOW_LATE_OPEN_GRACE_SEC:.2f}초 추가 확인"
    )
    lines.append(f"- 시간 검색 영역: {TIME_SLOT_OCR_REGION} (왼쪽, 위, 너비, 높이), Windows OCR로 입력 시간 검색")
    lines.append("- 시간 OCR: 일치하는 시간 하나와 버튼 배경색을 확인; 파랑=시간 선택, 회색 RGB(204,204,204)=취소")
    lines.append("- 시간 미인식, 중복, 배경색 또는 버튼 행 미확인: 시간 클릭 없이 ESC/X 정리 후 다음 예약")
    lines.append("- 기본 시간칸 회색: (410,810) 취소 후 다음 예약 진행")
    lines.append("- 하절기 추석 백업 시간칸 회색: (410,760) 취소 후 다음 예약 진행")
    lines.append("- 회색 취소 클릭 실패/닫힘 미확인: ESC/X 정리 후 다음 예약 진행")
    lines.append("- 시간칸 클릭 조건: 클릭 좌표의 예약 가능 RGB 색상 2회 확인; 클릭 뒤 선택 색상 RGB(207,10,103) 확인")
    lines.append("- 다음단계 버튼: 기본 (520,810), 하절기 추석 백업 (520,760)")
    lines.append("")
    lines.append("4) 코트 단계")
    lines.append(f"- 코트창 열림 마커: {format_points(COURT_WINDOW_MARKERS)}")
    lines.append(f"- 코트창 열림 대기: {COURT_WINDOW_OPEN_TIMEOUT_SEC:.2f}초")
    lines.append(f"- 코트창 닫힘 대기: {COURT_WINDOW_CLOSE_TIMEOUT_SEC:.2f}초")
    lines.append("- 다음단계 버튼: (532,856)")
    lines.append("- 코트 좌표:")
    for num in sorted(court_positions.keys()):
        x, y = court_positions[num]
        lines.append(f"  {num}번: ({x},{y})")
    lines.append("")
    lines.append("5) 이용유형 단계")
    lines.append(f"- 이용유형창 열림 마커: {format_points(USAGE_WINDOW_MARKERS)}")
    lines.append(f"- 이용유형 선택 확인 마커: {format_points(USAGE_TYPE_SELECTED_MARKERS)}")
    lines.append(f"- 이용유형창 열림 대기: {USAGE_WINDOW_OPEN_TIMEOUT_SEC:.2f}초")
    lines.append(f"- 이용유형창 닫힘 대기: {USAGE_WINDOW_CLOSE_TIMEOUT_SEC:.2f}초")
    lines.append("- 이용유형 선택 클릭: (529,545)")
    lines.append("- 다음단계 버튼: (530,820)")
    lines.append("")
    lines.append("6) 인원 단계")
    lines.append(f"- 인원창 열림 마커: {format_points(PEOPLE_WINDOW_MARKERS)}")
    lines.append(f"- 인원창 열림 대기: {PEOPLE_WINDOW_OPEN_TIMEOUT_SEC:.2f}초")
    lines.append(f"- 인원창 닫힘 대기: {PEOPLE_NEXT_STEP_MARKER_TIMEOUT_SEC:.2f}초")
    lines.append("- 입력칸 클릭: (453,520)")
    lines.append("- 다음단계 버튼: (530,1003) [엔터 기록]")
    lines.append("")
    lines.append("7) 결제 단계")
    lines.append(f"- 결제창 열림 마커: {format_points(PAYMENT_WINDOW_MARKERS)}")
    lines.append(f"- 결제창 열림 대기: {PAYMENT_WINDOW_OPEN_TIMEOUT_SEC:.2f}초")
    lines.append(f"- 결제창 닫힘 대기: {PAYMENT_WINDOW_CLOSE_TIMEOUT_SEC:.2f}초")
    lines.append("- 옵션 클릭(약관 동의): (263,567)")
    lines.append("- 옵션 클릭(신용카드): (311,745)")
    lines.append("- 결제 버튼: (530,895)")
    lines.append("- 대기 모드 닫기(X): (682,125)")
    lines.append("- 완료 후 포커스 복귀: (807,247)")
    lines.append(f"- 이미예약 팝업 확인 버튼(수동/자동 공통): {ALREADY_RESERVED_POPUP_POSITION}, RGB={ALREADY_RESERVED_POPUP_COLOR} 감지")
    lines.append("")
    lines.append("ESC: 짧게 전체 일시정지/재개, 0.5초 이상 전체 취소")
    lines.append("")
    lines.append("8) 자동(F2) 보조 좌표")
    lines.append(f"- 수동 시작/반복: 첫 클릭 전후 {MANUAL_ERROR_POPUP_POSITION}의 RGB={MANUAL_ERROR_POPUP_COLOR} 감지 → 0.1초 대기 → 같은 좌표 클릭 → 0.1초 → 재클릭 → 0.1초")
    lines.append(f"- 수동 파란색 팝업: {MANUAL_ERROR_POPUP_POSITION} RGB={AUTO_START_RETRY_BLUE_COLOR} 감지 시 현재 예약 중단 → 1초 → 같은 좌표 클릭 → 1초 → 재감지 → 1초 → 색상이 남아 있으면 재클릭 후 1초 → (15,1000) 클릭·1초·PageUp·1초를 두 번 실행 → 완료 표시 유지 후 미완료 예약을 번호 오름차순으로 재시작. 로딩 타임아웃 복구와 별도")
    lines.append(f"- 수동 예약 목록: 성공/예약 불가 처리 후 다음 예약 전 {MANUAL_RESERVATION_WAIT_BASE_SEC:.1f}초 ± {MANUAL_RESERVATION_WAIT_JITTER_SEC:.1f}초 무작위 추가 대기 (기존 유지)")
    lines.append(f"- 예약목록 반복: 관내예약 클릭 회차마다 UI에 설정한 {list_repeat_count_var.get()}회 그대로 반복 (목록 간 별도 대기 없음)")
    lines.append(f"- 수동모드 관내예약 클릭 반복: 기준 {reservation_click_repeat_count_var.get()}회 ± {RESERVATION_START_CLICK_REPEAT_COUNT_JITTER}회 무작위 반복 (최소 1회). 클릭 회차 사이 {RESERVATION_START_CLICK_REPEAT_WAIT_BASE_SEC:.1f}초 ± {RESERVATION_START_CLICK_REPEAT_WAIT_JITTER_SEC:.1f}초 대기, 전체 반복 완료 후 {RESERVATION_START_CLICK_REPEAT_BATCH_WAIT_BASE_SEC:.1f}초 ± {RESERVATION_START_CLICK_REPEAT_BATCH_WAIT_JITTER_SEC:.1f}초 대기. 자동모드에서는 관내예약 클릭 반복 횟수를 적용하지 않고 예약리스트 반복횟수만 적용")
    lines.append(f"- 수동 오류창 검사는 마우스 이동 없이 수행, 마우스 오버 색상 {MANUAL_ERROR_POPUP_HOVER_COLOR}도 감지/닫힘 확인에 포함")
    lines.append("- 수동 팝업 검사 로그: MANUAL-POPUP-CHECK에 좌표/실제 RGB/기준색/matched 기록, 미감지 시 MANUAL-START 후 첫 클릭 진행")
    lines.append(f"- 팝업 별도 로그: {POPUP_LOG_DIR}의 popup_YYYYMMDD.log에 UTF-8로 누적 저장. 복구 후 재시작 클릭 완료 시 최근 2분·최대 300건의 시작 흐름/실패 원인과 복구 기록을 함께 저장. 달력 OCR 문자열·소요시간, 클릭/PageUp 전후 창 제목·클래스·PID·핸들, 파란색 재감지 RGB·대기시간 기록. 복구 실패는 파일에 저장하지 않음.")
    lines.append("- 진단 스크린샷: 최근 3시간 보관. 실행 시 및 실행 중 10분마다 진단 폴더의 프로그램 생성 PNG만 수정시각 기준으로 정리 (로그/기타 파일/하위 폴더 제외).")
    lines.append(f"- 수동 정체 복구: 달력 연·월 확인 실패 또는 로딩 제한시간 초과가 같은 단계에서 {MANUAL_STALL_FAILURE_LIMIT}회 연속 발생하거나 예약 내부 단계가 진행 없이 {MANUAL_STALL_FAILURE_LIMIT}회 반복되면 완료 표시 유지 → {MANUAL_STALL_BEFORE_PAGE_UP_DELAY_SEC:.1f}초 대기 → PageUp → {MANUAL_START_RETRY_AFTER_PAGE_UP_DELAY_SEC:.1f}초 대기 → PageUp → {MANUAL_START_RETRY_AFTER_PAGE_UP_DELAY_SEC:.1f}초 대기 → 미완료 예약을 번호 오름차순으로 재시작. 정상적인 다음 예약 이동은 정체로 세지 않음.")
    lines.append(f"- 수동 개발도구 팝업: (579,705), RGB=(240,248,255) 감지 → {MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC:.1f}초 대기 → 현재 예약 작업 중단 및 {MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC:.1f}초 대기 → 팝업 클릭 → {MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC:.1f}초 대기 → 팝업 좌표 재감지 후 {MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC:.1f}초 대기 → 감지 시에만 팝업 재클릭 후 {MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC:.1f}초 대기 → (15,1000) 클릭 후 {MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC:.1f}초 대기 → PageUp 후 {MANUAL_DEV_POPUP_RECOVERY_DELAY_SEC:.1f}초 대기 → 완료 표시 유지 후 미완료 예약을 번호 오름차순으로 재실행")
    lines.append("- 수동 예약 항목 시작 전 및 날짜 클릭 직전(첫 날짜/재클릭 포함) 팝업 검사: 모든 팝업 복구 후 완료 항목의 연두색 표시 유지, 미완료 항목만 번호 오름차순으로 재시작. 다음 반복 회차에도 완료 항목 제외.")
    lines.append("- 수동 날짜 클릭: 마우스를 달력 밖 (15,1000)으로 이동(클릭 없음) 후 0.1초 대기해 강조색 해제. 날짜 좌표는 마우스 이동 없이 픽셀만 감지하며 RGB=(255,255,255) 정확히 일치할 때 클릭. 미일치 시 시간창 확인·예약 실행·완료 표시 없이 다음 예약으로 진행. 첫 날짜와 재클릭에도 동일 적용.")
    lines.append(f"- 수동 시작 전 팝업: 닫힘을 최대 {MANUAL_START_POPUP_CLOSE_TIMEOUT_SEC:.1f}초 확인, 미확인 시 첫 클릭 없이 해당 실행 중단")
    lines.append("- 자동 실행 준비 클릭: (235,325) [엔터 기록]")
    lines.append(f"- 자동 실행 로딩 확인: 클릭 직후 ({AUTO_START_LOADING_CHECK_X},{AUTO_START_LOADING_CHECK_Y}) RGB={AUTO_START_LOADING_COLOR} 허용오차 ±{AUTO_START_LOADING_COLOR_TOL} 적용, 출현 후 사라지면 즉시 완료, 대기 간격 {AUTO_START_LOADING_POLL_SEC:.3f}초, 시작/완료 합산 제한 {AUTO_START_LOADING_TIMEOUT_SEC:.1f}초, 미감지 시 재클릭하지 않고 달력 목표 월 확인으로 계속 진행")
    lines.append(f"- 자동 실행 로딩 완료 후 대기: {AUTO_START_AFTER_LOADING_DELAY_SEC:.1f}초")
    lines.append("- 자동 실행 다음달 클릭: (682,675)")
    lines.append("- 준비 색상 검사 좌표: (427,739)")
    lines.append("")
    lines.append("9) 색상 기준")
    lines.append(f"- 예약 가능(TARGET_COLOR): {TARGET_COLOR}")
    lines.append(f"- 선택 완료(SELECTED_COLOR): {SELECTED_COLOR}")
    lines.append(f"- 창 열림(WINDOW_OPEN_COLOR): {WINDOW_OPEN_COLOR}")
    return "\n".join(lines)


def show_process_coordinate_window():
    existing = getattr(show_process_coordinate_window, "window", None)
    if existing is not None and existing.winfo_exists():
        existing.lift()
        existing.focus_force()
        text_widget = getattr(show_process_coordinate_window, "text_widget", None)
        if text_widget is not None and text_widget.winfo_exists():
            text_widget.config(state="normal")
            text_widget.delete("1.0", tk.END)
            text_widget.insert("1.0", build_process_coordinate_summary_text())
            text_widget.config(state="disabled")
        return

    win = tk.Toplevel(root)
    win.title("전체공정 좌표 정리")
    win.geometry("760x720")

    top_bar = ttk.Frame(win)
    top_bar.pack(fill="x", padx=8, pady=(8, 4))

    ttk.Label(top_bar, text="전체공정 좌표/타임아웃/설명").pack(side="left")

    text_frame = ttk.Frame(win)
    text_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))

    y_scroll = ttk.Scrollbar(text_frame, orient="vertical")
    x_scroll = ttk.Scrollbar(text_frame, orient="horizontal")
    text = tk.Text(
        text_frame,
        wrap="none",
        font=("Consolas", 10),
        yscrollcommand=y_scroll.set,
        xscrollcommand=x_scroll.set,
    )
    y_scroll.config(command=text.yview)
    x_scroll.config(command=text.xview)

    y_scroll.pack(side="right", fill="y")
    x_scroll.pack(side="bottom", fill="x")
    text.pack(side="left", fill="both", expand=True)

    text.insert("1.0", build_process_coordinate_summary_text())
    text.config(state="disabled")

    bottom_bar = ttk.Frame(win)
    bottom_bar.pack(fill="x", padx=8, pady=(0, 8))

    def refresh_text():
        text.config(state="normal")
        text.delete("1.0", tk.END)
        text.insert("1.0", build_process_coordinate_summary_text())
        text.config(state="disabled")

    def copy_text():
        body = build_process_coordinate_summary_text()
        root.clipboard_clear()
        root.clipboard_append(body)
        status.set("전체공정 좌표 정리를 클립보드에 복사했습니다")

    ttk.Button(bottom_bar, text="새로고침", command=refresh_text).pack(side="left")
    ttk.Button(bottom_bar, text="복사", command=copy_text).pack(side="left", padx=(6, 0))
    ttk.Button(bottom_bar, text="닫기", command=win.destroy).pack(side="right")

    show_process_coordinate_window.window = win
    show_process_coordinate_window.text_widget = text

    def on_close_coordinate_window():
        show_process_coordinate_window.window = None
        show_process_coordinate_window.text_widget = None
        win.destroy()

    win.protocol("WM_DELETE_WINDOW", on_close_coordinate_window)

# 버튼 색상 스타일 정의
tk.Button(
    ui_content,
    text="전체 예약 시작(자동반복 활성화)",
    command=start_on_enter,
    bg="#4CAF50",
    fg="white",
    activebackground="#45A049",
    font=("맑은 고딕", 10, "bold"),
    width=22,
    height=1
).grid(row=12, column=0, columnspan=2, padx=2, pady=2)

tk.Button(
    ui_content,
    text="선택 예약 실행",
    command=run_selected,
    bg="#FFF176",
    fg="black",
    activebackground="#FFEE58",
    font=("맑은 고딕", 10, "bold"),
    width=14,
    height=1
).grid(row=12, column=3, padx=2, pady=2, sticky="ew")


def run_pending_reservations():
    """현재 달력에서 미완료 예약만 순차 실행한다."""
    global running, emergency_stop, next_auto_run_at, auto_repeat_armed, added_cooldown_until, pause_requested, verified_calendar_month

    if running or auto_repeat_running or _reservation_activity:
        status.set("예약 실행 중에는 미완료 예약목록 실행을 중복 시작할 수 없습니다")
        return

    pending_items = [
        item for item in get_tree_items_sorted_by_id()
        if "done" not in tree.item(item)["tags"]
    ]
    if not pending_items:
        status.set("실행할 미완료 예약이 없습니다")
        return

    try:
        repeat_count = int(list_repeat_count_var.get())
        if repeat_count < 1:
            raise ValueError
    except (tk.TclError, TypeError, ValueError):
        status.set("예약리스트 반복횟수는 1 이상의 정수로 입력하세요")
        return

    auto_on_var.set(False)
    auto_off_var.set(True)
    auto_repeat_enabled.set(False)
    auto_repeat_armed = False
    next_auto_run_at = None
    added_cooldown_until = None
    pause_requested = False
    emergency_stop = False
    running = True
    start_run_summary("run_pending_reservations")
    try:
        with open(settings_path("repeat_settings.txt"), "w") as f:
            f.write("OFF")
        status.set(f"미완료 예약목록 실행 시작 ({len(pending_items)}건, 최대 {repeat_count}회)")
        completed_count = 0
        unavailable_attempts = 0
        previous_result = None
        for round_index in range(repeat_count):
            round_items = []
            for item in pending_items:
                if not tree.exists(item):
                    status.set("❌ 실행 중 예약목록이 변경되어 미완료 목록 중단")
                    return
                if "done" not in tree.item(item)["tags"]:
                    round_items.append(item)
            if not round_items:
                break

            for item in round_items:
                if emergency_stop:
                    status.set("⛔ ESC로 전체 실행 취소됨")
                    return
                if not tree.exists(item):
                    status.set("❌ 실행 중 예약목록이 변경되어 미완료 목록 중단")
                    return
                if "done" in tree.item(item)["tags"]:
                    continue
                if previous_result is not None:
                    if previous_result == NEXT_RESERVATION_AFTER_ESC:
                        ready = wait_for_next_reservation_transition()
                    else:
                        ready = reset_after_reservation()
                    if not ready:
                        status.set("❌ 다음 예약을 위한 화면 정리 실패 또는 취소 - 미완료 목록 중단")
                        return
                    if not tree.exists(item):
                        status.set("❌ 실행 중 예약목록이 변경되어 미완료 목록 중단")
                        return
                values = tree.item(item)["values"]
                res = {
                    "id": values[0],
                    "date": values[1],
                    "time": values[2],
                    "court": int(values[3]),
                    "people": int(values[4]),
                }
                verified_calendar_month = None
                if not click_selected_reservation_date(res):
                    if emergency_stop:
                        status.set("⛔ ESC로 전체 실행 취소됨")
                    return

                status.set(
                    f"[{round_index + 1}/{repeat_count}] "
                    f"{res['id']}번 예약 시작 ({res['date']} {res['time']})"
                )
                started_at = time.monotonic()
                try:
                    result = run_reservation(res)
                except Exception:
                    record_run_attempt("EXCEPTION", time.monotonic() - started_at, had_exception=True)
                    raise
                record_run_attempt(result, time.monotonic() - started_at)

                if emergency_stop or result == "STOP":
                    status.set("⛔ 예약 실행 중단")
                    return
                if not tree.exists(item):
                    status.set("❌ 실행 중 예약목록이 변경되어 미완료 목록 중단")
                    return
                if result == "DONE":
                    tree.item(item, tags=("done",))
                    completed_count += 1
                elif result not in ("NEXT_RESERVATION", NEXT_RESERVATION_AFTER_ESC):
                    status.set(f"❌ 예상하지 못한 예약 결과 ({result}) - 미완료 목록 중단")
                    return
                else:
                    unavailable_attempts += 1
                previous_result = result

        remaining_count = sum(
            1 for item in pending_items
            if tree.exists(item) and "done" not in tree.item(item)["tags"]
        )
        status.set(
            f"미완료 예약목록 처리 완료 (완료 {completed_count}건, "
            f"미완료 {remaining_count}건, 예약 불가 시도 {unavailable_attempts}회)"
        )
    finally:
        running = False
        print_run_summary_once("run_pending_reservations_end")


tk.Button(
    ui_content,
    text="미완료 예약목록 실행",
    command=run_pending_reservations,
    bg="#FFE082",
    fg="black",
    activebackground="#FFD54F",
    font=("맑은 고딕", 9, "bold"),
    width=18,
    height=1
).grid(row=12, column=4, padx=2, pady=2, sticky="ew")


def start_reservation_test_now():
    # 테스트 버튼은 목표시간 대기 없이 즉시 실행한다.
    # F2 자동 모드에서는 실제 자동 진입 루틴(from_auto)을 그대로 테스트한다.
    if _reservation_activity:
        print("[AUTO-START-TEST] 예약 실행 중 재호출 무시")
        status.set("예약 실행 중 - 중복 테스트 시작을 무시했습니다")
        return
    if f2_mode_var.get() == "auto":
        start_on_enter(from_auto=True, from_f2=True)
    else:
        start_on_enter(from_f2=True)


tk.Button(
    ui_content,
    text="예약 테스트(즉시)",
    command=start_reservation_test_now,
    bg="#90CAF9",
    fg="black",
    activebackground="#64B5F6",
    font=("맑은 고딕", 10, "bold"),
    width=12,
    height=1
).grid(row=12, column=2, padx=2, pady=2)

warmup_enabled_var = tk.BooleanVar(value=True)
ttk.Checkbutton(
    ui_content, text="목표시간 전 읽기 전용 워밍업", variable=warmup_enabled_var
).grid(row=41, column=0, columnspan=3, sticky="w")
ttk.Button(
    ui_content, text="워밍업만 테스트", command=test_readonly_warmup_now
).grid(row=41, column=3, columnspan=2)
ttk.Label(
    ui_content, text="자동 모드: 5/4/3/2분·10초 전, 2초 전부터 신규 작업 금지\n"
               "영역 (273,384)~(686,489) 읽기만 수행 / 클릭·새로고침 없음"
).grid(row=42, column=0, columnspan=5, sticky="w")

def on_close():
    global emergency_stop
    emergency_stop = True
    print_run_summary_once("on_close")
    release_screen_hdc()
    try:
        save_time_settings()
        save_repeat_time()
        save_ui_state()
        save_calibration_state()
    except Exception as e:
        print("설정 저장 오류:", e)
    root.destroy()
    os._exit(0)

root.protocol("WM_DELETE_WINDOW", on_close)

hour_var = tk.StringVar(value="10")
min_var = tk.StringVar(value="00")
sec_var = tk.StringVar(value="00")

sync_offset_var = tk.StringVar(value=str(DEFAULT_SYNC_OFFSET_MIN))
refresh_stop_offset_var = tk.StringVar(value=str(DEFAULT_REFRESH_STOP_OFFSET_MIN))
sync_hour_var = tk.StringVar(value="00")
sync_min_var = tk.StringVar(value="00")
repeat_time_var = tk.IntVar(value=20)
repeat_exec_sec_var = tk.IntVar(value=5)
list_repeat_count_var = tk.IntVar(value=10)
reservation_click_repeat_count_var = tk.IntVar(value=10)

status = tk.StringVar(value="대기 중")
season_label_var = tk.StringVar(value="예약 조건 설정 - 예약 날짜를 선택하세요")

click_x_var = tk.StringVar(value="800")
click_y_var = tk.StringVar(value="250")

def persist_court_people_state(*_):
    """Save court/people immediately so restart/other reads can use latest values."""
    data = {}
    if os.path.exists(UI_STATE_FILE):
        try:
            with open(UI_STATE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            data = {}

    data["court"] = court_var.get()
    data["people"] = people_var.get()

    with open(UI_STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)

settings_frame = ttk.LabelFrame(ui_content, text="ui 및 코드 수정")
settings_frame.grid(row=0, column=0, columnspan=5, sticky="ew", padx=2, pady=(2, 4))

ttk.Label(settings_frame, text="").grid(row=0, column=0, padx=(4, 6), pady=(2, 2), sticky="w")
ttk.Label(settings_frame, text="항목").grid(row=0, column=1, padx=(0, 8), pady=(2, 2), sticky="w")
ttk.Label(settings_frame, text="입력란").grid(row=0, column=2, padx=(0, 8), pady=(2, 2), sticky="w")
ttk.Label(settings_frame, text="실행방법").grid(row=0, column=3, padx=(0, 6), pady=(2, 2), sticky="w")

ttk.Label(settings_frame, text="1").grid(row=1, column=0, padx=(4, 6), sticky="w")
ttk.Label(settings_frame, text="목표시간 설정").grid(row=1, column=1, sticky="w")
target_time_frame = ttk.Frame(settings_frame)
target_time_frame.grid(row=1, column=2, sticky="w")
hour_entry = ttk.Entry(target_time_frame, textvariable=hour_var, width=3)
min_entry = ttk.Entry(target_time_frame, textvariable=min_var, width=3)
sec_entry = ttk.Entry(target_time_frame, textvariable=sec_var, width=3)
hour_entry.grid(row=0, column=0)
ttk.Label(target_time_frame, text="시").grid(row=0, column=1)
min_entry.grid(row=0, column=2)
ttk.Label(target_time_frame, text="분").grid(row=0, column=3)
sec_entry.grid(row=0, column=4)
ttk.Label(target_time_frame, text="초").grid(row=0, column=5)

ttk.Label(settings_frame, text="2").grid(row=2, column=0, padx=(4, 6), sticky="w")
ttk.Label(settings_frame, text="동기화 시간").grid(row=2, column=1, sticky="w")
sync_input_frame = ttk.Frame(settings_frame)
sync_input_frame.grid(row=2, column=2, sticky="w")
sync_offset_entry = ttk.Entry(sync_input_frame, textvariable=sync_offset_var, width=6)
sync_offset_entry.grid(row=0, column=0, sticky="w")
ttk.Label(sync_input_frame, text="분").grid(row=0, column=1, padx=(4, 0))
ttk.Button(
    settings_frame,
    text="PC 시간 동기화 실행",
    command=lambda: status.set("PC 시간 인터넷 동기화 완료") if sync_pc_time() else status.set("PC 시간 동기화 실패"),
).grid(row=2, column=3, sticky="w")

ttk.Label(settings_frame, text="3").grid(row=3, column=0, padx=(4, 6), sticky="w")
ttk.Label(settings_frame, text="새로고침").grid(row=3, column=1, sticky="w")
refresh_stop_frame = ttk.Frame(settings_frame)
refresh_stop_frame.grid(row=3, column=2, sticky="w")
refresh_stop_entry = ttk.Entry(refresh_stop_frame, textvariable=refresh_stop_offset_var, width=6)
refresh_stop_entry.grid(row=0, column=0, sticky="w")
ttk.Label(refresh_stop_frame, text="분").grid(row=0, column=1, padx=(4, 0))
ttk.Label(settings_frame, text="-10분전 마지막 1회 후 종료").grid(row=3, column=3, sticky="w")

ttk.Label(settings_frame, text="4").grid(row=4, column=0, padx=(4, 6), sticky="w")
ttk.Label(settings_frame, text="새로고침 간격(±10초)").grid(row=4, column=1, sticky="w")
refresh_interval_frame = ttk.Frame(settings_frame)
refresh_interval_frame.grid(row=4, column=2, sticky="w")
ttk.Entry(refresh_interval_frame, textvariable=repeat_time_var, width=6).grid(row=0, column=0, sticky="w")
ttk.Label(refresh_interval_frame, text="초").grid(row=0, column=1, padx=(4, 0))
ttk.Label(settings_frame, text="F5").grid(row=4, column=3, sticky="w")

ttk.Label(settings_frame, text="5").grid(row=5, column=0, padx=(4, 6), sticky="w")
ttk.Label(settings_frame, text="예약반복대기(±2초)").grid(row=5, column=1, sticky="w")
repeat_exec_frame = ttk.Frame(settings_frame)
repeat_exec_frame.grid(row=5, column=2, sticky="w")
ttk.Entry(repeat_exec_frame, textvariable=repeat_exec_sec_var, width=6).grid(row=0, column=0, sticky="w")
ttk.Label(repeat_exec_frame, text="초").grid(row=0, column=1, padx=(4, 0))

ttk.Label(settings_frame, text="6").grid(row=6, column=0, padx=(4, 6), sticky="w")
ttk.Label(settings_frame, text="카톡알림").grid(row=6, column=1, sticky="w")

ttk.Label(settings_frame, text="7").grid(row=7, column=0, padx=(4, 6), sticky="w")
ttk.Label(settings_frame, text="예약리스트 반복횟수").grid(row=7, column=1, sticky="w")
repeat_list_frame = ttk.Frame(settings_frame)
repeat_list_frame.grid(row=7, column=2, sticky="w")
ttk.Entry(repeat_list_frame, textvariable=list_repeat_count_var, width=6).grid(row=0, column=0, sticky="w")
ttk.Label(repeat_list_frame, text="회").grid(row=0, column=1, padx=(4, 0))

ttk.Label(settings_frame, text="8").grid(row=8, column=0, padx=(4, 6), sticky="w")
ttk.Label(settings_frame, text="수동모드 관내예약 클릭횟수 기준 (±3회 랜덤)").grid(row=8, column=1, sticky="w")
reservation_click_repeat_frame = ttk.Frame(settings_frame)
reservation_click_repeat_frame.grid(row=8, column=2, sticky="w")
ttk.Entry(
    reservation_click_repeat_frame,
    textvariable=reservation_click_repeat_count_var,
    width=6,
).grid(row=0, column=0, sticky="w")
ttk.Label(reservation_click_repeat_frame, text="회").grid(row=0, column=1, padx=(4, 0))

def on_schedule_setting_changed(*_):
    global sync_done_for_target
    sync_done_for_target = False
    auto_calculate_times()

hour_var.trace_add("write", on_schedule_setting_changed)
min_var.trace_add("write", on_schedule_setting_changed)
sec_var.trace_add("write", on_schedule_setting_changed)
sync_offset_var.trace_add("write", on_schedule_setting_changed)



ttk.Label(ui_content, textvariable=season_label_var).grid(
    row=4, column=0, columnspan=5
)

date_var = tk.StringVar()
court_var = tk.StringVar()
people_var = tk.StringVar()

date_listbox = tk.Listbox(ui_content, selectmode=tk.MULTIPLE, height=7, width=14, exportselection=False)
date_listbox.grid(row=5, column=0, rowspan=5, padx=2, pady=2)

time_listbox = tk.Listbox(ui_content, selectmode=tk.MULTIPLE, height=7, width=10, exportselection=False)
time_listbox.grid(row=5, column=2, rowspan=5, padx=2, pady=2)
refresh_time_listbox_height()
date_listbox.bind("<<ListboxSelect>>", refresh_seasonal_time_options)

tk.Button(ui_content, text="전체", command=lambda: select_date_by_rule("all"), bg="#E3F2FD", activebackground="#BBDEFB", fg="black", font=("맑은 고딕", 9)).grid(row=5, column=1, padx=2, pady=1, sticky="ew")
tk.Button(ui_content, text="주중", command=lambda: select_date_by_rule("weekday"), bg="#E3F2FD", activebackground="#BBDEFB", fg="black", font=("맑은 고딕", 9)).grid(row=6, column=1, padx=2, pady=1, sticky="ew")
tk.Button(ui_content, text="주말", command=lambda: select_date_by_rule("weekend"), bg="#E3F2FD", activebackground="#BBDEFB", fg="black", font=("맑은 고딕", 9)).grid(row=7, column=1, padx=2, pady=1, sticky="ew")
tk.Button(ui_content, text="수금", command=lambda: select_date_by_rule("wf"), bg="#E3F2FD", activebackground="#BBDEFB", fg="black", font=("맑은 고딕", 9)).grid(row=8, column=1, padx=2, pady=1, sticky="ew")
tk.Button(ui_content, text="다음달", command=set_next_month_dates, bg="#E3F2FD", activebackground="#BBDEFB", fg="black", font=("맑은 고딕", 9)).grid(row=9, column=1, padx=2, pady=1, sticky="ew")

tk.Button(ui_content, text="전체", command=lambda: select_time_by_rule("all"), bg="#FFF8E1", activebackground="#FFECB3", fg="black", font=("맑은 고딕", 9)).grid(row=5, column=3, padx=2, pady=1, sticky="ew")
tk.Button(ui_content, text="오전", command=lambda: select_time_by_rule("morning"), bg="#FFF8E1", activebackground="#FFECB3", fg="black", font=("맑은 고딕", 9)).grid(row=6, column=3, padx=2, pady=1, sticky="ew")
tk.Button(ui_content, text="오후", command=lambda: select_time_by_rule("afternoon"), bg="#FFF8E1", activebackground="#FFECB3", fg="black", font=("맑은 고딕", 9)).grid(row=7, column=3, padx=2, pady=1, sticky="ew")
tk.Button(ui_content, text="야간", command=lambda: select_time_by_rule("night"), bg="#FFF8E1", activebackground="#FFECB3", fg="black", font=("맑은 고딕", 9)).grid(row=8, column=3, padx=2, pady=1, sticky="ew")
tk.Button(ui_content, text="10~16", command=lambda: select_time_by_rule("10to16"), bg="#FFF8E1", activebackground="#FFECB3", fg="black", font=("맑은 고딕", 9)).grid(row=9, column=3, padx=2, pady=1, sticky="ew")

court_people_frame = ttk.Frame(ui_content)
court_people_frame.grid(row=5, column=4, rowspan=2, padx=2, pady=2, sticky="n")

ttk.Label(court_people_frame, text="코트").grid(row=0, column=0, sticky="w")
court_cb = ttk.Combobox(
    court_people_frame,
    textvariable=court_var,
    values=[str(i) for i in range(1, 14)],
    state="readonly",
    style="Court.TCombobox",
    width=5
)
court_cb.grid(row=0, column=1, padx=(4, 0), pady=(0, 2))

ttk.Label(court_people_frame, text="인원").grid(row=1, column=0, sticky="w")
people_cb = ttk.Combobox(
    court_people_frame,
    textvariable=people_var,
    values=["2","4"],
    state="readonly",
    style="People.TCombobox",
    width=5
)
people_cb.grid(row=1, column=1, padx=(4, 0))

court_cb.bind("<<ComboboxSelected>>", persist_court_people_state)
people_cb.bind("<<ComboboxSelected>>", persist_court_people_state)

tk.Button(ui_content, text="날짜 선택해제", command=clear_date_selection, bg="#E0E0E0", activebackground="#D5D5D5", fg="black", font=("맑은 고딕", 9)).grid(row=10, column=0)
tk.Button(ui_content, text="전체삭제", command=delete_all_reservations, bg="#E57373", activebackground="#EF5350", fg="white", font=("맑은 고딕", 9)).grid(row=10, column=1)
tk.Button(ui_content, text="예약 추가", command=add_reservation, bg="#64B5F6", activebackground="#42A5F5", fg="black", font=("맑은 고딕", 9)).grid(row=10, column=2)
tk.Button(ui_content, text="예약 수정", command=modify_reservation, bg="#FFB74D", activebackground="#FFA726", fg="black", font=("맑은 고딕", 9)).grid(row=10, column=3)
tk.Button(ui_content, text="선택삭제", command=delete_reservation, bg="#E57373", activebackground="#EF5350", fg="white", font=("맑은 고딕", 9)).grid(row=10, column=4)

# 기본 조건: 날짜/시간은 자동 선택하지 않고 사용자가 직접 선택한다.
fill_date_list_until_day(17)
date_listbox.selection_clear(0, tk.END)
time_listbox.selection_clear(0, tk.END)

columns = ("id", "date", "time", "court", "people")
tree = ttk.Treeview(ui_content, columns=columns, show="headings", height=6, selectmode="extended")
tree.grid(row=11, column=0, columnspan=5)
tree.tag_configure("done", background="#8ed973")

def get_tree_items_sorted_by_id():
    """Return tree items sorted by reservation ID (번호)."""
    def sort_key(item_id):
        values = tree.item(item_id)["values"]
        try:
            rid = int(values[0])
        except Exception:
            rid = 999999

        return rid

    return sorted(tree.get_children(), key=sort_key)

tree.heading("id", text="번호")
tree.heading("date", text="날짜")
tree.heading("time", text="시간")
tree.heading("court", text="코트")
tree.heading("people", text="인원")

tree.column("id", width=40)
tree.column("date", width=100)
tree.column("time", width=60)
tree.column("court", width=50)
tree.column("people", width=50)

ttk.Label(ui_content, textvariable=status).grid(row=13, column=0, columnspan=5)

# F2 모드
f2_mode_var = tk.StringVar(value="manual")

def set_f2_manual():
    f2_mode_var.set("manual")
    apply_f2_mode_rules(update_status=True)
    with open(settings_path("f2_settings.txt"), "w") as f:
        f.write("manual")

def set_f2_auto():
    f2_mode_var.set("auto")
    apply_f2_mode_rules(update_status=True)
    with open(settings_path("f2_settings.txt"), "w") as f:
        f.write("auto")

f2_manual_radio = ttk.Radiobutton(ui_content, text="F2 수동", variable=f2_mode_var, value="manual", command=set_f2_manual)
f2_auto_radio  = ttk.Radiobutton(ui_content, text="F2 자동", variable=f2_mode_var, value="auto", command=set_f2_auto)

f2_manual_radio.grid(row=14, column=0)
f2_auto_radio.grid(row=14, column=1)

def auto_f2_tick():
    global last_auto_f2_trigger, _warmup_setting

    try:
        if (
            not pause_requested and not emergency_stop
            and not _reservation_activity and not _warmup_busy
            and f2_mode_var.get() == "auto"
        ):
            target_time = get_target_time()
            if target_time is None:
                _warmup_setting = None
                status.set(TARGET_TIME_ERROR)
                root.after(AUTO_F2_TICK_MS, auto_f2_tick)
                return
            now = datetime.datetime.now()
            check_scheduled_time_sync(now)
            now = datetime.datetime.now()

            target = prepare_warmup_target(now, target_time)
            check_readonly_warmup(now, target)
            now = datetime.datetime.now()
            tick_key = target.strftime("%Y-%m-%d %H:%M:%S")
            lateness = (now - target).total_seconds()
            if lateness >= 0 and last_auto_f2_trigger != tick_key:
                last_auto_f2_trigger = tick_key
                if lateness <= 5:
                    print(f"[TARGET-START] target={target} delay_ms={lateness * 1000:.1f}")
                    start_on_enter(from_auto=True)
                else:
                    stop_all_automation("목표시간 5초 초과 - 지연 실행 중단, 목표시간 재설정 필요")
        elif pause_requested or emergency_stop or f2_mode_var.get() != "auto":
            _warmup_setting = None
    except Exception as e:
        print("auto_f2_tick 오류:", e)

    root.after(AUTO_F2_TICK_MS, auto_f2_tick)


def arm_scheduled_time_sync():
    """시작 버튼을 누른 뒤 아직 지나지 않은 동기화 시각만 예약한다."""
    global scheduled_sync_armed, scheduled_sync_target
    scheduled_sync_armed = True
    scheduled_sync_target = None
    check_scheduled_time_sync(datetime.datetime.now())


def check_scheduled_time_sync(now):
    """시작 후 예약한 시각에 도달했을 때만 동기화한다."""
    global sync_done_for_target, scheduled_sync_target
    global scheduled_sync_attempts, scheduled_sync_retry_at, scheduled_sync_waiting

    if not scheduled_sync_armed:
        return

    target_dt = get_next_target_datetime()
    sync_dt = get_sync_datetime()
    if target_dt is None or sync_dt is None:
        return

    schedule_key = (target_dt, sync_dt)
    if scheduled_sync_target != schedule_key:
        scheduled_sync_target = schedule_key
        scheduled_sync_attempts = 0
        scheduled_sync_retry_at = 0.0
        sync_done_for_target = False
        scheduled_sync_waiting = now < sync_dt
        if not scheduled_sync_waiting:
            print(
                f"[TIME-SYNC] 예약 시각 경과 - 자동 동기화 건너뜀 "
                f"now={now} target={target_dt} scheduled={sync_dt}"
            )

    if (
        not scheduled_sync_waiting
        or sync_done_for_target
        or now < sync_dt
        or scheduled_sync_attempts >= 3
        or time.monotonic() < scheduled_sync_retry_at
    ):
        return

    scheduled_sync_attempts += 1
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")
    print(
        f"[TIME-SYNC] {timestamp} target={target_dt} scheduled={sync_dt} "
        f"attempt={scheduled_sync_attempts}/3"
    )
    if sync_pc_time():
        sync_done_for_target = True
        message = f"자동 시간 동기화 완료 {datetime.datetime.now().strftime('%H:%M:%S')}"
    elif scheduled_sync_attempts < 3:
        scheduled_sync_retry_at = time.monotonic() + 5.0
        message = f"자동 시간 동기화 실패(w32tm) - 5초 후 재시도 ({scheduled_sync_attempts}/3)"
    else:
        message = "자동 시간 동기화 실패(w32tm) - 3회 실패, PC 시간 동기화 버튼으로 확인하세요"
    print(f"[TIME-SYNC] {message}")
    status.set(message)


# 달력 클릭 모드
calendar_click_mode = tk.StringVar(value="auto")

def set_calendar_click_manual():
    calendar_click_mode.set("manual")
    with open(settings_path("calendar_click_settings.txt"), "w") as f:
        f.write("manual")

def set_calendar_click_auto():
    calendar_click_mode.set("auto")
    with open(settings_path("calendar_click_settings.txt"), "w") as f:
        f.write("auto")

calendar_manual_radio = ttk.Radiobutton(ui_content, text="달력 수동 클릭", variable=calendar_click_mode, value="manual", command=set_calendar_click_manual)
calendar_auto_radio = ttk.Radiobutton(ui_content, text="달력 자동 클릭", variable=calendar_click_mode, value="auto", command=set_calendar_click_auto)

calendar_manual_radio.grid(row=15, column=0)
calendar_auto_radio.grid(row=15, column=1)

ttk.Label(ui_content, text="달력 4/5/6주: 예약 날짜 기준 자동").grid(
    row=16, column=0, columnspan=3
)

# 결제 모드
mode_var = tk.StringVar(value="wait")

wait_check = ttk.Radiobutton(ui_content, text="대기", variable=mode_var, value="wait")
pay_check = ttk.Radiobutton(ui_content, text="결제", variable=mode_var, value="pay")

wait_check.grid(row=17, column=0)
pay_check.grid(row=17, column=1)

# 기본값은 빠름 프로필이며, 정상 종료 시 저장한 개별 값은 load_ui_state에서 복원한다.
click_delay_var = tk.DoubleVar(value=0.01)
press_delay_var = tk.DoubleVar(value=0.01)
page_delay_var = tk.DoubleVar(value=0.05)
pay_delay_var = tk.DoubleVar(value=0.05)
calendar_delay_var = tk.DoubleVar(value=0.05)
court_delay_var = tk.DoubleVar(value=0.05)

ttk.Label(ui_content, text="클릭 딜레이").grid(row=18, column=0)
ttk.Entry(ui_content, textvariable=click_delay_var, width=5).grid(row=18, column=1)

ttk.Label(ui_content, text="키 입력 딜레이").grid(row=19, column=0)
ttk.Entry(ui_content, textvariable=press_delay_var, width=5).grid(row=19, column=1)

ttk.Label(ui_content, text="페이지 이동 딜레이").grid(row=20, column=0)
ttk.Entry(ui_content, textvariable=page_delay_var, width=5).grid(row=20, column=1)

ttk.Label(ui_content, text="결제 단계 딜레이").grid(row=21, column=0)
ttk.Entry(ui_content, textvariable=pay_delay_var, width=5).grid(row=21, column=1)

ttk.Label(ui_content, text="달력 클릭 딜레이").grid(row=22, column=0)
ttk.Entry(ui_content, textvariable=calendar_delay_var, width=5).grid(row=22, column=1)

ttk.Label(ui_content, text="코트 선택 딜레이").grid(row=23, column=0)
ttk.Entry(ui_content, textvariable=court_delay_var, width=5).grid(row=23, column=1)

# 프로필 전환 시 현재 입력값을 저장하고 선택한 프로필의 사용자 값을 복원한다.
delay_profile_values = {
    "FAST": dict(zip(("click", "press", "page", "payment", "calendar", "court"),
                     (0.01, 0.01, 0.05, 0.05, 0.05, 0.05))),
    "NORMAL": dict(zip(("click", "press", "page", "payment", "calendar", "court"),
                       (0.08, 0.06, 0.25, 0.18, 0.15, 0.15))),
    "SAFE": dict(zip(("click", "press", "page", "payment", "calendar", "court"),
                     (0.15, 0.10, 0.50, 0.30, 0.20, 0.20))),
}
active_delay_profile = "FAST"


def select_delay_profile(mode):
    global active_delay_profile
    current = {}
    for name, variable in get_delay_variables().items():
        try:
            value = variable.get()
        except (tk.TclError, ValueError) as error:
            status.set("딜레이 입력 오류 - 숫자 입력 후 프로필을 변경하세요")
            print(f"[PROFILE-SWITCH-FAIL] {name}: {error}")
            return
        if not math.isfinite(value) or value < 0:
            status.set("딜레이는 0 이상의 유한한 숫자로 입력하세요")
            print(f"[PROFILE-SWITCH-FAIL] {name}: {value}")
            return
        current[name] = value
    delay_profile_values[active_delay_profile] = current
    active_delay_profile = mode
    for name, variable in get_delay_variables().items():
        variable.set(delay_profile_values[mode][name])
    try:
        save_ui_state()
        with open(settings_path("profile_settings.txt"), "w") as f:
            f.write(mode)
    except OSError as error:
        status.set("프로필 적용됨 - 저장 실패, 로그를 확인하세요")
        print(f"[PROFILE-SAVE-FAIL] {error}")
        return
    status.set(f"{ {'FAST': '빠름', 'NORMAL': '보통', 'SAFE': '안정'}[mode]} 사용자 설정 적용/저장됨")


def set_profile_fast():
    select_delay_profile("FAST")

def set_profile_normal():
    select_delay_profile("NORMAL")

def set_profile_safe():
    select_delay_profile("SAFE")

tk.Button(ui_content, text="빠름", command=set_profile_fast, bg="#E57373", activebackground="#EF5350", fg="white", font=("맑은 고딕", 9)).grid(row=24, column=0)
tk.Button(ui_content, text="보통", command=set_profile_normal, bg="#FFF176", activebackground="#FFEE58", fg="black", font=("맑은 고딕", 9)).grid(row=24, column=1)
tk.Button(ui_content, text="안정", command=set_profile_safe, bg="#81C784", activebackground="#66BB6A", fg="black", font=("맑은 고딕", 9)).grid(row=24, column=2)
tk.Button(ui_content, text="전체공정 좌표보기", command=show_process_coordinate_window, bg="#B3E5FC", activebackground="#81D4FA", fg="black", font=("맑은 고딕", 9, "bold")).grid(row=24, column=3, columnspan=2, sticky="ew", padx=2)

# 반복시간 저장

def save_repeat_time():
    with open(settings_path("repeat_time_settings.txt"), "w") as f:
        f.write(str(repeat_time_var.get()))

def load_repeat_time():
    if not os.path.exists(settings_path("repeat_time_settings.txt")):
        return
    with open(settings_path("repeat_time_settings.txt"), "r") as f:
        raw = f.read().strip()
    if raw.isdigit():
        repeat_time_var.set(int(raw))

def get_delay_variables():
    return {
        "click": click_delay_var,
        "press": press_delay_var,
        "page": page_delay_var,
        "payment": pay_delay_var,
        "calendar": calendar_delay_var,
        "court": court_delay_var,
    }


def save_ui_state():
    data = {
        "hour": hour_var.get(),
        "min": min_var.get(),
        "sec": sec_var.get(),
        "sync_offset": sync_offset_var.get(),
        "refresh_stop_offset": refresh_stop_offset_var.get(),
        "selected_times": get_selected_times_from_ui(),
        "court": court_var.get(),
        "people": people_var.get(),
        "repeat_time": repeat_time_var.get(),
        "repeat_exec_sec": repeat_exec_sec_var.get(),
        "list_repeat_count": list_repeat_count_var.get(),
        "reservation_click_repeat_count": reservation_click_repeat_count_var.get(),
    }
    delays = {}
    for name, variable in get_delay_variables().items():
        try:
            value = variable.get()
        except (tk.TclError, ValueError) as error:
            print(f"[DELAY-SAVE-FAIL] {name}: 숫자 입력 오류 ({error})")
            continue
        if not math.isfinite(value) or value < 0:
            print(f"[DELAY-SAVE-FAIL] {name}: 0 이상의 유한한 값이 필요합니다 ({value})")
            continue
        delays[name] = value
    data["delays"] = delays
    delay_profile_values[active_delay_profile].update(delays)
    data["delay_profiles"] = delay_profile_values
    data["active_delay_profile"] = active_delay_profile
    with open(UI_STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)

def load_ui_state():
    global active_delay_profile, saved_time_selection
    if not os.path.exists(UI_STATE_FILE):
        return

    with open(UI_STATE_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    profiles = data.get("delay_profiles", {})
    if isinstance(profiles, dict):
        for mode, values in profiles.items():
            if mode not in delay_profile_values or not isinstance(values, dict):
                print(f"[PROFILE-LOAD-FAIL] 잘못된 프로필: {mode}")
                continue
            for name, value in values.items():
                if (
                    name not in delay_profile_values[mode]
                    or isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not math.isfinite(value)
                    or value < 0
                ):
                    print(f"[PROFILE-LOAD-FAIL] {mode}/{name}: {value!r}")
                    continue
                delay_profile_values[mode][name] = value
    else:
        print("[PROFILE-LOAD-FAIL] 프로필 설정 형식 오류")
    saved_mode = data.get("active_delay_profile", active_delay_profile)
    if isinstance(saved_mode, str) and saved_mode in delay_profile_values:
        active_delay_profile = saved_mode
    else:
        print(f"[PROFILE-LOAD-FAIL] 잘못된 선택 프로필: {saved_mode!r}")
    for name, variable in get_delay_variables().items():
        variable.set(delay_profile_values[active_delay_profile][name])
    delays = (
        delay_profile_values[active_delay_profile]
        if "delay_profiles" in data else data.get("delays", {})
    )
    if not isinstance(delays, dict):
        print("[DELAY-LOAD-FAIL] 딜레이 설정 형식 오류 - 프로필 기본값 유지")
        delays = {}
    for name, variable in get_delay_variables().items():
        if name not in delays:
            continue
        value = delays[name]
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
            or value < 0
        ):
            print(f"[DELAY-LOAD-FAIL] {name}: 잘못된 값 {value!r} - 프로필 기본값 유지")
            continue
        variable.set(value)
        delay_profile_values[active_delay_profile][name] = value

    hour = str(data.get("hour", "")).strip()
    minute = str(data.get("min", "")).strip()
    sec = str(data.get("sec", "")).strip()
    if hour:
        hour_var.set(hour)
    if minute:
        min_var.set(minute)
    if sec:
        sec_var.set(sec)

    sync_offset = str(data.get("sync_offset", "")).strip()
    refresh_stop_offset = str(data.get("refresh_stop_offset", "")).strip()
    if sync_offset:
        sync_offset_var.set(sync_offset)
    if refresh_stop_offset:
        refresh_stop_offset_var.set(refresh_stop_offset)

    court = str(data.get("court", "")).strip()
    people = str(data.get("people", "")).strip()
    if court:
        court_var.set(court)
    if people:
        people_var.set(people)

    repeat_raw = data.get("repeat_time", None)
    if repeat_raw is not None:
        try:
            repeat_time_var.set(int(repeat_raw))
        except:
            pass

    repeat_exec_raw = data.get("repeat_exec_sec", None)
    if repeat_exec_raw is not None:
        try:
            repeat_exec_sec_var.set(int(repeat_exec_raw))
        except:
            pass

    list_repeat_raw = data.get("list_repeat_count", None)
    if list_repeat_raw is not None:
        try:
            list_repeat_count_var.set(max(1, int(list_repeat_raw)))
        except:
            pass

    click_repeat_raw = data.get("reservation_click_repeat_count", None)
    if click_repeat_raw is not None:
        try:
            reservation_click_repeat_count_var.set(max(1, int(click_repeat_raw)))
        except:
            pass

    selected_times = data.get("selected_times", [])
    if isinstance(selected_times, list):
        saved_time_selection = [str(t) for t in selected_times]

# 자동 반복 상태 변수
auto_repeat_enabled = tk.BooleanVar(value=False)
next_auto_run_at = None
auto_repeat_running = False
auto_repeat_armed = False
refresh_repeat_enabled = False
sync_done_for_target = False
scheduled_sync_armed = False
scheduled_sync_waiting = False
scheduled_sync_target = None
scheduled_sync_attempts = 0
scheduled_sync_retry_at = 0.0
refresh_stop_guard_enabled = False
last_auto_f2_trigger = ""
added_cooldown_until = None

auto_on_var = tk.BooleanVar(value=False)
auto_off_var = tk.BooleanVar(value=True)

def is_auto_repeat_on():
    # ON is valid only when ON checked and OFF unchecked.
    return auto_repeat_enabled.get() and auto_on_var.get() and (not auto_off_var.get())

def get_repeat_wait_seconds():
    try:
        return max(1, int(repeat_exec_sec_var.get()))
    except Exception:
        return 5

def get_refresh_interval_seconds():
    try:
        return max(1, int(repeat_time_var.get())) 
    except Exception:
        return 20

def get_randomized_interval_seconds(base_seconds, jitter_seconds):
    return max(1, base_seconds + random.randint(-jitter_seconds, jitter_seconds))

def is_repeat_loop_enabled():
    if f2_mode_var.get() == "manual":
        return is_auto_repeat_on()
    return refresh_repeat_enabled

def toggle_auto_on():
    global emergency_stop, next_auto_run_at, auto_repeat_armed
    if f2_mode_var.get() != "manual":
        auto_on_var.set(False)
        auto_off_var.set(True)
        auto_repeat_enabled.set(False)
        status.set("F2 자동 모드에서는 예약반복대기 ON/OFF를 사용할 수 없습니다")
        return

    auto_on_var.set(True)
    auto_off_var.set(False)
    auto_repeat_enabled.set(True)
    # Auto-repeat restart should clear previous emergency state.
    emergency_stop = False
    # Start after full interval, not immediately.
    repeat_seconds = get_repeat_wait_seconds()
    repeat_seconds = get_randomized_interval_seconds(repeat_seconds, 2)
    next_auto_run_at = time.time() + repeat_seconds
    auto_repeat_armed = True
    status.set(f"예약반복대기 ON - {repeat_seconds}초 후 미완료 예약 실행")
    with open(settings_path("repeat_settings.txt"), "w") as f:
        f.write("ON")

def toggle_auto_off():
    global next_auto_run_at, auto_repeat_armed
    auto_on_var.set(False)
    auto_off_var.set(True)
    auto_repeat_enabled.set(False)
    next_auto_run_at = None
    auto_repeat_armed = False
    status.set("자동 반복 OFF - 1회 실행 모드")
    with open(settings_path("repeat_settings.txt"), "w") as f:
        f.write("OFF")

repeat_toggle_frame = ttk.Frame(settings_frame)
repeat_toggle_frame.grid(row=5, column=3, sticky="w")
repeat_on_check = ttk.Checkbutton(repeat_toggle_frame, text="ON", variable=auto_on_var, command=toggle_auto_on)
repeat_off_check = ttk.Checkbutton(repeat_toggle_frame, text="OFF", variable=auto_off_var, command=toggle_auto_off)
repeat_on_check.grid(row=0, column=0)
repeat_off_check.grid(row=0, column=1)

# 카카오톡 알림 ON/OFF
kakao_notify_var = tk.BooleanVar(value=False)
ttk.Checkbutton(settings_frame, text="ON/OFF", variable=kakao_notify_var).grid(row=6, column=3, sticky="w")

def apply_f2_mode_rules(update_status=False):
    global refresh_repeat_enabled, next_auto_run_at, auto_repeat_armed, sync_done_for_target, refresh_stop_guard_enabled
    global scheduled_sync_armed
    scheduled_sync_armed = False
    mode = f2_mode_var.get()

    if mode == "manual":
        refresh_repeat_enabled = False
        next_auto_run_at = None
        refresh_stop_guard_enabled = False
        repeat_on_check.state(["!disabled"])
        repeat_off_check.state(["!disabled"])
        sync_offset_entry.state(["disabled"])
        refresh_stop_entry.state(["disabled"])
        if update_status:
            status.set("F2 수동 모드: 예약반복대기 ON/OFF 사용")
        return

    auto_on_var.set(False)
    auto_off_var.set(True)
    auto_repeat_enabled.set(False)
    auto_repeat_armed = False
    next_auto_run_at = None
    sync_done_for_target = False
    refresh_stop_guard_enabled = False
    repeat_on_check.state(["disabled"])
    repeat_off_check.state(["disabled"])
    sync_offset_entry.state(["!disabled"])
    refresh_stop_entry.state(["!disabled"])
    if update_status:
        status.set("F2 자동 모드: 동기화시간/새로고침 사용")

# ============================
# 설정 불러오기
# ============================
def load_repeat_settings():
    global next_auto_run_at, auto_repeat_armed
    # Safety default: never auto-enable recurring execution when the app starts.
    auto_on_var.set(False)
    auto_off_var.set(True)
    auto_repeat_enabled.set(False)
    next_auto_run_at = None
    auto_repeat_armed = False

    state_file = settings_path("repeat_settings.txt")
    if not os.path.exists(state_file):
        return

    with open(state_file, "r") as f:
        state = f.read().strip()

    if state == "ON":
        # Previous session may have left ON saved; keep startup behavior explicit.
        with open(state_file, "w") as f:
            f.write("OFF")

def load_profile_settings():
    global active_delay_profile
    mode = "FAST"
    if os.path.exists(settings_path("profile_settings.txt")):
        with open(settings_path("profile_settings.txt"), "r") as f:
            mode = f.read().strip()
    if mode not in delay_profile_values:
        print(f"[PROFILE-LOAD-FAIL] 알 수 없는 모드 {mode!r} - FAST 사용")
        mode = "FAST"
    active_delay_profile = mode
    for name, variable in get_delay_variables().items():
        variable.set(delay_profile_values[mode][name])

def load_calendar_click_settings():
    if not os.path.exists(settings_path("calendar_click_settings.txt")):
        return
    with open(settings_path("calendar_click_settings.txt"), "r") as f:
        mode = f.read().strip()
    if mode == "manual":
        calendar_click_mode.set("manual")
    elif mode == "auto":
        calendar_click_mode.set("auto")

def load_f2_settings():
    if not os.path.exists(settings_path("f2_settings.txt")):
        return
    with open(settings_path("f2_settings.txt"), "r") as f:
        mode = f.read().strip()
    if mode == "manual":
        f2_mode_var.set("manual")
    elif mode == "auto":
        f2_mode_var.set("auto")

# 설정 불러오기 실행
load_time_settings()
load_repeat_time()
load_repeat_settings()
load_profile_settings()
load_calendar_click_settings()
load_f2_settings()
load_ui_state()
load_calibration_state()
apply_f2_mode_rules(update_status=False)

# 실행 시 창을 항상 우측 상단에 배치
place_window_top_right()

# ============================
# 자동 반복 기능 (메인 루프 스케줄러)
# ============================
def run_auto_repeat_once():
    global verified_calendar_month
    start_run_summary("run_auto_repeat_once")
    if f2_mode_var.get() == "manual":
        start_on_enter(pending_only=True)
        print_run_summary_once("run_auto_repeat_once_end")
        return

    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if not run_startup_strong_precheck():
        stop_all_automation("❌ 자동 반복 시작 전 환경 점검/보정 실패")
        print_run_summary_once("run_auto_repeat_once_end")
        return

    if not focus_reservation_window():
        stop_all_automation("❌ 광명도시공사 창 인식 실패 - 자동 반복 중지")
        print_run_summary_once("run_auto_repeat_once_end")
        return

    verified_calendar_month = None
    pending = [
        item for item in get_tree_items_sorted_by_id()
        if "done" not in tree.item(item)["tags"]
    ]
    if not pending:
        status.set("자동 반복 예약 대상이 없습니다")
        print_run_summary_once("run_auto_repeat_once_end")
        return
    first_date = datetime.date.fromisoformat(str(tree.item(pending[0])["values"][1]))
    if not wait_for_calendar_month(first_date.year, first_date.month):
        stop_all_automation(f"❌ 달력 연·월 미확인 (목표 {first_date:%Y-%m}) - 자동 반복 중단")
        print_run_summary_once("run_auto_repeat_once_end")
        return

    status.set(f"🔄 자동 반복 실행 — {now} (주기: {get_repeat_wait_seconds()}초)")
    root.update_idletasks()

    for item in get_tree_items_sorted_by_id():
        if not is_repeat_loop_enabled() or emergency_stop:
            break

        if "done" in tree.item(item)["tags"]:
            continue

        values = tree.item(item)["values"]
        res = {
            "id": values[0],
            "date": values[1],
            "time": values[2],
            "court": int(values[3]),
            "people": int(values[4]),
        }

        status.set(f"[자동 반복] {res['id']}번 예약 시작")
        root.update_idletasks()

        date_click_result = page_down_and_fix(res["date"], res["id"])
        if date_click_result is None:
            stop_all_automation("❌ 달력 확인 또는 날짜 클릭 준비 실패 - 자동 반복 중단")
            print_run_summary_once("run_auto_repeat_once_end")
            return
        if date_click_result is False:
            continue

        started_at = time.monotonic()
        try:
            result = run_reservation(res)
        except Exception:
            record_run_attempt("EXCEPTION", time.monotonic() - started_at, had_exception=True)
            print_run_summary_once("run_auto_repeat_once_exception")
            raise
        record_run_attempt(result, time.monotonic() - started_at)

        if result in ("NEXT_RESERVATION", NEXT_RESERVATION_AFTER_ESC):
            status.set(f"{res['id']}번 예약 불가 → 다음으로 이동")
            root.update_idletasks()
            if result == "NEXT_RESERVATION" and not reset_after_reservation():
                if emergency_stop:
                    print_run_summary_once("run_auto_repeat_once_end")
                    return
                status.set("⚠ 예약창 정리 재시도까지 실패 - 다음 예약으로 진행")
                print(
                    f"[AUTO-NEXT-RESERVATION] id={res['id']} "
                    "cleanup_failed_after_retry=True next=continue"
                )
            if (
                result == NEXT_RESERVATION_AFTER_ESC
                and not wait_for_next_reservation_transition()
            ):
                print_run_summary_once("run_auto_repeat_once_end")
                return
            continue

        if result == "STOP":
            break

        tree.item(item, tags=("done",))
        if not reset_after_reservation():
            if emergency_stop:
                print_run_summary_once("run_auto_repeat_once_end")
                return
            status.set("⚠ 예약창 정리 재시도까지 실패 - 다음 예약으로 진행")
            print(
                f"[AUTO-NEXT-RESERVATION] id={res['id']} "
                "cleanup_failed_after_retry=True next=continue"
            )

    if emergency_stop:
        stop_all_automation("⛔ ESC로 전체 실행 취소됨")
    else:
        status.set("자동 반복 예약 1회 완료")
    print_run_summary_once("run_auto_repeat_once_end")


def get_pending_reservation_count():
    count = 0
    for item in tree.get_children():
        if "done" not in tree.item(item)["tags"]:
            count += 1
    return count


def auto_repeat_tick():
    global next_auto_run_at, auto_repeat_running, added_cooldown_until, auto_repeat_armed, refresh_repeat_enabled, refresh_stop_guard_enabled

    try:
        if pause_requested and (not emergency_stop):
            status.set("⏸ ESC 일시정지 중 - ESC 짧게 재개 / ESC 0.5초 이상 취소")
            root.after(AUTO_REPEAT_TICK_MS, auto_repeat_tick)
            return

        if f2_mode_var.get() == "auto":
            if not refresh_repeat_enabled:
                next_auto_run_at = None
                auto_repeat_armed = False
                root.after(AUTO_REPEAT_TICK_MS, auto_repeat_tick)
                return

            if emergency_stop:
                stop_all_automation("⛔ ESC로 전체 실행 취소됨")
                next_auto_run_at = None
                root.after(AUTO_REPEAT_TICK_MS, auto_repeat_tick)
                return

            stop_dt = get_refresh_stop_datetime()
            if stop_dt is None:
                stop_all_automation(TARGET_TIME_ERROR)
                root.after(AUTO_REPEAT_TICK_MS, auto_repeat_tick)
                return
            if datetime.datetime.now() >= stop_dt:
                refresh_repeat_enabled = False
                auto_repeat_armed = False
                next_auto_run_at = None
                refresh_stop_guard_enabled = False
                auto_repeat_running = True
                try:
                    if not focus_reservation_window():
                        message = "❌ 마지막 새로고침 실패 - 광명도시공사 창 인식 실패, 반복 종료"
                    elif not send_refresh_f5():
                        message = "❌ 마지막 새로고침 실패 - F5 전송 실패, 반복 종료"
                    else:
                        message = "목표 -10분 마지막 새로고침 완료 - 반복 종료"
                    print(
                        f"[REFRESH-LAST] {datetime.datetime.now():%Y-%m-%d %H:%M:%S} "
                        f"scheduled={stop_dt} {message}"
                    )
                    status.set(message)
                finally:
                    auto_repeat_running = False
                root.after(500, auto_repeat_tick)
                return

            refresh_seconds = get_refresh_interval_seconds()
            if next_auto_run_at is None:
                next_auto_run_at = time.time() + get_randomized_interval_seconds(
                    refresh_seconds, 10
                )

            now_ts = time.time()
            remaining = int(max(0, next_auto_run_at - now_ts))

            if remaining > 0 and (not auto_repeat_running):
                status.set(
                    f"새로고침 대기 {remaining}초 "
                    f"(기준 간격 {repeat_time_var.get()}초 ±10초)"
                )

            if (not auto_repeat_running) and now_ts >= next_auto_run_at:
                auto_repeat_running = True
                try:
                    if not focus_reservation_window():
                        refresh_repeat_enabled = False
                        next_auto_run_at = None
                        status.set("❌ 광명도시공사 창 인식 실패 - 새로고침 중지")
                    else:
                        if send_refresh_f5():
                            now = datetime.datetime.now().strftime("%H:%M:%S")
                            status.set(f"새로고침 실행 {now} (다음 간격은 기준값 ±10초)")
                        else:
                            refresh_repeat_enabled = False
                            next_auto_run_at = None
                            status.set("❌ F5 전송 실패 - 새로고침 중지")
                finally:
                    auto_repeat_running = False
                    if refresh_repeat_enabled:
                        next_auto_run_at = time.time() + get_randomized_interval_seconds(
                            refresh_seconds, 10
                        )

            root.after(AUTO_REPEAT_TICK_MS, auto_repeat_tick)
            return

        if not is_auto_repeat_on():
            next_auto_run_at = None
            auto_repeat_armed = False
            root.after(AUTO_REPEAT_TICK_MS, auto_repeat_tick)
            return

        if emergency_stop:
            stop_all_automation("⛔ ESC로 전체 실행 취소됨")
            next_auto_run_at = None
            root.after(AUTO_REPEAT_TICK_MS, auto_repeat_tick)
            return

        if not auto_repeat_armed:
            status.set("예약반복대기 ON - 전체 예약 시작 버튼 대기")
            root.after(500, auto_repeat_tick)
            return

        repeat_seconds = get_repeat_wait_seconds()

        if next_auto_run_at is None:
            repeat_seconds = get_randomized_interval_seconds(repeat_seconds, 2)
            next_auto_run_at = time.time() + repeat_seconds

        now_ts = time.time()

        if added_cooldown_until is not None:
            if now_ts < added_cooldown_until:
                pending = get_pending_reservation_count()
                remain_cd = int(max(0, added_cooldown_until - now_ts))
                status.set(f"예약 추가 후 대기 {remain_cd}초 (미완료 {pending}건)")
                next_auto_run_at = added_cooldown_until
                root.after(AUTO_REPEAT_TICK_MS, auto_repeat_tick)
                return
            added_cooldown_until = None

        remaining = int(max(0, next_auto_run_at - now_ts))
        pending = get_pending_reservation_count()

        if pending == 0:
            status.set("예약반복대기 중 - 모든 예약 완료")
            root.after(500, auto_repeat_tick)
            return
        elif remaining > 0 and (not auto_repeat_running):
            status.set(f"예약반복대기 {remaining}초 (미완료 {pending}건)")

        if (not auto_repeat_running) and now_ts >= next_auto_run_at:
            auto_repeat_running = True
            try:
                run_auto_repeat_once()
            finally:
                auto_repeat_running = False
                if not emergency_stop and is_auto_repeat_on() and auto_repeat_armed:
                    next_auto_run_at = time.time() + get_randomized_interval_seconds(
                        get_repeat_wait_seconds(), 2
                    )

    except Exception as e:
        print("자동 체크 오류:", e)
        next_auto_run_at = time.time() + 5

    root.after(AUTO_REPEAT_TICK_MS, auto_repeat_tick)

def stop_all_automation(reason="⛔ 전체 자동 실행 취소"):
    global emergency_stop, auto_repeat_armed, refresh_repeat_enabled, refresh_stop_guard_enabled, pause_requested
    global next_auto_run_at, added_cooldown_until, sync_done_for_target
    global scheduled_sync_armed
    scheduled_sync_armed = False
    emergency_stop = True
    pause_requested = False
    auto_repeat_enabled.set(False)
    auto_on_var.set(False)
    auto_off_var.set(True)
    auto_repeat_armed = False
    refresh_repeat_enabled = False
    refresh_stop_guard_enabled = False
    next_auto_run_at = None
    added_cooldown_until = None
    sync_done_for_target = False
    status.set(reason)


def toggle_pause_resume():
    global pause_requested

    if emergency_stop:
        return

    pause_requested = not pause_requested
    if pause_requested:
        status.set("⏸ ESC 일시정지 - ESC 짧게 재개 / ESC 0.5초 이상 취소")
    else:
        status.set("▶ 일시정지 해제 - 자동 실행 재개")


def on_f5_refresh(event=None):
    """F5로 새로고침 반복 ON/OFF를 전환한다."""
    global next_auto_run_at, emergency_stop, refresh_repeat_enabled, auto_repeat_armed, sync_done_for_target, refresh_stop_guard_enabled, pause_requested

    if f2_mode_var.get() != "auto":
        status.set("F5 새로고침은 F2 자동 모드에서만 동작합니다")
        return "break"

    if refresh_repeat_enabled:
        refresh_repeat_enabled = False
        auto_repeat_armed = False
        sync_done_for_target = False
        refresh_stop_guard_enabled = False
        status.set("F5: 새로고침 반복 OFF")
        return "break"

    if get_target_time() is None:
        status.set(TARGET_TIME_ERROR)
        return "break"

    emergency_stop = False
    pause_requested = False

    if not focus_reservation_window():
        status.set("❌ 광명도시공사 창을 찾지 못했습니다")
        return "break"

    refresh_repeat_enabled = True
    auto_repeat_armed = True
    sync_done_for_target = False
    stop_dt = get_refresh_stop_datetime()
    if stop_dt is not None and datetime.datetime.now() >= stop_dt:
        refresh_repeat_enabled = False
        auto_repeat_armed = False
        refresh_stop_guard_enabled = False
        next_auto_run_at = None
        status.set("F5: 새로고침 종료 시각(목표 -10분) 경과 - 반복 미시작")
        return "break"
    refresh_stop_guard_enabled = True
    refresh_seconds = get_randomized_interval_seconds(
        get_refresh_interval_seconds(), 10
    )
    next_auto_run_at = time.time() + refresh_seconds
    status.set(
        f"F5: 새로고침 반복 ON (첫 간격 {refresh_seconds}초, 이후 기준값 ±10초)"
    )
    return "break"


def esc_poll_tick():
    """브라우저에 포커스가 있어도 전체 ESC 정지/취소를 감지한다."""
    try:
        check_esc_hold_runtime()
    except Exception as e:
        print("esc_poll_tick 오류:", e)
    finally:
        root.after(ESC_POLL_TICK_MS, esc_poll_tick)


# 반복 폴링 시작
root.after(0, window_diagnostic_cleanup_tick)
root.after(AUTO_F2_TICK_MS, auto_f2_tick)
root.after(AUTO_REPEAT_TICK_MS, auto_repeat_tick)
root.after(ESC_POLL_TICK_MS, esc_poll_tick)
root.bind_all("<F5>", on_f5_refresh)

# 초기 계산값 반영
auto_calculate_times()

# 메인 루프
root.mainloop()
