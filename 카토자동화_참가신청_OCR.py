import ctypes, sys
import subprocess

def ensure_admin():
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
    except:
        is_admin = False

    if not is_admin:
        params = subprocess.list2cmdline(sys.argv)
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas", sys.executable, params, None, 1
        )
        sys.exit()

ensure_admin()

import os
import re
import shutil
import pyautogui
import pyperclip
import keyboard
import tkinter as tk
import tkinter.messagebox as msg
import tkinter.simpledialog as simpledialog
from tkinter import ttk
import threading
import datetime
import time
import random

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ============================================================
# 전역 변수 / 경로 설정
# ============================================================

STOP_FLAG = False
RUNNING = False
REFRESH_LOOP_TOKEN = 0
captured_positions = []

BASE_DIR = r"C:\Users\Desktop\자동화"

STEP8_FILE = os.path.join(BASE_DIR, "step8_positions.txt")
TEXT_DETECT_FILE = os.path.join(BASE_DIR, "text_detect_positions.txt")
TIME_FILE = os.path.join(BASE_DIR, "time_settings.txt")
SETTINGS_FILE = os.path.join(BASE_DIR, "extra_settings.txt")
DELAY_FILE = os.path.join(BASE_DIR, "delay_settings.txt")
POSITIONS_FILE = os.path.join(BASE_DIR, "positions.txt")
PARTICIPANTS_FILE = os.path.join(BASE_DIR, "participants.txt")
DEFAULT_PARTICIPANTS = {
    1: [("민용기", "광명테사모")],
    2: [("신명식", "광명테사모"), ("이승민", "공사랑"), ("강동민", "광명서면"), ("고희영", "쥬다스")],
}
PARTICIPANTS = {1: [], 2: []}

driver = None
wait = None
sync_done = False
LAST_MATCHED_ROW_INDEX = None
REFRESH_PAUSED = False
REFRESH_INTERVAL_MINUTES = 10
REFRESH_INTERVAL_JITTER_SECONDS = 10

FOCUS_X, FOCUS_Y = 766, 733
NAV_X, NAV_Y = 100, 60
STEP8_LIST_X, STEP8_LIST_Y = 186, 676
STEP8_PRIMARY_BOX = (130, 640, 240, 740)  # B03 참가신청 감지 박스: left, top, right, bottom
CURRENT_X_OFFSET_PX = 0
CURRENT_Y_OFFSET_PX = 0
LOCK_Y_OFFSET_TO_39 = False

# 운영 중 과도한 로그를 줄이기 위한 디버그 플래그
VERBOSE_STEP8_LOG = False
AUTO_BACKUP_ON_SUCCESS = True
FORCE_STEP8_CLICK_ON_COLOR_TIMEOUT = True

WARMUP_ENABLED = True
WARMUP_OFFSETS_SEC = [300, 240, 180, 120, 10]
# 실전 기본값은 전체화면 캡처다. 테스트가 필요할 때만 아래 플래그를 True로 켠다.
WARMUP_USE_TEST_REGION = False
# 사용자 제공 테스트 좌표: 좌상단(8,233) ~ 우하단(478,375)
WARMUP_TEST_REGION = (8, 233, 470, 142)  # (x, y, width, height)

TEXT_DETECT_COORDS_DIRECT = [
    (80, 772),
    (80, 848),
    (80, 927),
    (80, 1005),
]

TEXT_DETECT_COORDS_PAGEDOWN = [
    (80, 258),
    (80, 331),
    (80, 409),
    (80, 488),
    (80, 572),
    (80, 643),
    (80, 718),
]

# ============================================================
# 로그 함수
# ============================================================

def add_log(msg):
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")

def add_step_log(step_id, title, result, detail=""):
    suffix = f" | {detail}" if detail else ""
    add_log(f"[STEP {step_id}] {title} -> {result}{suffix}")

def add_debug_log(msg):
    if VERBOSE_STEP8_LOG:
        add_log(msg)


def apply_x_offset(x):
    return int(round(x + CURRENT_X_OFFSET_PX))

def apply_y_offset(y):
    return int(round(y + CURRENT_Y_OFFSET_PX))

def run_warmup_probe(label, target_dt, scheduled_dt):
    """예약 직전 지연을 줄이기 위한 가벼운 워밍업(읽기 전용)"""
    started = time.perf_counter()
    now = datetime.datetime.now().strftime("%H:%M:%S.%f")

    capture_ms = None
    pixel_ms = None
    row_text_preview = ""

    try:
        region = WARMUP_TEST_REGION if WARMUP_USE_TEST_REGION else None
        capture_t0 = time.perf_counter()
        img = pyautogui.screenshot(region=region)
        capture_ms = (time.perf_counter() - capture_t0) * 1000.0

        # 작은 샘플 3점만 읽어 화면 상태를 빠르게 워밍업한다.
        px_t0 = time.perf_counter()
        w, h = img.size
        edge_margin = 20
        if w <= edge_margin * 2 or h <= edge_margin * 2:
            edge_margin = 1
        sample_points = [
            (edge_margin, edge_margin),
            (w // 2, h // 2),
            (max(edge_margin, w - edge_margin), max(edge_margin, h - edge_margin)),
        ]
        sampled = []
        for sx, sy in sample_points:
            px = min(max(0, sx), w - 1)
            py = min(max(0, sy), h - 1)
            sampled.append(((px, py), img.getpixel((px, py))))
        pixel_ms = (time.perf_counter() - px_t0) * 1000.0

        # Selenium 연결이 있으면 현재 선택된 부서 감지 좌표 텍스트를 짧게 조회한다.
        detect_coord = get_department_detect_coord(dept_detect_selected.get(), False)
        if detect_coord and detect_coord[0] > 0 and detect_coord[1] > 0:
            row_text_preview = get_row_text_from_viewport_point(detect_coord[0], detect_coord[1])[:80]

        add_log(
            f"[WARMUP] {now} label={label} capture_ms={capture_ms:.1f} "
            f"pixel_ms={pixel_ms:.1f} target={target_dt.strftime('%H:%M:%S')} "
            f"mode={'test-region' if WARMUP_USE_TEST_REGION else 'full-screen'} "
            f"samples={sampled} row='{row_text_preview}'"
        )
    except Exception as e:
        add_log(f"[WARMUP] {now} label={label} result=FAIL reason={e}")
    finally:
        total_ms = (time.perf_counter() - started) * 1000.0
        add_log(f"[WARMUP-END] label={label} total_ms={total_ms:.1f}")

# ============================================================
# 백업 기능 (누락된 함수 복구)
# ============================================================

def create_backup(show_popup=True):
    try:
        current_file = os.path.abspath(__file__)
        folder = os.path.dirname(current_file)

        backup_folder = os.path.join(folder, "backup")
        os.makedirs(backup_folder, exist_ok=True)

        files_to_backup = [
            "step8_positions.txt",
            "text_detect_positions.txt",
            "time_settings.txt",
            "extra_settings.txt",
            "delay_settings.txt",
            "positions.txt"
        ]

        for filename in files_to_backup:
            src = os.path.join(folder, filename)
            if os.path.exists(src):
                shutil.copy2(src, backup_folder)

        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"카토자동화_backup_{timestamp}.py"
        backup_path = os.path.join(backup_folder, backup_name)

        shutil.copy2(current_file, backup_path)

        if show_popup:
            msg.showinfo("백업 완료", f"백업 폴더: backup/\n코드 백업 파일: {backup_name}")
        else:
            add_log(f"자동 백업 완료: backup/{backup_name}")
        return True

    except Exception as e:
        if show_popup:
            msg.showerror("백업 실패", f"오류 발생: {e}")
        else:
            add_log(f"자동 백업 실패: {e}")
        return False

# ============================================================
# UI 시작 (딜레이 변수는 반드시 root 아래에서 생성)
# ============================================================

root = tk.Tk()
root.title("카토 자동화 통합 UI")

def place_window_top_right(width=600, height=1200, margin_x=10, margin_y=0):
    screen_w = root.winfo_screenwidth()
    x = max(0, screen_w - width - margin_x)
    y = max(0, margin_y)
    root.geometry(f"{width}x{height}+{x}+{y}")

place_window_top_right()

# 딜레이 변수 (오류 해결: root 생성 이후에 선언)
delay_step8 = tk.StringVar(value="0.25")
delay_autocomplete = tk.StringVar(value="0.40")
delay_loading = tk.StringVar(value="10")
delay_loop_wait = tk.StringVar(value="0.30")
delay_post_loading = tk.StringVar(value="0.50")
delay_focus_wait = tk.StringVar(value="0.50")

# ============================================================
# 딜레이 저장/불러오기 (수정본)
# ============================================================

def save_delay_settings():
    with open(DELAY_FILE, "w", encoding="utf-8") as f:
        f.write(",".join([
            delay_step8.get(),
            delay_autocomplete.get(),
            delay_loading.get(),
            delay_loop_wait.get(),
            delay_post_loading.get(),
            delay_focus_wait.get(),
        ]))

def load_delay_settings():
    if not os.path.exists(DELAY_FILE):
        return
    with open(DELAY_FILE, "r", encoding="utf-8") as f:
        parts = f.read().strip().split(",")
        if len(parts) >= 3:
            delay_step8.set(parts[0])
            delay_autocomplete.set(parts[1])
            delay_loading.set(parts[2])
        if len(parts) >= 4:
            delay_loop_wait.set(parts[3])
        if len(parts) >= 5:
            delay_post_loading.set(parts[4])
        if len(parts) >= 6:
            delay_focus_wait.set(parts[5])

def get_float_setting(var_obj, default_value):
    try:
        return float(var_obj.get())
    except Exception:
        return float(default_value)

# ============================================================
# Chrome 연결
# ============================================================

def connect_chrome(show_error=True):
    global driver
    try:
        chrome_options = Options()
        chrome_options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
        driver = webdriver.Chrome(options=chrome_options)
        return driver
    except:
        if show_error:
            msg.showerror("Chrome 연결 실패", "Chrome 디버깅 모드가 실행 중인지 확인하세요.")
        return None

def open_kato(show_success_popup=True):
    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    debug_dir = r"C:\ChromeDebug"

    os.system(f'start "" "{chrome_path}" --remote-debugging-port=9222 --user-data-dir="{debug_dir}"')
    time.sleep(1.5)

    global driver, wait
    driver = connect_chrome()
    if driver is None:
        return

    wait = WebDriverWait(driver, 2)

    try:
        driver.get("https://kato.kr")
        if show_success_popup:
            msg.showinfo("KATO 접속 완료", "Chrome 디버깅 모드 실행 + KATO 접속이 완료되었습니다.")
        add_log("KATO 자동 접속 완료")
    except:
        msg.showerror("접속 실패", "Chrome은 열렸지만 KATO 접속에 실패했습니다.")

def auto_connect_on_startup():
    # UI 시작 직후 선택된 경우에만 자동 접속한다.
    if auto_connect_var.get():
        open_kato(show_success_popup=False)

# ============================================================
# Step8 좌표 저장/불러오기 (중복/꼬임 해결)
# ============================================================

def save_step8_positions():
    with open(STEP8_FILE, "w", encoding="utf-8") as f:
        for entry in step8_entries:
            f.write(entry.get() + "\n")

def load_step8_positions():
    if not os.path.exists(STEP8_FILE):
        return

    with open(STEP8_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    # 기존 내용 삭제 (중복 방지)
    for entry in step8_entries:
        entry.delete(0, tk.END)

    # 새 내용 삽입
    for i, line in enumerate(lines):
        if i < len(step8_entries):
            step8_entries[i].insert(0, line.strip())

def refresh_text_detect_coord_cache():
    direct_coords = []
    pagedown_coords = []

    for entry in text_detect_entries_direct:
        value = entry.get().strip()
        try:
            x, y = map(int, value.split(","))
            direct_coords.append((x, y))
        except Exception:
            direct_coords.append((0, 0))

    for entry in text_detect_entries_pagedown:
        value = entry.get().strip()
        try:
            x, y = map(int, value.split(","))
            pagedown_coords.append((x, y))
        except Exception:
            pagedown_coords.append((0, 0))

    TEXT_DETECT_COORDS_DIRECT[:] = direct_coords
    TEXT_DETECT_COORDS_PAGEDOWN[:] = pagedown_coords

def save_text_detect_positions():
    refresh_text_detect_coord_cache()
    with open(TEXT_DETECT_FILE, "w", encoding="utf-8") as f:
        for x, y in TEXT_DETECT_COORDS_DIRECT:
            f.write(f"{x},{y}\n")
        for x, y in TEXT_DETECT_COORDS_PAGEDOWN:
            f.write(f"{x},{y}\n")

def load_text_detect_positions():
    values = []
    if os.path.exists(TEXT_DETECT_FILE):
        with open(TEXT_DETECT_FILE, "r", encoding="utf-8") as f:
            values = [line.strip() for line in f.readlines()]

    default_values = [
        *(f"{x},{y}" for x, y in TEXT_DETECT_COORDS_DIRECT),
        *(f"{x},{y}" for x, y in TEXT_DETECT_COORDS_PAGEDOWN),
    ]

    while len(values) < len(default_values):
        values.append(default_values[len(values)])

    for entry in text_detect_entries_direct + text_detect_entries_pagedown:
        entry.delete(0, tk.END)

    direct_count = len(text_detect_entries_direct)
    for entry, value in zip(text_detect_entries_direct, values[:direct_count]):
        entry.insert(0, value)

    for entry, value in zip(text_detect_entries_pagedown, values[direct_count:direct_count + len(text_detect_entries_pagedown)]):
        entry.insert(0, value)

    refresh_text_detect_coord_cache()


# ============================================================
# 정각 / 새로고침 / 참가자 저장·불러오기 (완성본)
# ============================================================

def save_time_settings():
    with open(TIME_FILE, "w", encoding="utf-8") as f:
        f.write(f"{hour_var.get()},{min_var.get()},{sec_var.get()}")

def load_time_settings():
    if not os.path.exists(TIME_FILE):
        return
    with open(TIME_FILE, "r", encoding="utf-8") as f:
        raw = f.read().strip()
    if not raw:
        return
    parts = raw.split(",")
    if len(parts) >= 3:
        hour_var.set(parts[0])
        min_var.set(parts[1])
        sec_var.set(parts[2])


def save_extra_settings():
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        f.write(",".join([
            sync_hour_var.get(), sync_min_var.get(),
            refresh_start_hour.get(), refresh_start_min.get(),
            refresh_end_hour.get(), refresh_end_min.get(),
            refresh_interval.get(),
            name1_var.get(), name2_var.get(), payer_var.get(), department_var.get(),
            "1" if auto_connect_var.get() else "0",
            club1_var.get().replace(",", ""), club2_var.get().replace(",", "")
        ]))

def load_extra_settings():
    if not os.path.exists(SETTINGS_FILE):
        return
    with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
        parts = f.read().strip().split(",")

    if len(parts) >= 10:
        sync_hour_var.set(parts[0])
        sync_min_var.set(parts[1])
        refresh_start_hour.set(parts[2])
        refresh_start_min.set(parts[3])
        refresh_end_hour.set(parts[4])
        refresh_end_min.set(parts[5])
        refresh_interval.set(parts[6])
        name1_var.set(parts[7])
        name2_var.set(parts[8])
        payer_var.set(parts[9])
        if len(parts) >= 11:
            department_var.set(parts[10])
        if len(parts) >= 12:
            auto_connect_var.set(parts[11].strip().lower() in ("1", "true", "yes", "on"))
        if len(parts) >= 13:
            club1_var.set(parts[12])
        if len(parts) >= 14:
            club2_var.set(parts[13])

# ============================================================
# 참가자(이름/클럽) 목록 관리
# ============================================================

def load_participants():
    """participants.txt(구분,이름,클럽명)를 읽는다. 파일이 없으면 기본값으로 생성한다."""
    data = {1: [], 2: []}
    if not os.path.exists(PARTICIPANTS_FILE):
        PARTICIPANTS.update({k: list(v) for k, v in DEFAULT_PARTICIPANTS.items()})
        save_participants()
        return
    try:
        with open(PARTICIPANTS_FILE, "r", encoding="utf-8") as f:
            for line in f:
                parts = [p.strip() for p in line.strip().split(",")]
                if len(parts) < 3 or parts[0] not in ("1", "2") or not parts[1]:
                    continue
                item = (parts[1], parts[2])
                if item not in data[int(parts[0])]:
                    data[int(parts[0])].append(item)
    except Exception as e:
        add_log(f"참가자명/파트너명 목록 로드 실패: {e}")
        data = {k: list(v) for k, v in DEFAULT_PARTICIPANTS.items()}
    PARTICIPANTS.update(data)

def save_participants():
    with open(PARTICIPANTS_FILE, "w", encoding="utf-8") as f:
        for group in (1, 2):
            for name, club in PARTICIPANTS[group]:
                f.write(f"{group},{name},{club}\n")

def _participant_vars(group):
    return (name1_var, club1_var) if group == 1 else (name2_var, club2_var)

def refresh_participant_ui(group, prefer=None):
    """목록 변경/선택 후 이름·클럽 콤보박스를 갱신하고 선택 상태를 보정한다."""
    name_var, club_var = _participant_vars(group)
    name_cb, club_cb = participant_combos[group]
    items = PARTICIPANTS[group]
    names = []
    for n, _c in items:
        if n not in names:
            names.append(n)

    name, club = prefer if prefer else (name_var.get().strip(), club_var.get().strip())
    if name not in names:
        name = names[0] if names else ""
    clubs = [c for n, c in items if n == name]
    if club not in clubs:
        club = clubs[0] if clubs else ""

    name_cb["values"] = names
    club_cb["values"] = clubs
    name_var.set(name)
    club_var.set(club)

def on_participant_name_selected(group):
    name_var, club_var = _participant_vars(group)
    clubs = [c for n, c in PARTICIPANTS[group] if n == name_var.get()]
    club_var.set(clubs[0] if clubs else "")
    refresh_participant_ui(group)

def on_participant_club_selected(group):
    refresh_participant_ui(group)

def prompt_participant(title, name="", club=""):
    """공용 입력창. (이름, 클럽명) 또는 취소 시 None."""
    result = {}
    win = tk.Toplevel(root)
    win.title(title)
    win.transient(root)
    win.resizable(False, False)
    name_v = tk.StringVar(value=name)
    club_v = tk.StringVar(value=club)
    tk.Label(win, text="이름").grid(row=0, column=0, padx=8, pady=6)
    name_e = tk.Entry(win, textvariable=name_v, width=22)
    name_e.grid(row=0, column=1, padx=8, pady=6)
    tk.Label(win, text="클럽명").grid(row=1, column=0, padx=8, pady=6)
    tk.Entry(win, textvariable=club_v, width=22).grid(row=1, column=1, padx=8, pady=6)

    def _ok(*_):
        result["v"] = (name_v.get(), club_v.get())
        win.destroy()

    btns = tk.Frame(win)
    btns.grid(row=2, column=0, columnspan=2, pady=8)
    tk.Button(btns, text="확인", width=8, command=_ok).pack(side="left", padx=4)
    tk.Button(btns, text="취소", width=8, command=win.destroy).pack(side="left", padx=4)
    win.bind("<Return>", _ok)
    win.bind("<Escape>", lambda _e: win.destroy())
    name_e.focus_set()
    win.grab_set()
    root.wait_window(win)
    return result.get("v")

def _participant_label(group):
    return "참가자명" if group == 1 else "파트너명"

def _participant_edit_allowed():
    if RUNNING:
        msg.showwarning("실행 중", "자동화 실행 중에는 참가자명/파트너명 목록을 수정할 수 없습니다.")
        return False
    return True

def _clean_participant(name, club):
    return name.replace(",", "").strip(), club.replace(",", "").strip()

def _selected_participant(group):
    name_var, club_var = _participant_vars(group)
    item = (name_var.get().strip(), club_var.get().strip())
    return item if item in PARTICIPANTS[group] else None

def add_participant(group):
    if not _participant_edit_allowed():
        return
    value = prompt_participant(f"{_participant_label(group)} 추가")
    if value is None:
        return
    name, club = _clean_participant(*value)
    if not name or not club:
        msg.showwarning("입력 오류", "이름과 클럽명을 모두 입력하세요.")
        return
    if (name, club) in PARTICIPANTS[group]:
        msg.showinfo("중복", f"이미 등록된 항목입니다: {name} / {club}")
        return
    PARTICIPANTS[group].append((name, club))
    save_participants()
    refresh_participant_ui(group, prefer=(name, club))

def edit_participant(group):
    if not _participant_edit_allowed():
        return
    current = _selected_participant(group)
    if current is None:
        msg.showwarning("선택 없음", "수정할 항목을 먼저 선택하세요.")
        return
    value = prompt_participant(f"{_participant_label(group)} 수정", current[0], current[1])
    if value is None:
        return
    name, club = _clean_participant(*value)
    if not name or not club:
        msg.showwarning("입력 오류", "이름과 클럽명을 모두 입력하세요.")
        return
    items = PARTICIPANTS[group]
    if (name, club) != current and (name, club) in items:
        msg.showinfo("중복", f"이미 등록된 항목입니다: {name} / {club}")
        return
    items[items.index(current)] = (name, club)
    save_participants()
    refresh_participant_ui(group, prefer=(name, club))

def delete_participant(group):
    if not _participant_edit_allowed():
        return
    current = _selected_participant(group)
    if current is None:
        msg.showwarning("선택 없음", "삭제할 항목을 먼저 선택하세요.")
        return
    if not msg.askyesno("삭제 확인", f"{_participant_label(group)}에서 삭제할까요?\n{current[0]} / {current[1]}"):
        return
    PARTICIPANTS[group].remove(current)
    save_participants()
    name_var, club_var = _participant_vars(group)
    name_var.set("")
    club_var.set("")
    refresh_participant_ui(group)

def validate_participants_selected():
    if not name1_var.get().strip() or not name2_var.get().strip():
        msg.showwarning("입력 필요", "참가자명/파트너명 이름이 비어 있습니다. 항목을 추가/선택하세요.")
        return False
    return True

# ============================================================
# 좌표 저장/불러오기 (완성본)
# ============================================================

def save_positions():
    with open(POSITIONS_FILE, "w", encoding="utf-8") as f:
        for name, x, y in captured_positions:
            f.write(f"{name},{x},{y}\n")

def load_positions():
    if not os.path.exists(POSITIONS_FILE):
        return

    with open(POSITIONS_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()

    # 기존 목록 초기화
    captured_positions.clear()
    listbox.delete(0, "end")

    # 새 목록 로드
    for line in lines:
        name, x, y = line.strip().split(",")
        captured_positions.append((name, int(x), int(y)))
        listbox.insert("end", f"{name} ({x}, {y})")

def delete_selected_position():
    sel = listbox.curselection()
    if not sel:
        return
    idx = sel[0]
    captured_positions.pop(idx)
    save_positions()
    load_positions()

def delete_all_positions():
    captured_positions.clear()
    save_positions()
    load_positions()

def move_to_selected_position():
    sel = listbox.curselection()
    if not sel:
        return
    idx = sel[0]
    _, x, y = captured_positions[idx]
    pyautogui.moveTo(x, y, duration=0.3)

# ============================================================
# PC 시간 동기화
# ============================================================

def sync_pc_time():
    os.system("w32tm /resync")
    add_log("PC 시간 인터넷 동기화 완료")
    status.set("PC 시간 인터넷 동기화 완료")

def check_sync_time():
    def _check():
        global sync_done
        if sync_done:
            return

        now = datetime.datetime.now()
        try:
            sync_time = datetime.datetime.strptime(
                f"{sync_hour_var.get()}:{sync_min_var.get()}:00",
                "%H:%M:%S"
            ).replace(year=now.year, month=now.month, day=now.day)
        except ValueError:
            status.set("동기화 시간 형식 오류")
            return

        if now >= sync_time:
            sync_pc_time()
            sync_done = True
        else:
            root.after(1000, _check)

    root.after(1000, _check)

# ============================================================
# 자동 계산 기능
# ============================================================

def auto_calculate_times():
    try:
        h = int(hour_var.get())
        m = int(min_var.get())
    except:
        return

    sync_time = datetime.datetime(2024, 1, 1, h, m) - datetime.timedelta(minutes=5)
    sync_hour_var.set(sync_time.hour)
    sync_min_var.set(sync_time.minute)

    end_time = datetime.datetime(2024, 1, 1, h, m) - datetime.timedelta(minutes=10)
    refresh_end_hour.set(end_time.hour)
    refresh_end_min.set(end_time.minute)
    refresh_interval.set("10")

    now = datetime.datetime.now()
    refresh_start_hour.set(now.hour)
    refresh_start_min.set(now.minute)

def get_refresh_schedule_from_reservation(now_dt=None):
    """예약 시작 시각 기준으로 새로고침 스케줄을 계산한다.
    - 시작: 현재 시각
    - 종료: 예약 시작 10분 전
    - 간격: 10분
    """
    if now_dt is None:
        now_dt = datetime.datetime.now()

    hour = int(hour_var.get())
    minute = int(min_var.get())
    second = int(sec_var.get())

    reservation_dt = datetime.datetime(
        now_dt.year,
        now_dt.month,
        now_dt.day,
        hour,
        minute,
        second,
    )
    if reservation_dt < now_dt:
        reservation_dt += datetime.timedelta(days=1)

    refresh_end_dt = reservation_dt - datetime.timedelta(minutes=10)
    refresh_interval_min = REFRESH_INTERVAL_MINUTES
    return now_dt, refresh_end_dt, refresh_interval_min

# ============================================================
# 로딩 감지 (완성본)
# ============================================================

def wait_loading_done_auto():
    x, y = 95, 63
    loading_rgb = (199, 199, 199)
    try:
        timeout_sec = float(delay_loading.get())
    except Exception:
        timeout_sec = 30.0
    start_time = time.time()

    # 지정 색상(로딩 색상)이 사라질 때까지 0.01초 단위로 확인한다.
    while True:
        r, g, b = pyautogui.pixel(x, y)
        if (r, g, b) != loading_rgb:
            add_log(f"로딩 완료 감지: coord=({x},{y}), rgb=({r},{g},{b})")
            break

        if (time.time() - start_time) >= timeout_sec:
            add_log(
                f"로딩 감지 타임아웃 {timeout_sec:.0f}초: coord=({x},{y}), "
                f"rgb=({r},{g},{b}) - 다음 단계 진행"
            )
            break

        time.sleep(0.01)

    # 로딩 완료 직후 UI 안정화 대기
    time.sleep(get_float_setting(delay_post_loading, 0.5))

def detect_loading_once_auto():
    """로딩 완료 색상을 짧게 감지만 하고 다음 단계로 진행한다."""
    x, y = 95, 63
    loading_rgb = (199, 199, 199)
    r, g, b = pyautogui.pixel(x, y)
    loading_visible = (r, g, b) == loading_rgb

    if loading_visible:
        add_log(f"로딩 진행 중 감지: coord=({x},{y}), rgb=({r},{g},{b})")
    else:
        add_log(f"로딩 완료 상태 감지: coord=({x},{y}), rgb=({r},{g},{b})")


# ============================================================
# 자동완성 기능
# ============================================================

def auto_select_with_hover(start_x, start_y):
    timeout = 5
    start_time = time.time()

    y1 = start_y
    y2 = start_y + 5
    toggle = True

    while time.time() - start_time < timeout:
        y = y1 if toggle else y2

        r, g, b = pyautogui.pixel(start_x, y)
        if (r, g, b) == (0, 127, 255):
            pyautogui.press("enter")
            time.sleep(float(delay_autocomplete.get()))
            pyautogui.press("tab")
            return

        pyautogui.moveTo(start_x, y, duration=float(delay_autocomplete.get()))
        time.sleep(float(delay_autocomplete.get()))
        toggle = not toggle

    pyautogui.press("enter")
    time.sleep(float(delay_autocomplete.get()))
    pyautogui.press("tab")

def is_driver_alive(instance):
    try:
        if instance is None:
            return False
        instance.execute_script("return document.readyState")
        return True
    except Exception:
        return False

def ensure_dom_driver_connected():
    """DOM 자동완성 선택 전에 Selenium 연결을 보장한다."""
    global driver, wait
    if is_driver_alive(driver):
        return True

    driver = None

    # 1차: 조용히 기존 디버깅 세션에 연결 시도
    driver = connect_chrome(show_error=False)
    if driver is None:
        add_log("DOM 연결: 기존 디버깅 세션 미연결, Chrome 디버깅 실행 시도")
        # 2차: 디버깅 크롬을 자동 실행 후 재연결 시도
        chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
        debug_dir = r"C:\ChromeDebug"
        try:
            os.system(f'start "" "{chrome_path}" --remote-debugging-port=9222 --user-data-dir="{debug_dir}"')
        except Exception:
            return False

        for _ in range(30):
            time.sleep(0.5)
            driver = connect_chrome(show_error=False)
            if driver is not None:
                break

    if not is_driver_alive(driver):
        driver = None
        return False

    wait = WebDriverWait(driver, 2)
    add_log("DOM 연결: Selenium driver 연결 성공")
    return True

AUTOCOMPLETE_OCR_BOX = (18, 699, 609, 1028)  # left, top, right, bottom (y는 apply_y_offset 적용)
AUTOCOMPLETE_OCR_INTERVAL_SEC = 0.5
AUTOCOMPLETE_OCR_TIMEOUT_SEC = 10.0

def _ocr_lines_in_box(box, save_path=None):
    """박스를 캡처해 OCR하고 줄별 (정규화 텍스트, 화면 중심 x, y, 글자별 x구간)을 반환한다."""
    left, top, right, bottom = box
    image = pyautogui.screenshot(region=(left, top, right - left, bottom - top))
    if save_path:
        try:
            image.save(save_path)
        except Exception as e:
            add_log(f"OCR 디버그 이미지 저장 실패: {e}")
    if OCR_SCALE != 1:
        image = image.resize((image.width * OCR_SCALE, image.height * OCR_SCALE))
    _text, boxes = _ocr_recognize_layout(image)
    grouped = {}
    for b in boxes:
        grouped.setdefault(b["line"], []).append(b)

    lines = []
    for words in grouped.values():
        words.sort(key=lambda b: b["rect"][0])
        norm = ""
        spans = []
        for w in words:
            wn = _ocr_norm(w["text"])
            if not wn:
                continue
            wx, _wy, ww, _wh = w["rect"]
            cw = ww / len(wn)
            for k, ch in enumerate(wn):
                spans.append((wx + k * cw, wx + (k + 1) * cw))
            norm += wn
        if not norm:
            continue
        x0 = min(w["rect"][0] for w in words)
        x1 = max(w["rect"][0] + w["rect"][2] for w in words)
        cy = sum(w["rect"][1] + w["rect"][3] / 2 for w in words) / len(words)
        lines.append((
            norm,
            int(round((x0 + x1) / 2 / OCR_SCALE + left)),
            int(round(cy / OCR_SCALE + top)),
            [(a / OCR_SCALE + left, b / OCR_SCALE + left) for a, b in spans],
        ))
    return lines

def _fuzzy_find(text, target, min_ratio=0.75):
    """text 안에서 target과 일치하는 구간을 찾아 (start, length, ratio)를 반환한다.
    정확히 포함되면 ratio=1.0, 아니면 글자 1개 오차 수준의 유사 구간(difflib)을 허용한다."""
    if not target:
        return None
    idx = text.find(target)
    if idx >= 0:
        return idx, len(target), 1.0
    if len(target) < 3:
        return None
    if len(target) == 3:
        # 3글자는 같은 길이에서 글자 1개 오인식까지만 허용
        for start in range(0, len(text) - 2):
            if sum(a == b for a, b in zip(text[start:start + 3], target)) >= 2:
                return start, 3, 0.67
        return None
    import difflib
    best = None
    for size in (len(target), len(target) - 1, len(target) + 1):
        for start in range(0, len(text) - size + 1):
            ratio = difflib.SequenceMatcher(None, text[start:start + size], target).ratio()
            if ratio >= min_ratio and (best is None or ratio > best[2]):
                best = (start, size, ratio)
    return best

def _match_participant_line(ln, name_n, club_n):
    """이름과 클럽명을 모두 만족하는 줄이면 (정확여부, 점수, 클릭 구간 start, 길이)를 반환한다."""
    nm = _fuzzy_find(ln[0], name_n) if name_n else (0, 0, 1.0)
    cm = _fuzzy_find(ln[0], club_n) if club_n else (0, 0, 1.0)
    if nm is None or cm is None:
        return None
    pos = cm if club_n else nm
    return (nm[2] == 1.0 and cm[2] == 1.0, nm[2] + cm[2], pos[0], pos[1])

def select_autocomplete_by_ocr(name, club, label):
    """붙여넣기 후 0.5초마다 최대 10초간 OCR로 이름과 클럽명을 모두 만족하는 줄(오인식 1글자 허용)을 찾아 클럽명 위치를 클릭한다.
    클릭하면 True, STOP_FLAG면 False, 시간 초과면 RuntimeError."""
    name_n = _ocr_norm(name)
    club_n = _ocr_norm(club)
    box = (
        AUTOCOMPLETE_OCR_BOX[0], apply_y_offset(AUTOCOMPLETE_OCR_BOX[1]),
        AUTOCOMPLETE_OCR_BOX[2], apply_y_offset(AUTOCOMPLETE_OCR_BOX[3]),
    )
    attempts = max(1, int(round(AUTOCOMPLETE_OCR_TIMEOUT_SEC / AUTOCOMPLETE_OCR_INTERVAL_SEC)))
    stamp = datetime.datetime.now().strftime("%H%M%S")
    add_log(f"{label} OCR 탐색 시작: name={name_n}, club={club_n}, box={box}")

    for n in range(1, attempts + 1):
        if STOP_FLAG:
            return False
        debug_path = None
        if n in (1, attempts):
            debug_path = os.path.join(BASE_DIR, f"ocr_debug_{label}_{stamp}_{n}.png")
        try:
            lines = _ocr_lines_in_box(box, debug_path)
        except Exception as e:
            add_log(f"{label} OCR 오류({n}/{attempts}): {e}")
            lines = []

        scored = []
        for ln in lines:
            m = _match_participant_line(ln, name_n, club_n)
            if m and (name_n or club_n):
                scored.append((ln, m))
        scored.sort(key=lambda t: (not t[1][0], -t[1][1], t[0][2]))
        found, fm = scored[0] if scored else (None, None)

        if n in (1, attempts) or n % 4 == 1:
            add_log(f"{label} OCR lines({n}/{attempts}) box={box}: {[ln[0] for ln in lines]}" + (f" 이미지={debug_path}" if debug_path else ""))
        if found:
            # 클럽명 글자 구간의 중심 x를 클릭 (OCR 단어 폭을 글자 수로 균등 분할해 추정)
            spans = found[3][fm[2]:fm[2] + fm[3]]
            px = int(round((spans[0][0] + spans[-1][1]) / 2)) if spans else found[1]
            py = found[2]
            add_log(f"{label} OCR 감지({n}/{attempts}): exact={fm[0]}, score={fm[1]:.2f}, text={found[0]}, click=({px},{py}), lines={[ln[0] for ln in lines]}")
            pyautogui.moveTo(px, py, duration=0.2)
            pyautogui.moveTo(px + 2, py + 1, duration=0.05)
            pyautogui.moveTo(px, py, duration=0.05)
            time.sleep(0.15)
            pyautogui.click(px, py)
            time.sleep(0.4)
            try:
                still = [ln for ln in _ocr_lines_in_box(box)
                         if _match_participant_line(ln, name_n, club_n) and abs(ln[2] - py) <= 6]
            except Exception:
                still = []
            if still and not STOP_FLAG:
                add_log(f"{label} 목록 잔존 - 재클릭")
                pyautogui.moveTo(px + 1, py, duration=0.1)
                time.sleep(0.15)
                pyautogui.click(px, py)
            time.sleep(0.5)
            return True

        time.sleep(AUTOCOMPLETE_OCR_INTERVAL_SEC)

    raise RuntimeError(f"클럽명 미감지: name='{name}', club='{club}', box={box}, {AUTOCOMPLETE_OCR_TIMEOUT_SEC:.0f}초 초과 (ocr_debug_*.png 확인)")

DOM_AUTOCOMPLETE_JS = r"""
const nameN = arguments[0];
const clubN = arguments[1];
const clubRaw = arguments[2];
const browserLeft = window.screenX;
const browserTop = window.screenY + (window.outerHeight - window.innerHeight);
const norm = (s) => (s || '').replace(/[\s\[\]\(\)\u3010\u3011]/g, '');
if (!nameN && !clubN) return { ok: false, count: 0, cands: [] };

function visible(el) {
    const st = window.getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden' || Number(st.opacity || 1) === 0) return false;
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return false;
    return r.bottom > 0 && r.right > 0 && r.top < window.innerHeight && r.left < window.innerWidth;
}
function matches(el) {
    const tag = el.tagName;
    if (['INPUT', 'TEXTAREA', 'SELECT', 'SCRIPT', 'STYLE', 'NOSCRIPT'].includes(tag)) return false;
    const raw = (el.innerText || el.textContent || '').trim();
    if (!raw || raw.length > 40) return false;
    const t = norm(raw);
    if (nameN && !t.includes(nameN)) return false;
    if (clubN && !t.includes(clubN)) return false;
    return true;
}

const cands = [];
for (const el of Array.from(document.body.querySelectorAll('*'))) {
    if (!matches(el) || !visible(el)) continue;
    let childHit = false;
    for (const ch of Array.from(el.children)) {
        if (matches(ch) && visible(ch)) { childHit = true; break; }
    }
    if (childHit) continue;

    const raw = (el.innerText || el.textContent || '').trim();
    const t = norm(raw);
    let rect = el.getBoundingClientRect();
    let part = false;
    if (clubRaw) {
        try {
            const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
            let node;
            while ((node = walker.nextNode())) {
                const idx = node.textContent.indexOf(clubRaw);
                if (idx >= 0) {
                    const rg = document.createRange();
                    rg.setStart(node, idx);
                    rg.setEnd(node, idx + clubRaw.length);
                    const rr = rg.getBoundingClientRect();
                    if (rr.width > 1 && rr.height > 1) { rect = rr; part = true; }
                    break;
                }
            }
        } catch (e) {}
    }
    cands.push({
        x: Math.round(browserLeft + rect.left + rect.width / 2),
        y: Math.round(browserTop + rect.top + rect.height / 2),
        text: raw,
        exact: (t === nameN + clubN || t === clubN + nameN),
        part: part
    });
}
if (cands.length === 0) return { ok: false, count: 0, cands: [] };
cands.sort((a, b) => (a.exact === b.exact ? 0 : (a.exact ? -1 : 1)) || a.y - b.y || a.x - b.x);
return { ok: true, count: cands.length, first: cands[0], cands: cands.slice(0, 5).map(c => c.text) };
"""

def _dom_driver_for_autocomplete():
    """Chrome 자동 실행 없이 이미 열린 디버깅 세션만 사용한다. 없으면 None."""
    global driver
    if is_driver_alive(driver):
        return driver
    try:
        driver = connect_chrome(show_error=False)
    except Exception:
        driver = None
    return driver if is_driver_alive(driver) else None

def _dom_find_autocomplete(name_n, club_n, club_raw):
    return driver.execute_script(DOM_AUTOCOMPLETE_JS, name_n, club_n, club_raw) or {}

def select_autocomplete_by_dom(name, club, label):
    """DOM에서 이름+클럽명이 모두 있는 가장 안쪽 요소를 찾아 클릭한다.
    클릭하면 True, 미감지/드라이버 오류면 False(호출측이 OCR로 대체), STOP_FLAG면 None."""
    name_n = re.sub(r"[\s\[\]\(\)]", "", name)
    club_n = re.sub(r"[\s\[\]\(\)]", "", club)
    if _dom_driver_for_autocomplete() is None:
        add_log(f"{label} DOM 미연결 -> OCR 대체")
        return False

    attempts = max(1, int(round(AUTOCOMPLETE_OCR_TIMEOUT_SEC / AUTOCOMPLETE_OCR_INTERVAL_SEC)))
    for n in range(1, attempts + 1):
        if STOP_FLAG:
            return None
        try:
            res = _dom_find_autocomplete(name_n, club_n, club)
        except Exception as e:
            add_log(f"{label} DOM 오류({n}/{attempts}) -> OCR 대체: {e}")
            return False

        if res.get("ok"):
            first = res["first"]
            px, py = int(first["x"]), int(first["y"])
            add_log(f"{label} DOM 감지({n}/{attempts}): text={first.get('text')}, exact={first.get('exact')}, click=({px},{py}), cands={res.get('cands')}")
            pyautogui.moveTo(px, py, duration=0.2)
            pyautogui.moveTo(px + 2, py + 1, duration=0.05)
            pyautogui.moveTo(px, py, duration=0.05)
            time.sleep(0.15)
            pyautogui.click(px, py)
            time.sleep(0.4)
            try:
                again = _dom_find_autocomplete(name_n, club_n, club)
                still = again.get("ok") and abs(int(again["first"]["y"]) - py) <= 6 and again["first"].get("text") == first.get("text")
            except Exception:
                still = False
            if still and not STOP_FLAG:
                add_log(f"{label} DOM 목록 잔존 - 재클릭")
                pyautogui.moveTo(px + 1, py, duration=0.1)
                time.sleep(0.15)
                pyautogui.click(px, py)
            time.sleep(0.5)
            return True

        time.sleep(AUTOCOMPLETE_OCR_INTERVAL_SEC)

    add_log(f"{label} DOM 미감지({AUTOCOMPLETE_OCR_TIMEOUT_SEC:.0f}초) -> OCR 대체")
    return False

def focus_participant_by_blank_tab():
    """C03: 빈공간(880,230) 클릭 -> 0.5초 -> Tab 1회 -> 0.5초."""
    add_step_log("C03", "참가자명 포커스", "START", "빈공간 (880,230) 클릭")
    pyautogui.click(880, 230)
    time.sleep(0.5)
    if STOP_FLAG:
        return
    pyautogui.press("tab")
    time.sleep(0.5)
    add_step_log("C03", "참가자명 포커스", "OK", "클릭 -> 0.5초 -> Tab 1회 -> 0.5초 완료")

def select_autocomplete_dom_then_ocr(name, club, label):
    result = select_autocomplete_by_dom(name, club, label)
    if result is None:
        return False
    if result:
        add_log(f"{label} 자동완성 선택 성공: DOM")
        return True
    ok = select_autocomplete_by_ocr(name, club, label)
    if ok:
        add_log(f"{label} 자동완성 선택 성공: OCR")
    return ok

def action_min_yonggi_final():
    pyperclip.copy(name1_var.get())
    time.sleep(0.5)
    pyautogui.hotkey("ctrl", "v")
    select_autocomplete_dom_then_ocr(name1_var.get().strip(), club1_var.get().strip(), "참가자명")

def action_shin_myeongsik():
    pyperclip.copy(name2_var.get())
    time.sleep(0.5)
    pyautogui.hotkey("ctrl", "v")
    select_autocomplete_dom_then_ocr(name2_var.get().strip(), club2_var.get().strip(), "파트너명")

def action_min_yonggi_payment():
    pyperclip.copy(payer_var.get())
    pyautogui.hotkey("ctrl", "v")
    time.sleep(float(delay_autocomplete.get()))

def action_department_input():
    pyperclip.copy(department_var.get())
    pyautogui.hotkey("ctrl", "v")
    time.sleep(float(delay_autocomplete.get()))

def fill_contact_and_payer_dom():
        """대표 연락처/입금자명을 DOM에 직접 입력한다. 성공 시 True."""
        if driver is None:
                return False

        payer_name = payer_var.get().strip()
        script = r"""
        const phoneMid = arguments[0];
        const phoneLast = arguments[1];
        const payer = arguments[2];

        function findRowByLabel(labelText) {
            const rows = Array.from(document.querySelectorAll('tr'));
            for (const row of rows) {
                const head = row.querySelector('th, td');
                const text = (head?.innerText || '').replace(/\s+/g, '');
                if (text.includes(labelText.replace(/\s+/g, ''))) {
                    return row;
                }
            }
            return null;
        }

        function setValue(el, value) {
            if (!el) return false;
            el.focus();

            if (el.tagName === 'SELECT') {
                const opts = Array.from(el.options || []);
                const matched = opts.find(o => o.value === value || (o.textContent || '').trim() === value);
                if (matched) {
                    el.value = matched.value;
                } else {
                    el.value = value;
                }
            } else {
                el.value = '';
                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.value = value;
            }

            el.dispatchEvent(new Event('input', { bubbles: true }));
            el.dispatchEvent(new Event('change', { bubbles: true }));
            el.dispatchEvent(new Event('blur', { bubbles: true }));
            return true;
        }

        const result = {
            phone: false,
            payer: false,
            phoneRowFound: false,
            payerRowFound: false
        };

        const phoneRow = findRowByLabel('대표연락처');
        if (phoneRow) {
            result.phoneRowFound = true;
            const select = phoneRow.querySelector('select');
            const inputs = Array.from(phoneRow.querySelectorAll('input[type="text"], input[type="tel"], input[type="number"], input:not([type])'));

            let ok = true;
            if (select) {
                ok = setValue(select, '010') && ok;
            }

            if (inputs.length >= 2) {
                ok = setValue(inputs[0], phoneMid) && ok;
                ok = setValue(inputs[1], phoneLast) && ok;
            } else {
                ok = false;
            }

            result.phone = ok;
        }

        const payerRow = findRowByLabel('입금자명');
        if (payerRow) {
            result.payerRowFound = true;
            const payerInput = payerRow.querySelector('input[type="text"], input:not([type]), textarea');
            result.payer = setValue(payerInput, payer);
        }

        return result;
        """

        try:
                res = driver.execute_script(script, "6229", "2975", payer_name) or {}
                phone_ok = bool(res.get("phone"))
                payer_ok = bool(res.get("payer"))
                if phone_ok and payer_ok:
                        add_log("연락처/입금자 DOM 입력 성공")
                        return True

                add_log(
                        "연락처/입금자 DOM 입력 부분실패: "
                        f"phone_ok={phone_ok}, payer_ok={payer_ok}, "
                        f"phone_row={res.get('phoneRowFound')}, payer_row={res.get('payerRowFound')}"
                )
                return False
        except Exception as e:
                add_log(f"연락처/입금자 DOM 입력 예외: {e}")
                return False

def fill_contact_and_payer_with_fallback():
        """DOM 직접입력을 우선 시도하고, 실패 시 기존 탭 기반 키보드 입력으로 폴백한다."""
        if fill_contact_and_payer_dom():
                if receive_mode.get() == "RECEIVE":
                        time.sleep(float(delay_autocomplete.get()))
                        pyautogui.press("tab")
                        time.sleep(float(delay_autocomplete.get()))
                        pyautogui.press("tab")
                time.sleep(float(delay_autocomplete.get()))
                return

        time.sleep(float(delay_autocomplete.get()))
        pyautogui.write("0")
        time.sleep(float(delay_autocomplete.get()))
        pyautogui.press("tab")
        time.sleep(float(delay_autocomplete.get()))
        pyautogui.write("6229")
        time.sleep(float(delay_autocomplete.get()))
        pyautogui.press("tab")
        time.sleep(float(delay_autocomplete.get()))
        pyautogui.write("2975")
        time.sleep(float(delay_autocomplete.get()))
        pyautogui.press("tab")
        time.sleep(float(delay_autocomplete.get()))
        action_min_yonggi_payment()
        pyautogui.press("tab")
        time.sleep(float(delay_autocomplete.get()))
        pyautogui.press("tab")
        time.sleep(float(delay_autocomplete.get()))

def should_skip_one_input():
    dept = department_var.get().strip()
    return dept in ("개나리부", "챌린저부")

def get_department_detect_coord(step8_idx=None, did_pagedown=False):
    # 부서 감지 좌표는 별도 선택값을 우선 사용하고, 없으면 Step8 선택값을 따른다.
    if step8_idx is None:
        idx = dept_detect_selected.get()
    else:
        idx = step8_idx

    if 0 <= idx < len(TEXT_DETECT_COORDS_DIRECT):
        return TEXT_DETECT_COORDS_DIRECT[idx]

    local_idx = idx - len(TEXT_DETECT_COORDS_DIRECT)
    if 0 <= local_idx < len(TEXT_DETECT_COORDS_PAGEDOWN):
        return TEXT_DETECT_COORDS_PAGEDOWN[local_idx]

    return None

def get_row_text_from_viewport_point(x, y):
    if driver is None:
        return ""

    script = """
    const screenX = arguments[0];
    const screenY = arguments[1];
    const browserLeft = window.screenX;
    const browserTop = window.screenY + (window.outerHeight - window.innerHeight);
    const viewportX = Math.round(screenX - browserLeft);
    const viewportY = Math.round(screenY - browserTop);
    const el = document.elementFromPoint(viewportX, viewportY);
    if (!el) {
        return "";
    }
    const row = el.closest('tr');
    const text = row ? row.innerText : el.innerText;
    return (text || "").trim();
    """
    try:
        return driver.execute_script(script, x, y) or ""
    except Exception:
        return ""

def get_row_element_from_viewport_point(x, y):
    if driver is None:
        return None

    script = """
    const screenX = arguments[0];
    const screenY = arguments[1];
    const browserLeft = window.screenX;
    const browserTop = window.screenY + (window.outerHeight - window.innerHeight);
    const viewportX = Math.round(screenX - browserLeft);
    const viewportY = Math.round(screenY - browserTop);
    const el = document.elementFromPoint(viewportX, viewportY);
    if (!el) {
        return null;
    }
    return el.closest('tr');
    """
    try:
        return driver.execute_script(script, x, y)
    except Exception:
        return None

def get_candidate_rows():
    """참가신청/접수마감 상태와 무관하게 참가목록이 있는 행을 수집한다."""
    if driver is None:
        return []

    try:
        rows = driver.find_elements(
            By.XPATH,
            "//tr[.//*[contains(normalize-space(.), '참가목록')]]"
        )
        if not rows:
            return []

        visible_rows = [r for r in rows if r.is_displayed()]
        return visible_rows if visible_rows else rows
    except Exception:
        return []

def click_step8_participation_by_detect_row(did_pagedown=False):
    """부서 감지 좌표가 가리키는 같은 행에서 참가신청 버튼/텍스트를 직접 클릭한다."""
    if driver is None:
        return False

    detect_coord = get_department_detect_coord(dept_detect_selected.get(), did_pagedown)
    if not detect_coord:
        return False

    x = apply_x_offset(detect_coord[0])
    y = apply_y_offset(detect_coord[1])

    script = """
    const screenX = arguments[0];
    const screenY = arguments[1];
    const browserLeft = window.screenX;
    const browserTop = window.screenY + (window.outerHeight - window.innerHeight);
    const viewportX = Math.round(screenX - browserLeft);
    const viewportY = Math.round(screenY - browserTop);

    const base = document.elementFromPoint(viewportX, viewportY);
    if (!base) return { ok: false, reason: 'no-element' };

    const row = base.closest('tr');
    if (!row) return { ok: false, reason: 'no-row' };

    const targets = Array.from(row.querySelectorAll('a,button,[role="button"],td,span,div'));
    const keywords = ['참가자신청', '참가자 신청', '참가신청'].map(s => s.replace(/\\s+/g, ''));

    for (const el of targets) {
        const raw = (el.innerText || el.textContent || '').trim();
        const normalized = raw.replace(/\\s+/g, '');
        if (!normalized) continue;
        if (!keywords.some(k => normalized.includes(k))) continue;

        const r = el.getBoundingClientRect();
        if (r.width < 4 || r.height < 4) continue;

        el.click();
        return { ok: true, text: raw.slice(0, 80) };
    }

    return { ok: false, reason: 'no-participation-cell' };
    """

    try:
        result = driver.execute_script(script, x, y)
        if result and result.get("ok"):
            add_log(
                f"Step8 행기반 클릭 성공: detect_coord=({x},{y}), text={result.get('text', '')}"
            )
            return True
        add_log(
            f"Step8 행기반 클릭 실패: detect_coord=({x},{y}), reason={result.get('reason', 'unknown') if result else 'script-null'}"
        )
    except Exception as e:
        add_log(f"Step8 행기반 클릭 예외: {e}")

    return False

def click_step8_list_entry_with_text_first():
    """B03: 1차 DOM 문서 순서 첫 번째 '참가신청' 클릭, 실패 시 박스 (130,640,240,740) 내 가장 위쪽 요소로 백업."""
    global CURRENT_X_OFFSET_PX, CURRENT_Y_OFFSET_PX, LOCK_Y_OFFSET_TO_39
    CURRENT_X_OFFSET_PX = 0
    CURRENT_Y_OFFSET_PX = 0
    LOCK_Y_OFFSET_TO_39 = False

    def _box_detect(box, label):
        """박스 내부 '참가신청' 계열 텍스트 요소 중 가장 위쪽 중심점 (x, y)를 반환, 없으면 None."""
        if _dom_driver_for_autocomplete() is None:
            add_log(f"Step8 박스 감지 실패[{label}]: Selenium driver 없음/미연결")
            return None

        l, t, r, b = box if box is not None else (0, 0, 0, 0)
        script = """
        const left = arguments[0];
        const top = arguments[1];
        const right = arguments[2];
        const bottom = arguments[3];
        const useBox = arguments[4];

        const browserLeft = window.screenX;
        const browserTop = window.screenY + (window.outerHeight - window.innerHeight);

        const norm = (s) => (s || '').replace(/\\s+/g, '');
        const candidates = [];

        const BAD = ['INPUT', 'TEXTAREA', 'SELECT', 'OPTION', 'SCRIPT', 'STYLE'];
        const isTarget = (t) => t === '참가신청' || t === '참가자신청';
        const nodes = Array.from(document.querySelectorAll('a,button,[role="button"],td,span,div,li,p'));
        for (const el of nodes) {
            if (BAD.includes(el.tagName)) continue;
            const raw = (el.innerText || el.textContent || '').trim();
            const text = norm(raw);
            if (!isTarget(text)) continue;
            if (Array.from(el.children).some(ch => isTarget(norm(ch.innerText || ch.textContent)))) continue;

            const st = window.getComputedStyle(el);
            if (st.display === 'none' || st.visibility === 'hidden') continue;
            const rect = el.getBoundingClientRect();
            if (rect.width < 4 || rect.height < 4) continue;

            if (!useBox) { candidates.push({ el: el, raw: raw }); continue; }
            const cx = browserLeft + rect.left + rect.width / 2;
            const cy = browserTop + rect.top + rect.height / 2;
            if (cx < left || cx > right || cy < top || cy > bottom) continue;

            candidates.push({
                x: Math.round(cx),
                y: Math.round(cy),
                text: raw.slice(0, 80)
            });
        }

        if (candidates.length === 0) {
            return { ok: false, count: 0 };
        }

        if (!useBox) {
            const pick = candidates[0];
            pick.el.scrollIntoView({ block: 'center', inline: 'nearest' });
            const r2 = pick.el.getBoundingClientRect();
            return {
                ok: true,
                count: candidates.length,
                first: {
                    x: Math.round(window.screenX + r2.left + r2.width / 2),
                    y: Math.round(window.screenY + (window.outerHeight - window.innerHeight) + r2.top + r2.height / 2),
                    text: pick.raw.slice(0, 80)
                }
            };
        }

        candidates.sort((a, b) => a.y - b.y || a.x - b.x);
        return {
            ok: true,
            count: candidates.length,
            first: candidates[0],
        };
        """

        try:
            result = driver.execute_script(script, l, t, r, b, box is not None)
            if result and result.get("ok"):
                first = result.get("first") or {}
                add_log(
                    f"Step8 감지 성공[{label}]: box={box}, count={result.get('count', 0)}, "
                    f"first=({first.get('x')},{first.get('y')}), text={first.get('text', '')}"
                )
                if box is None:
                    time.sleep(0.3)
                    result = driver.execute_script(script, l, t, r, b, False) or result
                    first = result.get("first") or first
                return int(first.get("x")), int(first.get("y"))
            add_log(f"Step8 감지 실패[{label}]: box={box}, count=0")
            return None
        except Exception as e:
            add_log(f"Step8 감지 예외[{label}]: {e}")
            return None

    detected = _box_detect(None, "DOM 첫 번째")
    method = "DOM 첫 번째"
    if detected is None:
        add_log(f"Step8 DOM 첫 번째 실패 -> 박스 백업 {STEP8_PRIMARY_BOX}")
        detected = _box_detect(STEP8_PRIMARY_BOX, "박스 백업")
        method = "박스 백업"
    if detected is None:
        add_log(f"Step8 감지 실패(DOM 첫 번째/박스 백업 모두): box={STEP8_PRIMARY_BOX} -> 미클릭 재시도")
        return "no-detect"

    x, y = detected
    CURRENT_X_OFFSET_PX = 0
    CURRENT_Y_OFFSET_PX = y - STEP8_LIST_Y
    LOCK_Y_OFFSET_TO_39 = False
    pyautogui.click(x, y)
    add_log(
        f"Step8 감지 성공[{method}] -> 클릭 coord=({x},{y}), "
        f"y_offset={CURRENT_Y_OFFSET_PX}"
    )
    return "text-detected-first"

def detect_department_on_page(step8_idx=None, did_pagedown=False):
    """변경흐름 기준: 선택된 부서감지 좌표의 텍스트에 목표 부서명이 포함되는지 확인한다."""

    target = department_var.get().strip()
    if not target:
        return True

    if driver is None:
        add_log("부서감지 실패: Selenium driver 없음(Chrome 디버깅 연결 필요)")
        return False

    def _norm(text):
        # 공백/구분자 제거 후 비교용 문자열로 정규화
        return "".join(ch for ch in text if ch.isalnum())

    try:
        normalized_target = _norm(target)
        detect_idx = dept_detect_selected.get()
        detect_coord = get_department_detect_coord(detect_idx, did_pagedown)
        if detect_coord is None:
            add_log(f"부서감지 좌표 없음: 선택번호={detect_idx+1}")
            return False

        x, y = detect_coord
        x = apply_x_offset(x)
        y = apply_y_offset(y)
        if x <= 0 or y <= 0:
            add_log(f"부서감지 좌표 비정상: 선택번호={detect_idx+1}, coord=({x},{y})")
            return False

        row_text = get_row_text_from_viewport_point(x, y)
        text_source = "point"
        normalized_row = _norm(row_text)

        # 좌표 직접 텍스트가 비면, 해당 좌표가 가리키는 행 텍스트를 재시도한다.
        if not normalized_row:
            row_el = get_row_element_from_viewport_point(x, y)
            if row_el is not None:
                try:
                    row_text = row_el.text.replace("\n", " ").strip()
                    normalized_row = _norm(row_text)
                    text_source = "point-row"
                except Exception:
                    pass

        # 여전히 비면 선택 번호 기준의 참가목록 행 텍스트를 폴백으로 사용한다.
        if not normalized_row:
            candidate_rows = get_candidate_rows()
            local_idx = detect_idx - 4 if did_pagedown else detect_idx
            if 0 <= local_idx < len(candidate_rows):
                row_text = candidate_rows[local_idx].text.replace("\n", " ").strip()
                normalized_row = _norm(row_text)
                text_source = "candidate-row"

        matched = normalized_target in normalized_row

        add_log(
            f"부서감지 검사: 선택번호={detect_idx+1}, did_pagedown={did_pagedown}, "
            f"coord=({x},{y}), source={text_source}, target={normalized_target}, matched={matched}, "
            f"row_text={row_text[:120]}"
        )
        return matched
    except Exception:
        add_log("부서감지 예외 발생")
        return False

# ============================================================
# Step8 색상 검사 + 클릭
# ============================================================

def is_step8_color(x, y):
    allowed_colors = [
        (75, 173, 235),
        (53, 147, 205),
        (60, 160, 220),
        (90, 185, 240),
        (45, 135, 190),
    ]

    tol = 25
    # 단일 픽셀 오검출을 줄이기 위해 중심+주변 픽셀을 함께 검사한다.
    sample_offsets = [(0, 0), (-2, 0), (2, 0), (0, -2), (0, 2)]

    for dx, dy in sample_offsets:
        r, g, b = pyautogui.pixel(x + dx, y + dy)
        for cr, cg, cb in allowed_colors:
            if abs(r - cr) <= tol and abs(g - cg) <= tol and abs(b - cb) <= tol:
                return True
    return False

def is_step8_anchor_rgb(x, y, target_rgb=(33, 123, 178), tol=12):
    """부서 감지 진입 전 확인용 기준 색상 검사."""
    tr, tg, tb = target_rgb
    sample_offsets = [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]
    for dx, dy in sample_offsets:
        r, g, b = pyautogui.pixel(x + dx, y + dy)
        if abs(r - tr) <= tol and abs(g - tg) <= tol and abs(b - tb) <= tol:
            return True
    return False

def wait_for_step8_color_ready(x, y, timeout_sec=2.5, poll_sec=0.05):
    start = time.time()
    while (time.time() - start) < timeout_sec:
        if is_step8_color(x, y):
            return True
        time.sleep(poll_sec)
    return False

def prepare_step8_view(step8_idx):
    """요청 흐름 기준: Step8 1~4는 바로 진행, 5~10은 페이지다운 후 진행."""
    if step8_idx <= 3:
        add_log("Step8 준비: 바로(1~4), 페이지다운 없음")
        return False

    if step8_idx == 10:
        add_log("Step8 준비: 11번 선택(페이지다운 없음)")
        return False

    add_log("Step8 준비: 다운(5~10), pagedown 실행")
    pyautogui.press("pagedown")
    time.sleep(float(delay_step8.get()))
    return True

def restore_step8_view_if_needed(did_pagedown):
    if did_pagedown:
        pyautogui.press("pageup")
        time.sleep(float(delay_step8.get()))
        add_log("Step8 복구: pageup 실행")

# ============================================================
# Step8 OCR 기반 부서 탐색 + 참가신청 색상확인 + 클릭
# ============================================================

OCR_REGION_LT = (13, 86)
OCR_REGION_RB = (917, 1021)
STEP8_BTN_RGB = (33, 123, 178)
STEP8_BTN_TOL = 12
OCR_SCALE = 2
OCR_PAGE_WAIT_SEC = 0.5
_ocr_engine = None

def _ocr_recognize_layout(image):
    """Windows OCR(한국어)로 텍스트와 글자 박스(이미지 좌표)를 반환한다."""
    import asyncio
    import io
    from winrt.windows.globalization import Language
    from winrt.windows.graphics.imaging import BitmapDecoder
    from winrt.windows.media.ocr import OcrEngine
    from winrt.windows.storage.streams import DataWriter, InMemoryRandomAccessStream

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
        result = await _ocr_engine.recognize_async(bitmap)
        boxes = []
        for line_index, line in enumerate(result.lines):
            for word in line.words:
                rect = word.bounding_rect
                boxes.append({
                    "line": line_index,
                    "text": word.text,
                    "rect": (rect.x, rect.y, rect.width, rect.height),
                })
        return result.text, boxes

    return asyncio.run(run())

def _ocr_norm(text):
    return "".join(ch for ch in str(text) if ch.isalnum()).lower()

def ocr_find_department_row(dept, image=None):
    """범위 캡처 OCR 후 줄 단위로 부서명(정규화 부분일치)을 찾는다.
    반환: (center_y, right_x) 화면 좌표, 없으면 None."""
    target = _ocr_norm(dept)
    if not target:
        return None

    left, top = OCR_REGION_LT
    right, bottom = OCR_REGION_RB
    if image is None:
        image = pyautogui.screenshot(region=(left, top, right - left, bottom - top))
    if OCR_SCALE != 1:
        image = image.resize((image.width * OCR_SCALE, image.height * OCR_SCALE))

    _text, boxes = _ocr_recognize_layout(image)
    lines = {}
    for b in boxes:
        lines.setdefault(b["line"], []).append(b)

    for words in lines.values():
        words.sort(key=lambda b: b["rect"][0])
        joined = "".join(_ocr_norm(w["text"]) for w in words)
        if target not in joined:
            continue

        # 부서명을 이루는 단어만 골라 줄 y와 부서 텍스트 우측 끝을 계산한다.
        hit = [w for w in words if _ocr_norm(w["text"]) and _ocr_norm(w["text"]) in target]
        if not hit:
            hit = words
        ys = [(w["rect"][1] + w["rect"][3] / 2) for w in hit]
        rx = max(w["rect"][0] + w["rect"][2] for w in hit)
        cy = int(round(sum(ys) / len(ys) / OCR_SCALE + top))
        cx = int(round(rx / OCR_SCALE + left))
        return cy, cx
    return None

def scan_participation_button_on_row(y, x_start, image=None):
    """같은 줄(y±3)에서 x방향으로 참가신청 색상(33,123,178)을 스캔해 버튼 중심 (x, y)를 반환."""
    left, top = OCR_REGION_LT
    right, bottom = OCR_REGION_RB
    x_start = max(left, int(x_start))
    y = int(y)
    if image is None:
        image = pyautogui.screenshot(region=(left, top, right - left, bottom - top))
    px = image.load()
    tr, tg, tb = STEP8_BTN_RGB

    def _match(ix, iy):
        if not (0 <= ix < image.width and 0 <= iy < image.height):
            return False
        r, g, b = px[ix, iy][:3]
        return (abs(r - tr) <= STEP8_BTN_TOL and abs(g - tg) <= STEP8_BTN_TOL
                and abs(b - tb) <= STEP8_BTN_TOL)

    for dy in (0, -3, 3, -2, 2, -1, 1):
        iy = y + dy - top
        run_start = None
        for ix in range(x_start - left, image.width + 1):
            if ix < image.width and _match(ix, iy):
                if run_start is None:
                    run_start = ix
                continue
            if run_start is not None:
                # 노이즈 방지: 최소 4px 연속 구간만 버튼으로 인정
                if ix - run_start >= 4:
                    return int((run_start + ix - 1) / 2) + left, y + dy
                run_start = None
    return None

DOM_PARTICIPATION_JS = r"""
const deptN = arguments[0];
const doScroll = arguments[1];
const norm = (s) => (s || '').replace(/\s+/g, '');
if (!deptN) return { ok: false, reason: 'no-dept' };
const BAD = ['INPUT', 'TEXTAREA', 'SELECT', 'OPTION', 'SCRIPT', 'STYLE', 'NOSCRIPT'];

function shown(el) {
    const st = window.getComputedStyle(el);
    if (st.display === 'none' || st.visibility === 'hidden') return false;
    const r = el.getBoundingClientRect();
    return r.width >= 4 && r.height >= 4;
}
function isBtn(el) {
    if (BAD.includes(el.tagName)) return false;
    if (norm(el.innerText || el.textContent) !== '참가신청') return false;
    if (el.disabled || el.getAttribute('aria-disabled') === 'true') return false;
    for (const ch of Array.from(el.children)) {
        if (norm(ch.innerText || ch.textContent) === '참가신청') return false;
    }
    return shown(el);
}
function hasDept(el) {
    return !BAD.includes(el.tagName) && norm(el.innerText || el.textContent).includes(deptN);
}

const all = Array.from(document.body.querySelectorAll('*'));
const deptEls = all.filter(el => hasDept(el) && !Array.from(el.children).some(hasDept) && shown(el));
const rows = [];
for (const d of deptEls) {
    const dr = d.getBoundingClientRect();
    let anc = d;
    for (let i = 0; i < 8 && anc; i++, anc = anc.parentElement) {
        const btns = Array.from(anc.querySelectorAll('*')).filter(isBtn);
        if (btns.length === 0) continue;
        if (btns.length > 1) break;
        rows.push({ btn: btns[0], n: btns.length, dtop: dr.top });
        break;
    }
}
if (rows.length === 0) return { ok: false, reason: 'not-found', depts: deptEls.length };

rows.sort((a, b) => (a.n === 1 ? 0 : 1) - (b.n === 1 ? 0 : 1) || a.dtop - b.dtop);
const pick = rows[0].btn;
if (doScroll) pick.scrollIntoView({ block: 'center', inline: 'nearest' });
const r = pick.getBoundingClientRect();
const browserLeft = window.screenX;
const browserTop = window.screenY + (window.outerHeight - window.innerHeight);
return {
    ok: true,
    x: Math.round(browserLeft + r.left + r.width / 2),
    y: Math.round(browserTop + r.top + r.height / 2),
    bx: Math.round(browserLeft + r.left),
    by: Math.round(browserTop + r.top),
    bw: Math.round(r.width),
    bh: Math.round(r.height),
    n: rows[0].n,
    rows: rows.length
};
"""

def dom_find_participation_button(dept):
    """DOM에서 부서 줄의 '참가신청' 버튼 화면 좌표를 찾는다. 반환 (x, y) 또는 None(연결/JS 오류, 미검출)."""
    dept_n = re.sub(r"\s+", "", dept or "")
    if _dom_driver_for_autocomplete() is None:
        add_log("참가신청 DOM 미연결")
        return None
    try:
        res = driver.execute_script(DOM_PARTICIPATION_JS, dept_n, True) or {}
        if not res.get("ok"):
            add_log(f"참가신청 DOM 미검출: {res}")
            return None
        time.sleep(0.3)
        res = driver.execute_script(DOM_PARTICIPATION_JS, dept_n, False) or res
        if not res.get("ok"):
            return None
        add_log(f"참가신청 DOM 검출: {res}")
        box = (int(res.get("bx", res["x"])), int(res.get("by", res["y"])),
               int(res.get("bw", 0)), int(res.get("bh", 0)))
        return int(res["x"]), int(res["y"]), box
    except Exception as e:
        add_log(f"참가신청 DOM 오류: {e}")
        return None

def dom_button_color_ok(box, min_pixels=10):
    """DOM 버튼 영역을 캡처해 참가신청 색상(33,123,178, tol 12) 픽셀이 충분한지 확인. (ok, count) 반환."""
    bx, by, bw, bh = box
    sw, sh = pyautogui.size()
    left, top = max(0, bx), max(0, by)
    right, bottom = min(sw, bx + max(bw, 1)), min(sh, by + max(bh, 1))
    if right - left < 1 or bottom - top < 1:
        return False, 0
    img = pyautogui.screenshot(region=(left, top, right - left, bottom - top))
    px = img.load()
    tr, tg, tb = STEP8_BTN_RGB
    cnt = 0
    for iy in range(img.height):
        for ix in range(img.width):
            r, g, b = px[ix, iy][:3]
            if abs(r - tr) <= STEP8_BTN_TOL and abs(g - tg) <= STEP8_BTN_TOL and abs(b - tb) <= STEP8_BTN_TOL:
                cnt += 1
    return cnt >= min_pixels, cnt

def click_participation_ocr_flow():
    """B04~B06: DOM 전용(부서 줄 '참가신청' 버튼) -> 버튼 영역 색상확인 -> 더블클릭. 성공 True, 처음부터 재시도 False."""
    dept = department_var.get()
    step_wait = float(delay_step8.get())

    add_step_log("B04", "DOM 부서 탐색", "START", f"dept={dept}")
    dom_btn = dom_find_participation_button(dept)
    if dom_btn is not None:
        add_step_log("B04", "DOM 부서 탐색", "OK", "DOM 감지")
        dom_x, dom_y, dom_box = dom_btn
        color_ok, cnt = dom_button_color_ok(dom_box)
        if not color_ok:
            add_step_log("B05", "참가신청 색상확인", "FAIL",
                         f"DOM 버튼 색상 불일치(rgb={STEP8_BTN_RGB}, tol={STEP8_BTN_TOL}, 일치픽셀={cnt}) -> 클릭 안 함, PageUp 후 0.5초 대기, B01부터 재시작")
            status.set(f"참가신청 색상 불일치({dept}) - 처음부터 재시도")
            pyautogui.press("pageup")
            time.sleep(OCR_PAGE_WAIT_SEC)
            return False
        add_step_log("B05", "참가신청 색상확인", "OK", f"DOM btn=({dom_x},{dom_y}), 일치픽셀={cnt}")
        add_step_log("B06", "참가신청 클릭", "START", f"DOM coord=({dom_x},{dom_y})")
        pyautogui.moveTo(dom_x, dom_y, duration=step_wait)
        time.sleep(step_wait)
        pyautogui.doubleClick(dom_x, dom_y)
        add_step_log("B06", "참가신청 클릭", "OK", "DOM 더블클릭 실행")
        return True
    add_step_log("B04", "DOM 부서 탐색", "FAIL", "DOM 미연결/JS 오류/미검출 -> PageUp 후 0.5초 대기, B01부터 재시작(OCR 대체 안 함)")
    status.set(f"부서 미감지({dept}) - 처음부터 재시도")
    pyautogui.press("pageup")
    time.sleep(OCR_PAGE_WAIT_SEC)
    return False

def click_participation_ocr_fallback(dept, step_wait):
    """(현재 호출 안 함) 예전 OCR 부서 탐색 -> 색상확인 -> 클릭 흐름. 보관용."""
    add_step_log("B04", "OCR 부서 탐색", "START", f"dept={dept}, region={OCR_REGION_LT}-{OCR_REGION_RB}")
    try:
        found = ocr_find_department_row(dept)
    except Exception as e:
        add_step_log("B04", "OCR 부서 탐색", "FAIL", f"OCR 오류: {e} -> PageUp 후 0.5초 대기, B01부터 재시작")
        pyautogui.press("pageup")
        time.sleep(OCR_PAGE_WAIT_SEC)
        return False

    if found is None:
        add_step_log("B04", "부서 미감지", "FAIL", "DOM/OCR 모두 미발견 -> PageUp 후 0.5초 대기, B01부터 재시작")
        status.set(f"부서 미감지({dept}) - 처음부터 재시도")
        pyautogui.press("pageup")
        time.sleep(OCR_PAGE_WAIT_SEC)
        return False
    row_y, text_right_x = found
    add_step_log("B04", "OCR 부서 탐색", "OK", f"row_y={row_y}, text_right_x={text_right_x}")

    add_step_log("B05", "참가신청 색상확인", "START", f"rgb={STEP8_BTN_RGB}, tol={STEP8_BTN_TOL}")
    btn = scan_participation_button_on_row(row_y, text_right_x)
    if btn is None:
        add_step_log("B05", "참가신청 색상확인", "FAIL", "같은 줄 우측에서 색상 미일치 -> PageUp 후 0.5초 대기, B01부터 재시작")
        status.set(f"참가신청 색상 불일치({dept}) - 재시도")
        pyautogui.press("pageup")
        time.sleep(OCR_PAGE_WAIT_SEC)
        return False
    add_step_log("B05", "참가신청 색상확인", "OK", f"btn=({btn[0]},{btn[1]})")

    add_step_log("B06", "참가신청 클릭", "START", f"coord=({btn[0]},{btn[1]})")
    pyautogui.moveTo(btn[0], btn[1], duration=step_wait)
    time.sleep(step_wait)
    pyautogui.doubleClick(btn[0], btn[1])
    add_step_log("B06", "참가신청 클릭", "OK", "더블클릭 실행")
    return True

def get_step8_coords():
    coords = []
    for entry in step8_entries:
        value = entry.get().strip()
        if not value:
            coords.append(None)
            continue
        try:
            x, y = map(int, value.split(","))
            coords.append((x, y))
        except:
            coords.append(None)
    return coords


# ============================================================
# Step8 이후 전체 자동화 단계 (수동 시작용)
# ============================================================

def run_after_step8():
    global CURRENT_X_OFFSET_PX, CURRENT_Y_OFFSET_PX
    CURRENT_X_OFFSET_PX = 0
    CURRENT_Y_OFFSET_PX = 0

    skip_one = should_skip_one_input()

    steps = [
        # 🔥 Step8 클릭 후 화면 이동 로딩 → 반드시 로딩 감지 필요
        ("로딩 감지(비대기)", detect_loading_once_auto),

        # 🔥 로딩 끝난 후 포커스 좌표 클릭 + 0.5초 대기
        ("포커스 고정", lambda: (pyautogui.click(766, 373), time.sleep(get_float_setting(delay_focus_wait, 0.5)))),

        # C03: 빈공간(880,230) 클릭 -> 0.5초 -> Tab 1회 -> 0.5초 (참가자명 입력칸 포커스)
        ("C03 빈공간 880,230 클릭 + Tab", lambda: focus_participant_by_blank_tab()),

        # 🔥 참가자명 자동완성
        ("참가자명 자동완성", lambda: (action_min_yonggi_final(), time.sleep(float(delay_autocomplete.get())))),


        ("탭", lambda: (pyautogui.press("tab"), time.sleep(float(delay_autocomplete.get())))),
    ]

    if not skip_one:
        steps.append(("1 입력", lambda: (pyautogui.write("1"), time.sleep(float(delay_autocomplete.get())))))
        steps.append(("탭", lambda: (pyautogui.press("tab"), time.sleep(float(delay_autocomplete.get())))))

    steps += [
        ("파트너명 자동완성", lambda: (action_shin_myeongsik(), time.sleep(float(delay_autocomplete.get())))),

      
        ("탭", lambda: (pyautogui.press("tab"), time.sleep(float(delay_autocomplete.get())))),
    ]

    if not skip_one:
        steps.append(("1 입력", lambda: (pyautogui.write("1"), time.sleep(float(delay_autocomplete.get())))))
        steps.append(("탭", lambda: (pyautogui.press("tab"), time.sleep(float(delay_autocomplete.get())))))

    steps += [
        ("연락처/입금자 입력", fill_contact_and_payer_with_fallback),
    ]


    total = len(steps)
    for i, (desc, action) in enumerate(steps, start=1):
        if STOP_FLAG:
            add_step_log(f"C{i:02d}", desc, "STOP")
            return

        add_step_log(f"C{i:02d}", desc, "START", f"{i}/{total}")
        try:
            action()
            add_step_log(f"C{i:02d}", desc, "OK")
        except Exception as e:
            add_step_log(f"C{i:02d}", desc, "FAIL", str(e))
            msg.showerror("자동화 단계 오류", f"단계 실패: {desc}\n오류: {e}")
            return

    if receive_mode.get() == "RECEIVE":
        add_step_log("C99", "최종 ENTER", "START")
        pyautogui.press("enter")
        add_step_log("C99", "최종 ENTER", "OK")

    if AUTO_BACKUP_ON_SUCCESS:
        create_backup(show_popup=False)

    msg.showinfo("완료", "모든 자동화 순서가 완료되었습니다!")

# ============================================================
# 참가자 수동 입력용 함수 (C1)
# ============================================================

def run_manual_participants():
    global RUNNING, STOP_FLAG, REFRESH_LOOP_TOKEN

    if RUNNING:
        msg.showwarning("이미 실행 중", "자동화가 이미 실행되고 있습니다.")
        return

    if not validate_participants_selected():
        return

    # 수동 실행 진입 시 기존 새로고침 루프를 무효화한다.
    REFRESH_LOOP_TOKEN += 1
    RUNNING = True
    STOP_FLAG = False

    # 수동 시작 시에는 새로고침을 1회만 즉시 실행한다.
    try:
        pyautogui.click(766, 373)
        time.sleep(float(delay_autocomplete.get()))
        pyautogui.press("f5")
        add_log("수동 시작: 새로고침 1회 실행")
    except Exception as e:
        add_log(f"수동 시작 새로고침 1회 실패: {e}")

    def _runner():
        global RUNNING
        try:
            run_after_step8()
        finally:
            RUNNING = False

    try:
        threading.Thread(target=_runner, daemon=True).start()
    except Exception as e:
        RUNNING = False
        msg.showerror("수동 참가자명 입력 오류", f"오류 발생: {e}")

# ============================================================
# 메인 자동화 (A+B+C 통합)
# ============================================================

def run_automation(step8_idx, step8_coords, immediate_start=False):
    global REFRESH_PAUSED, CURRENT_X_OFFSET_PX, CURRENT_Y_OFFSET_PX
    CURRENT_X_OFFSET_PX = 0
    CURRENT_Y_OFFSET_PX = 0
    skip_one = should_skip_one_input()

    if immediate_start:
        add_step_log("A01", "테스트 즉시 시작", "OK", "정각 대기 생략")
        if WARMUP_ENABLED:
            add_log("[WARMUP-SKIP] reason=immediate_start")
    else:
        try:
            hour = int(hour_var.get())
            minute = int(min_var.get())
            second = int(sec_var.get())
            add_step_log("A01", "목표 시간 파싱", "OK", f"{hour:02d}:{minute:02d}:{second:02d}")
        except:
            add_step_log("A01", "목표 시간 파싱", "FAIL")
            msg.showerror("시간 오류", "시/분/초에 숫자만 입력하세요.")
            return

        now = datetime.datetime.now()
        target = datetime.datetime(now.year, now.month, now.day, hour, minute, second)
        if target < now:
            target += datetime.timedelta(days=1)
        add_step_log("A02", "대기 시작", "START", f"target={target.strftime('%Y-%m-%d %H:%M:%S')}")

        warmup_plan = []
        warmup_done = set()
        if WARMUP_ENABLED:
            now = datetime.datetime.now()
            for offset_sec in WARMUP_OFFSETS_SEC:
                scheduled = target - datetime.timedelta(seconds=offset_sec)
                label = f"T-{offset_sec}s"
                if now > scheduled:
                    add_log(f"[WARMUP-SKIP] step={label} reason=missed")
                    warmup_done.add(offset_sec)
                else:
                    warmup_plan.append((offset_sec, label, scheduled))

        while datetime.datetime.now() < target:
            if STOP_FLAG:
                add_step_log("A02", "대기 시작", "STOP")
                return

            if WARMUP_ENABLED and warmup_plan:
                now = datetime.datetime.now()
                for offset_sec, label, scheduled in warmup_plan:
                    if offset_sec in warmup_done:
                        continue
                    if now >= scheduled:
                        warmup_done.add(offset_sec)
                        REFRESH_PAUSED = True
                        try:
                            run_warmup_probe(label, target, scheduled)
                        finally:
                            REFRESH_PAUSED = False

            time.sleep(0.01)

        add_step_log("A02", "대기 완료", "OK")

    time.sleep(float(delay_autocomplete.get()))

    # 2) 포커스 좌표 클릭 (시작 시 1회만)
    add_step_log("A03", "초기 포커스 클릭", "START", f"coord=({FOCUS_X},{FOCUS_Y})")
    pyautogui.click(FOCUS_X, FOCUS_Y)
    time.sleep(float(delay_autocomplete.get()))
    add_step_log("A03", "초기 포커스 클릭", "OK")

    attempt = 0
    while True:
        if STOP_FLAG:
            add_step_log("B00", "반복 루프", "STOP")
            return

        attempt += 1
        add_step_log("B00", "반복 루프", "START", f"attempt={attempt}")

        # 3) 좌표 클릭
        add_step_log("B01", "NAV 클릭", "START", f"coord=({NAV_X},{NAV_Y})")
        pyautogui.click(NAV_X, NAV_Y)
        time.sleep(get_float_setting(delay_loop_wait, 0.3))
        add_step_log("B01", "NAV 클릭", "OK")

        # 4) 로딩 감지
        add_step_log("B02", "로딩 감지", "START")
        wait_loading_done_auto()
        time.sleep(get_float_setting(delay_loop_wait, 0.3))
        add_step_log("B02", "로딩 감지", "OK")

        REFRESH_PAUSED = True
        try:
            # 5) 좌표 클릭
            add_step_log("B03", "Step8 목록 이동", "START", f"box={STEP8_PRIMARY_BOX}")
            b03_mode = click_step8_list_entry_with_text_first()
            time.sleep(1.0)
            add_step_log("B03", "Step8 목록 이동", "OK", f"mode={b03_mode}, y_offset={CURRENT_Y_OFFSET_PX}")

            if b03_mode == "no-detect":
                add_step_log("B03", "Step8 목록 이동", "FAIL", "박스 미감지 - 루프 재시도")
                time.sleep(float(delay_autocomplete.get()))
                continue

            # B04~B06) OCR 부서 탐색 -> 참가신청 색상확인 -> 클릭 (실패 시 B01부터 재시도)
            if STOP_FLAG:
                add_step_log("B04", "DOM 부서 탐색", "STOP")
                return
            if click_participation_ocr_flow():
                break
            time.sleep(float(delay_autocomplete.get()))
            continue
        finally:
            REFRESH_PAUSED = False

    steps = [
        ("로딩 감지(대기)", wait_loading_done_auto),
        ("포커스 고정", lambda: (pyautogui.click(apply_x_offset(FOCUS_X), apply_y_offset(FOCUS_Y)), time.sleep(get_float_setting(delay_focus_wait, 0.5)))),
        ("C03 빈공간 880,230 클릭 + Tab", lambda: focus_participant_by_blank_tab()),
        ("참가자명 자동완성", lambda: (action_min_yonggi_final(), time.sleep(float(delay_autocomplete.get())))),
        ("탭", lambda: (pyautogui.press("tab"), time.sleep(float(delay_autocomplete.get())))),
    ]

    if not skip_one:
        steps.append(("1 입력", lambda: (pyautogui.write("1"), time.sleep(float(delay_autocomplete.get())))))
        steps.append(("탭", lambda: (pyautogui.press("tab"), time.sleep(float(delay_autocomplete.get())))))

    steps += [
        ("파트너명 자동완성", lambda: (action_shin_myeongsik(), time.sleep(float(delay_autocomplete.get())))),
        ("탭", lambda: (pyautogui.press("tab"), time.sleep(float(delay_autocomplete.get())))),
    ]

    if not skip_one:
        steps.append(("1 입력", lambda: (pyautogui.write("1"), time.sleep(float(delay_autocomplete.get())))))
        steps.append(("탭", lambda: (pyautogui.press("tab"), time.sleep(float(delay_autocomplete.get())))))

    steps += [
        ("연락처/입금자 입력", fill_contact_and_payer_with_fallback),
    ]

    total_steps = len(steps)
    for i, (desc, action) in enumerate(steps, start=1):
        if STOP_FLAG:
            add_step_log(f"C{i:02d}", desc, "STOP")
            return

        add_step_log(f"C{i:02d}", desc, "START", f"{i}/{total_steps}")
        try:
            action()
            add_step_log(f"C{i:02d}", desc, "OK")
        except Exception as e:
            add_step_log(f"C{i:02d}", desc, "FAIL", str(e))
            msg.showerror("자동화 단계 오류", f"단계 실패: {desc}\n오류: {e}")
            return

    if receive_mode.get() == "RECEIVE":
        add_step_log("C99", "최종 ENTER", "START")
        pyautogui.press("enter")
        add_step_log("C99", "최종 ENTER", "OK")

    if AUTO_BACKUP_ON_SUCCESS:
        create_backup(show_popup=False)

    msg.showinfo("완료", "모든 자동화 순서가 완료되었습니다!")

# ============================================================
# 새로고침 루프
# ============================================================

def refresh_loop(refresh_token):
    global STOP_FLAG, RUNNING, REFRESH_LOOP_TOKEN

    try:
        start, end, interval_min = get_refresh_schedule_from_reservation()
    except Exception as e:
        add_log(f"새로고침 스케줄 계산 실패: {e}")
        return

    refresh_start_hour.set(start.hour)
    refresh_start_min.set(start.minute)
    refresh_end_hour.set(end.hour)
    refresh_end_min.set(end.minute)
    refresh_interval.set(str(interval_min))

    add_log(
        "새로고침 스케줄: "
        f"start={start.strftime('%Y-%m-%d %H:%M:%S')}, "
        f"end={end.strftime('%Y-%m-%d %H:%M:%S')} (예약 10분 전), "
        f"interval={interval_min}분±{REFRESH_INTERVAL_JITTER_SECONDS}초"
    )

    if start >= end:
        add_log("새로고침 스킵: 현재 시각이 예약 10분 전 이후입니다.")
        return

    def _should_stop():
        return STOP_FLAG or (not RUNNING) or (refresh_token != REFRESH_LOOP_TOKEN)

    def _wait_until(target_dt):
        while datetime.datetime.now() < target_dt:
            if _should_stop():
                return False
            time.sleep(0.2)
        return True

    def _run_refresh_once(label):
        while REFRESH_PAUSED:
            if _should_stop():
                return False
            # Step8 감지/클릭 구간에서는 화면 변경을 멈춰 충돌을 줄인다.
            time.sleep(0.2)

        try:
            pyautogui.click(766, 373)
            time.sleep(float(delay_autocomplete.get()))
            pyautogui.press("f5")
            add_log(f"새로고침 실행: {label} at={datetime.datetime.now().strftime('%H:%M:%S')}")
            return True
        except pyautogui.FailSafeException:
            add_log("새로고침 스킵: PyAutoGUI FailSafe 감지(마우스 코너 위치)")
            # 사용자가 코너로 마우스를 이동한 상황에서는 스레드를 죽이지 않고 다음 주기로 진행한다.
            return True
        except Exception as e:
            add_log(f"새로고침 실행 예외: {e}")
            # 일시 오류는 스레드 종료 대신 다음 주기에 재시도한다.
            return True

    # 시작 시각부터 종료(예약 10분 전) 직전까지는 10분±10초 단위로 주기 새로고침.
    next_refresh_at = start
    while next_refresh_at < end:
        if not _wait_until(next_refresh_at):
            return
        if not _run_refresh_once("주기"):
            return
        jitter_seconds = random.randint(-REFRESH_INTERVAL_JITTER_SECONDS, REFRESH_INTERVAL_JITTER_SECONDS)
        next_interval_seconds = max(1, interval_min * 60 + jitter_seconds)
        next_refresh_at += datetime.timedelta(seconds=next_interval_seconds)

    # 종료 시각(예약 10분 전)에는 마지막 새로고침을 정확히 1회 실행.
    if not _wait_until(end):
        return
    _run_refresh_once("마지막(예약 10분 전)")



# ============================================================
# ESC 긴급 중단
# ============================================================

def stop_automation(source="manual"):
    global STOP_FLAG, REFRESH_LOOP_TOKEN
    if STOP_FLAG:
        return
    STOP_FLAG = True
    REFRESH_LOOP_TOKEN += 1
    add_log(f"자동화 중단 요청: source={source}")

def esc_listener():
    long_press_sec = 0.7
    press_started_at = None
    triggered_on_this_press = False
    while True:
        pressed = False
        try:
            pressed = keyboard.is_pressed("esc")
        except Exception:
            pressed = False

        # 실행 중 ESC 짧게 눌러도 중단, 길게 눌러도 중단되도록 처리한다.
        if RUNNING and pressed:
            if press_started_at is None:
                press_started_at = time.time()
                triggered_on_this_press = False
            elif not triggered_on_this_press and (time.time() - press_started_at) >= long_press_sec:
                stop_automation(source="esc-long-press")
                triggered_on_this_press = True
        else:
            if RUNNING and press_started_at is not None and not triggered_on_this_press:
                # 짧게 눌렀다가 뗀 경우도 중단
                stop_automation(source="esc-short-press")
            press_started_at = None
            triggered_on_this_press = False

        time.sleep(0.05)

threading.Thread(target=esc_listener, daemon=True).start()

# ============================================================
# 자동화 스레드
# ============================================================

def run_automation_thread(step8_idx, step8_coords, immediate_start=False):
    global STOP_FLAG, RUNNING, sync_done

    try:
        run_automation(step8_idx, step8_coords, immediate_start=immediate_start)
    finally:
        RUNNING = False

def start_automation(immediate_start=False):
    global STOP_FLAG, RUNNING, sync_done, REFRESH_LOOP_TOKEN

    if RUNNING:
        msg.showwarning("이미 실행 중", "자동화가 이미 실행되고 있습니다.")
        return

    if not validate_participants_selected():
        return

    RUNNING = True
    STOP_FLAG = False
    sync_done = False
    REFRESH_LOOP_TOKEN += 1
    refresh_token = REFRESH_LOOP_TOKEN

    # 부서 감지가 필요한 경우 Selenium driver 연결이 필수다.
    if department_var.get().strip():
        global driver, wait
        if driver is None:
            driver = connect_chrome()
            if driver is not None:
                wait = WebDriverWait(driver, 2)
        if driver is None:
            RUNNING = False
            msg.showerror("시작 실패", "부서 텍스트 감지를 위해 Chrome 디버깅 연결이 필요합니다.\nKATO 자동 접속 또는 Chrome 디버깅 실행 후 다시 시도하세요.")
            return

    # Tk 변수는 UI 스레드에서 먼저 읽고 저장한다.
    auto_calculate_times()
    save_extra_settings()
    save_delay_settings()
    save_text_detect_positions()
    check_sync_time()

    step8_idx = int(step8_selected.get())
    detect_idx = dept_detect_selected.get()
    detect_coord = get_department_detect_coord(detect_idx, step8_idx >= 4 and step8_idx <= 9)
    step8_coords = get_step8_coords()
    add_log(
        f"자동화 시작: step8_idx={step8_idx} (0-based), 표시번호={step8_idx + 1}, "
        f"부서감지번호={detect_idx + 1}, 부서감지좌표={detect_coord}, immediate_start={immediate_start}"
    )

    threading.Thread(target=refresh_loop, args=(refresh_token,), daemon=True).start()
    threading.Thread(
        target=run_automation_thread,
        args=(step8_idx, step8_coords, immediate_start),
        daemon=True,
    ).start()

# ============================================================
# 좌표 캡처
# ============================================================

def capture_position():
    x, y = pyautogui.position()
    name = simpledialog.askstring("좌표 이름 입력", "이 좌표의 이름을 입력하세요:")
    if not name:
        name = f"좌표{len(captured_positions)+1}"
    captured_positions.append((name, x, y))
    save_positions()
    listbox.insert(tk.END, f"{name} ({x}, {y})")
    msg.showinfo("캡처 완료", f"{name} 저장됨: {x}, {y}")

def show_flow_coordinate_table():
    try:
        step8_idx = int(step8_selected.get())
    except Exception:
        step8_idx = 0

    selected_step8_coord = "미입력"
    if 0 <= step8_idx < len(step8_entries):
        raw = step8_entries[step8_idx].get().strip()
        if raw:
            selected_step8_coord = raw

    detect_idx = int(dept_detect_selected.get())
    detect_coord = get_department_detect_coord(detect_idx, 4 <= step8_idx <= 9)
    detect_coord_text = f"{detect_coord[0]},{detect_coord[1]}" if detect_coord else "미입력"

    rows = [
        ("A", "A01", "목표시간 파싱", "-", "0", "시/분/초 입력값 검증"),
        ("A", "A02", "목표시간까지 대기", "-", "목표시각까지", "목표시각 도달 시 B단계 진입"),
        ("A", "A03", "초기 포커스 클릭", f"{FOCUS_X},{FOCUS_Y}", f"{delay_autocomplete.get()}초", "1회 실행"),
        ("B", "B01", "NAV 클릭", f"{NAV_X},{NAV_Y}", f"{delay_loop_wait.get()}초", "클릭 후 루프 대기"),
        ("B", "B02", "로딩 색상 감지", "95,63", f"최대 {delay_loading.get()}초", f"감지 완료 후 {delay_post_loading.get()}초(+루프 {delay_loop_wait.get()}초) 대기"),
        ("B", "B03", "참가신청 목록 클릭", f"박스 {STEP8_PRIMARY_BOX}", "1.0초", "1차 DOM 전체에서 '참가신청'(정확히 일치) 문서순서 첫 번째 클릭(scrollIntoView), 실패 시 박스 백업(가장 위쪽), 둘 다 실패 시 B01 재시도"),
        ("B", "B04", "부서 탐색(DOM 전용)", "DOM(Chrome 9222)", "0.5초", "DOM 미연결/JS 오류/미검출 시 OCR 대체 없이 PageUp 후 0.5초 대기, B01부터 재시작"),
        ("B", "B05", "참가신청 색상확인(DOM/OCR 공통)", "DOM 버튼 영역 / 부서 줄 우측 스캔", "즉시", "RGB(33,123,178) 허용오차 12, 불일치 시 클릭 안 함, PageUp 후 0.5초 대기, B01부터 재시작"),
        ("B", "B06", "참가신청 더블클릭", "DOM 버튼 / OCR 색상 스캔 위치", f"{delay_step8.get()}초", "moveTo 후 더블클릭"),
        ("C", "C01", "로딩 감지(비대기)", "95,63", "즉시", "색상 1회 확인 후 즉시 다음 단계 진행"),
        ("C", "C02", "포커스 고정", f"{FOCUS_X},{FOCUS_Y}", f"{delay_focus_wait.get()}초", "클릭 후 포커스 대기"),
        ("C", "C03", "참가자명 포커스(빈공간 클릭 + Tab)", "880,230 클릭", "0.5초+0.5초", "빈공간 클릭 → 0.5초 → Tab 1회 → 0.5초 (Tab으로 참가자명 칸 포커스 전제)"),
        ("C", "C04", "참가자명 자동완성 선택(DOM 우선, 실패 시 OCR)", "DOM / OCR 18,699~609,1028", "0.5초x최대20회", "DOM: 이름+클럽명 포함 요소 클릭 → 10초 미감지 시 OCR 대체 → 실패 시 중단(클럽명 미감지)"),
        ("C", "C05", "탭(참가자명)", "-", f"{delay_autocomplete.get()}초", "tab"),
        ("C", "C06", "1 입력(참가자명)", "-", f"{delay_autocomplete.get()}초", "챌린저/개나리: 건너뜀"),
        ("C", "C07", "탭(참가자명)", "-", f"{delay_autocomplete.get()}초", "챌린저/개나리: 건너뜀"),
        ("C", "C08", "파트너명 자동완성 선택(DOM 우선, 실패 시 OCR)", "DOM / OCR 18,699~609,1028", "0.5초x최대20회", "DOM: 이름+클럽명 포함 요소 클릭 → 10초 미감지 시 OCR 대체 → 실패 시 중단(클럽명 미감지). 270,880 포커스 보정 없음(C07 탭 직후)"),
        ("C", "C09", "탭(파트너명)", "-", f"{delay_autocomplete.get()}초", "tab"),
        ("C", "C10", "1 입력(파트너명)", "-", f"{delay_autocomplete.get()}초", "챌린저/개나리: 건너뜀"),
        ("C", "C11", "탭(파트너명)", "-", f"{delay_autocomplete.get()}초", "챌린저/개나리: 건너뜀"),
        ("C", "C12", "연락처/입금자 입력", "DOM 우선", f"{delay_autocomplete.get()}초", "실패 시 키보드 폴백(0, 6229, 2975, 입금자명)"),
        ("C", "C99", "최종 Enter", "Enter", "즉시", "RECEIVE 모드일 때만"),
    ]

    win = tk.Toplevel(root)
    win.title("전체흐름 단계별 좌표표")
    win.geometry("980x520")

    header = tk.Label(
        win,
        text=(
            f"Step8 선택번호: {step8_idx + 1}  |  Step8 좌표: {selected_step8_coord}  |  "
            f"부서감지번호: {detect_idx + 1}  |  부서감지좌표: {detect_coord_text}"
        ),
        anchor="w",
        justify="left",
        font=("Arial", 10, "bold")
    )
    header.pack(fill="x", padx=10, pady=(10, 6))

    columns = ("group", "step", "action", "coord", "wait", "note")
    tree = ttk.Treeview(win, columns=columns, show="headings", height=18)

    tree.heading("group", text="구간")
    tree.heading("step", text="단계")
    tree.heading("action", text="동작")
    tree.heading("coord", text="좌표/입력")
    tree.heading("wait", text="대기시간")
    tree.heading("note", text="조건/설명")

    tree.column("group", width=60, anchor="center")
    tree.column("step", width=80, anchor="center")
    tree.column("action", width=220, anchor="w")
    tree.column("coord", width=150, anchor="center")
    tree.column("wait", width=110, anchor="center")
    tree.column("note", width=340, anchor="w")

    vsb = tk.Scrollbar(win, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)

    for row in rows:
        tree.insert("", "end", values=row)

    tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=(0, 10))
    vsb.pack(side="right", fill="y", padx=(0, 10), pady=(0, 10))

def show_delay_summary_table():
    win = tk.Toplevel(root)
    win.title("딜레이 정리표")
    win.geometry("980x520")

    header = tk.Label(
        win,
        text="클릭/색상감지 후 대기 기준 요약 (여기서 수정 가능)",
        anchor="w",
        justify="left",
        font=("Arial", 10, "bold")
    )
    header.pack(fill="x", padx=10, pady=(10, 6))

    editor = tk.Frame(win)
    editor.pack(fill="x", padx=10, pady=(0, 8))

    tk.Label(editor, text="자동완성").grid(row=0, column=0, padx=(0, 4), pady=2, sticky="e")
    tk.Entry(editor, textvariable=delay_autocomplete, width=8).grid(row=0, column=1, padx=(0, 8), pady=2)
    tk.Label(editor, text="Step8").grid(row=0, column=2, padx=(0, 4), pady=2, sticky="e")
    tk.Entry(editor, textvariable=delay_step8, width=8).grid(row=0, column=3, padx=(0, 8), pady=2)
    tk.Label(editor, text="로딩 타임아웃").grid(row=0, column=4, padx=(0, 4), pady=2, sticky="e")
    tk.Entry(editor, textvariable=delay_loading, width=8).grid(row=0, column=5, padx=(0, 8), pady=2)

    tk.Label(editor, text="루프 대기").grid(row=1, column=0, padx=(0, 4), pady=2, sticky="e")
    tk.Entry(editor, textvariable=delay_loop_wait, width=8).grid(row=1, column=1, padx=(0, 8), pady=2)
    tk.Label(editor, text="감지완료 후").grid(row=1, column=2, padx=(0, 4), pady=2, sticky="e")
    tk.Entry(editor, textvariable=delay_post_loading, width=8).grid(row=1, column=3, padx=(0, 8), pady=2)
    tk.Label(editor, text="포커스 대기").grid(row=1, column=4, padx=(0, 4), pady=2, sticky="e")
    tk.Entry(editor, textvariable=delay_focus_wait, width=8).grid(row=1, column=5, padx=(0, 8), pady=2)

    info_label = tk.Label(editor, text="", fg="blue", anchor="w", justify="left")
    info_label.grid(row=2, column=0, columnspan=8, sticky="w", pady=(4, 0))

    columns = ("category", "item", "wait", "applies")
    tree = ttk.Treeview(win, columns=columns, show="headings", height=14)

    tree.heading("category", text="구분")
    tree.heading("item", text="항목")
    tree.heading("wait", text="대기시간")
    tree.heading("applies", text="적용 구간")

    tree.column("category", width=170, anchor="center")
    tree.column("item", width=180, anchor="center")
    tree.column("wait", width=130, anchor="center")
    tree.column("applies", width=390, anchor="w")

    vsb = tk.Scrollbar(win, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=vsb.set)

    def repopulate_rows():
        tree.delete(*tree.get_children())
        rows = [
            ("공통 클릭", "자동완성 딜레이", f"{delay_autocomplete.get()}초", "대부분 클릭/입력 직후"),
            ("Step8 클릭", "Step8 딜레이", f"{delay_step8.get()}초", "Step8 이동/색상검사/더블클릭 직후"),
            ("로딩 색상 감지(대기)", "타임아웃", f"최대 {delay_loading.get()}초", "RGB=199/199/199 소멸 대기"),
            ("로딩 색상 감지(대기)", "감지 완료 후", f"{delay_post_loading.get()}초", "로딩 완료 직후 UI 안정화"),
            ("반복 루프", "루프 고정 대기", f"{delay_loop_wait.get()}초", "NAV 클릭 후, 로딩 감지 후, 목록 클릭 후"),
            ("로딩 색상 감지(비대기)", "즉시 진행", "0초", "색상 1회 확인 후 즉시 다음 단계"),
            ("포커스 고정", "고정 대기", f"{delay_focus_wait.get()}초", "포커스 클릭 직후"),
        ]

        for row in rows:
            tree.insert("", "end", values=row)

    def apply_delay_values():
        try:
            for var_obj in [delay_autocomplete, delay_step8, delay_loading, delay_loop_wait, delay_post_loading, delay_focus_wait]:
                value = float(var_obj.get())
                if value < 0:
                    raise ValueError("음수는 사용할 수 없습니다.")
            save_delay_settings()
            repopulate_rows()
            info_label.config(text="딜레이 저장 완료: 즉시 실행 로직에 반영됩니다.")
        except Exception:
            msg.showerror("입력 오류", "딜레이는 0 이상의 숫자로 입력하세요.")

    tk.Button(editor, text="딜레이 적용/저장", command=apply_delay_values).grid(row=0, column=6, rowspan=2, padx=(10, 0), pady=2)

    repopulate_rows()

    tree.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=(0, 10))
    vsb.pack(side="right", fill="y", padx=(0, 10), pady=(0, 10))

# ============================================================
# UI 변수 선언 (UI 코드보다 먼저 있어야 함)
# ============================================================

step8_selected = tk.IntVar(value=0)
dept_detect_selected = tk.IntVar(value=0)
step8_entries = []
text_detect_entries_direct = []
text_detect_entries_pagedown = []
dept_detect_radio_buttons = []

def sync_dept_detect_selection_from_step8(*_):
    dept_detect_selected.set(step8_selected.get())

step8_selected.trace_add("write", sync_dept_detect_selection_from_step8)

receive_mode = tk.StringVar(value="WAIT")
auto_connect_var = tk.BooleanVar(value=False)

hour_var = tk.StringVar(value="23")
min_var = tk.StringVar(value="17")
sec_var = tk.StringVar(value="50")

sync_hour_var = tk.StringVar(value="23")
sync_min_var = tk.StringVar(value="12")

refresh_start_hour = tk.StringVar(value="23")
refresh_start_min = tk.StringVar(value="17")
refresh_end_hour = tk.StringVar(value="23")
refresh_end_min = tk.StringVar(value="12")
refresh_interval = tk.StringVar(value="4")

name1_var = tk.StringVar(value="민용기")
name2_var = tk.StringVar(value="신명식")
club1_var = tk.StringVar(value="광명테사모")
club2_var = tk.StringVar(value="광명테사모")
participant_combos = {}
payer_var = tk.StringVar(value="민용기")
department_var = tk.StringVar(value="챌린저부")

progress_var = tk.DoubleVar(value=0)
progress_label = None   # ← 이 한 줄 추가하면 오류 100% 해결


# ============================================================
# 프로페셔널 UI 레이아웃 (좌우 대칭 + 스크롤)
# ============================================================

def make_scrollable(parent):
    canvas = tk.Canvas(parent)
    scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    scroll_frame = tk.Frame(canvas)
    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

    def on_config(event):
        canvas.configure(scrollregion=canvas.bbox("all"))
    scroll_frame.bind("<Configure>", on_config)

    return scroll_frame

main_frame = tk.Frame(root)
main_frame.pack(fill="both", expand=True)

left_container = tk.Frame(main_frame)
left_container.pack(side="left", fill="both", expand=True, padx=5, pady=5)

right_container = tk.Frame(main_frame)
right_container.pack(side="right", fill="both", expand=True, padx=5, pady=5)

left_frame = make_scrollable(left_container)
right_frame = make_scrollable(right_container)

# ============================================================
# LEFT PANEL — 딜레이 / Step8 / 마지막 처리 / 정각 / 새로고침
# ============================================================

# 딜레이 설정
tk.Label(left_frame, text="딜레이 설정", font=("Arial", 12, "bold")).pack(pady=10)

tk.Label(left_frame, text="Step8 딜레이 (초)").pack()
tk.Entry(left_frame, textvariable=delay_step8, width=10).pack()

tk.Label(left_frame, text="자동완성 딜레이 (초)").pack()
tk.Entry(left_frame, textvariable=delay_autocomplete, width=10).pack()

tk.Label(left_frame, text="로딩 타임아웃 (초)").pack()
tk.Entry(left_frame, textvariable=delay_loading, width=10).pack()
tk.Label(left_frame, text="루프 대기 (초)").pack()
tk.Entry(left_frame, textvariable=delay_loop_wait, width=10).pack()
tk.Label(left_frame, text="감지완료 후 대기 (초)").pack()
tk.Entry(left_frame, textvariable=delay_post_loading, width=10).pack()
tk.Label(left_frame, text="포커스 대기 (초)").pack()
tk.Entry(left_frame, textvariable=delay_focus_wait, width=10).pack()
tk.Label(
    left_frame,
    text=(
        "요약: 클릭 후 대기=자동완성 딜레이, "
        "Step8 동작 후 대기=Step8 딜레이, "
        "로딩 감지 완료 후=감지완료 후 대기"
    ),
    fg="gray",
    wraplength=260,
    justify="left"
).pack(pady=(4, 2))

load_delay_settings()

# Step8 좌표 설정
tk.Label(left_frame, text="Step8 좌표 설정 (110 다운)").pack(pady=10)
frame_step8 = tk.Frame(left_frame)
frame_step8.pack()

for i, label in enumerate([
    "바로 1","바로 2","바로 3","바로 4",
    "다운 5","다운 6","다운 7","다운 8",
    "다운 9","다운 10","다운 11"
]):
    tk.Radiobutton(frame_step8, variable=step8_selected, value=i).grid(row=i, column=0)
    tk.Label(frame_step8, text=label).grid(row=i, column=1)
    entry = tk.Entry(frame_step8, width=20)
    entry.grid(row=i, column=2)
    step8_entries.append(entry)

load_step8_positions()

tk.Label(left_frame, text="부서 텍스트 감지 좌표", font=("Arial", 12, "bold")).pack(pady=10)
frame_text_detect = tk.Frame(left_frame)
frame_text_detect.pack()

for i, label in enumerate(["1", "2", "3", "4"]):
    rb = tk.Radiobutton(frame_text_detect, variable=dept_detect_selected, value=i)
    rb.grid(row=i, column=0)
    dept_detect_radio_buttons.append(rb)
    tk.Label(frame_text_detect, text=f"바로 {label}").grid(row=i, column=1)
    entry = tk.Entry(frame_text_detect, width=20)
    entry.grid(row=i, column=2)
    text_detect_entries_direct.append(entry)

for row_idx, label in enumerate(["5", "6", "7", "8", "9", "10", "11"], start=4):
    rb = tk.Radiobutton(frame_text_detect, variable=dept_detect_selected, value=row_idx)
    rb.grid(row=row_idx, column=0)
    dept_detect_radio_buttons.append(rb)
    tk.Label(frame_text_detect, text=f"다운 {label}").grid(row=row_idx, column=1)
    entry = tk.Entry(frame_text_detect, width=20)
    entry.grid(row=row_idx, column=2)
    text_detect_entries_pagedown.append(entry)

load_text_detect_positions()
sync_dept_detect_selection_from_step8()

# 부서 텍스트 감지 좌표는 표시 전용으로 잠근다.
for entry in text_detect_entries_direct + text_detect_entries_pagedown:
    entry.configure(state="disabled")
for rb in dept_detect_radio_buttons:
    rb.configure(state="disabled")

# 마지막 처리 방식
tk.Label(left_frame, text="마지막 처리 방식 선택").pack(pady=10)
tk.Radiobutton(left_frame, text="대기", variable=receive_mode, value="WAIT").pack()
tk.Radiobutton(left_frame, text="접수", variable=receive_mode, value="RECEIVE").pack()

# 정각 설정
tk.Label(left_frame, text="정각 설정 (시/분/초)").pack(pady=10)
tk.Entry(left_frame, textvariable=hour_var, width=5).pack()
tk.Entry(left_frame, textvariable=min_var, width=5).pack()
tk.Entry(left_frame, textvariable=sec_var, width=5).pack()

load_time_settings()

# 🔥 새로고침 설정 (좌측으로 이동됨)
tk.Label(left_frame, text="F5 새로고침 설정", font=("Arial", 12, "bold")).pack(pady=15)

tk.Label(left_frame, text="시작 시").pack()
refresh_start_hour_entry = tk.Entry(left_frame, textvariable=refresh_start_hour, width=5)
refresh_start_hour_entry.pack()

tk.Label(left_frame, text="시작 분").pack()
refresh_start_min_entry = tk.Entry(left_frame, textvariable=refresh_start_min, width=5)
refresh_start_min_entry.pack()

tk.Label(left_frame, text="종료 시").pack()
refresh_end_hour_entry = tk.Entry(left_frame, textvariable=refresh_end_hour, width=5)
refresh_end_hour_entry.pack()

tk.Label(left_frame, text="종료 분").pack()
refresh_end_min_entry = tk.Entry(left_frame, textvariable=refresh_end_min, width=5)
refresh_end_min_entry.pack()

tk.Label(left_frame, text="간격(분)").pack()
refresh_interval_entry = tk.Entry(left_frame, textvariable=refresh_interval, width=5)
refresh_interval_entry.pack()

# F5 새로고침 설정은 표시 전용으로 잠근다.
for entry in [
    refresh_start_hour_entry,
    refresh_start_min_entry,
    refresh_end_hour_entry,
    refresh_end_min_entry,
    refresh_interval_entry,
]:
    entry.configure(state="disabled")

# ============================================================
# RIGHT PANEL — 동기화 / 이름 / 좌표 / 진행률 / 버튼
# ============================================================

status = tk.StringVar(value="")
tk.Label(right_frame, textvariable=status, fg="blue").pack(pady=5)

# PC 시간 동기화
tk.Label(right_frame, text="PC 시간 동기화", font=("Arial", 11, "bold")).pack(pady=5)
tk.Label(right_frame, text="동기화 시").pack()
tk.Entry(right_frame, textvariable=sync_hour_var, width=5).pack()
tk.Label(right_frame, text="동기화 분").pack()
tk.Entry(right_frame, textvariable=sync_min_var, width=5).pack()
tk.Button(right_frame, text="PC 시간 동기화 실행", command=sync_pc_time).pack(pady=8)

# 참가자 이름/클럽 (참가자 1, 2 목록은 별도 관리)
load_participants()
for _g, _title in ((1, "참가자명"), (2, "파트너명")):
    _name_var, _club_var = _participant_vars(_g)
    tk.Label(right_frame, text=_title).pack(pady=(8, 0))
    tk.Label(right_frame, text="이름").pack()
    _name_cb = ttk.Combobox(right_frame, textvariable=_name_var, state="readonly", width=15)
    _name_cb.pack()
    tk.Label(right_frame, text="클럽명").pack()
    _club_cb = ttk.Combobox(right_frame, textvariable=_club_var, state="readonly", width=15)
    _club_cb.pack()
    participant_combos[_g] = (_name_cb, _club_cb)
    _name_cb.bind("<<ComboboxSelected>>", lambda _e, g=_g: on_participant_name_selected(g))
    _club_cb.bind("<<ComboboxSelected>>", lambda _e, g=_g: on_participant_club_selected(g))
    _btn_row = tk.Frame(right_frame)
    _btn_row.pack(pady=3)
    tk.Button(_btn_row, text="추가", width=5, command=lambda g=_g: add_participant(g)).pack(side="left", padx=2)
    tk.Button(_btn_row, text="수정", width=5, command=lambda g=_g: edit_participant(g)).pack(side="left", padx=2)
    tk.Button(_btn_row, text="삭제", width=5, command=lambda g=_g: delete_participant(g)).pack(side="left", padx=2)
    refresh_participant_ui(_g)

tk.Label(right_frame, text="입금자 이름").pack(pady=8)
tk.Entry(right_frame, textvariable=payer_var, width=15).pack()

tk.Label(right_frame, text="부서 선택").pack(pady=8)
department_cb = ttk.Combobox(
    right_frame,
    textvariable=department_var,
    state="readonly",
    width=15,
    values=["챌린저부", "지도자부", "베테랑부", "마스터스부", "국화부", "개나리부", "혼합복식부"]
)
department_cb.pack()
department_cb.set(department_var.get())

tk.Button(
    right_frame,
    text="수동 시작 (참가자명 입력)",
    command=lambda: threading.Thread(target=run_manual_participants).start(),
    bg="#4CAF50",      # 녹색
    fg="white"         # 글자색 흰색
).pack(pady=10)

tk.Button(
    right_frame,
    text="자동화 시작",
    command=start_automation,
    bg="#4CAF50",      # 녹색
    fg="white"         # 글자색 흰색
).pack(pady=12)

tk.Button(
    right_frame,
    text="자동화 테스트 (즉시 시작)",
    command=lambda: start_automation(immediate_start=True),
    bg="#1976D2",
    fg="white"
).pack(pady=4)

# 좌표 캡처
tk.Button(right_frame, text="좌표 캡처(F8)", command=capture_position).pack(pady=5)
root.bind("<F8>", lambda e: capture_position())

tk.Label(right_frame, text="캡처된 좌표 목록").pack(pady=5)
listbox = tk.Listbox(right_frame, width=35, height=8)
listbox.pack()
load_positions()

tk.Button(right_frame, text="선택 좌표 삭제", command=delete_selected_position).pack(pady=3)
tk.Button(right_frame, text="전체 좌표 삭제", command=delete_all_positions).pack(pady=3)
tk.Button(right_frame, text="선택 좌표로 이동", command=move_to_selected_position).pack(pady=3)
tk.Button(right_frame, text="딜레이 정리표 보기", command=show_delay_summary_table).pack(pady=3)
tk.Button(right_frame, text="전체흐름 단계별 좌표표 보기", command=show_flow_coordinate_table).pack(pady=5)

tk.Button(right_frame, text="백업 저장", command=create_backup).pack(pady=4)
tk.Checkbutton(
    right_frame,
    text="시작 시 자동 접속",
    variable=auto_connect_var
).pack(pady=2)
tk.Button(right_frame, text="KATO 자동 접속", command=open_kato).pack(pady=4)

load_extra_settings()
for _g in (1, 2):
    refresh_participant_ui(_g)

# 종료 시 저장
def on_close():
    save_step8_positions()
    save_text_detect_positions()
    save_time_settings()
    save_extra_settings()
    save_delay_settings()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_close)

# 창이 뜨면 체크된 경우에만 1회 자동 접속 실행
root.after(500, auto_connect_on_startup)

root.mainloop()
