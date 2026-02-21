import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import pyautogui
import json
import os
import time
import ctypes
from ctypes import wintypes
import threading
import keyboard
import psutil
import sys
from datetime import datetime

# 관리자 권한 확인 및 재시작
def is_admin():
    """현재 프로세스가 관리자 권한으로 실행 중인지 확인"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """관리자 권한으로 재시작"""
    if is_admin():
        return True
    else:
        # 관리자 권한으로 재시작
        try:
            if sys.frozen:
                # PyInstaller로 빌드된 경우
                ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", sys.executable, " ".join(sys.argv), None, 1
                )
            else:
                # Python 스크립트로 실행 중인 경우
                script_path = os.path.abspath(__file__)
                ctypes.windll.shell32.ShellExecuteW(
                    None, "runas", sys.executable, f'"{script_path}"', None, 1
                )
            sys.exit(0)
        except Exception as e:
            print(f"관리자 권한으로 재시작 실패: {e}")
            # tkinter가 초기화되지 않았을 수 있으므로 직접 메시지박스 표시
            try:
                root = tk.Tk()
                root.withdraw()
                messagebox.showerror("오류", "프로그램을 관리자 권한으로 실행할 수 없습니다.\n\n프로그램을 종료합니다.")
                root.destroy()
            except:
                pass
            sys.exit(1)
    return False

# 프로그램 시작 시 관리자 권한 확인 및 재시작 (무조건 관리자 권한으로 실행)
if not is_admin():
    run_as_admin()

# 날짜 역순/좌우반전 비밀번호 생성 함수
# def get_password_from_date():
#     """오늘 날짜를 날짜에 따라 역순 또는 좌우반전하여 비밀번호 생성
#     - 홀수일: 역순 (20251209 -> 90215202)
#     - 짝수일: 좌우반전 (20251210 -> 52020121)
#     """
#     today = datetime.now()
#     day = today.day
#     
#     # YYYYMMDD 형식으로 변환 (예: 20251210)
#     date_str = today.strftime("%Y%m%d")
#     
#     # 짝수일인지 확인
#     if day % 2 == 0:
#         # 짝수일: 좌우 반전 (문자열을 반으로 나누어 교환)
#         # 20251210 -> (2025)(1210) -> (1210)(2025) -> 12102025 -> 역순 -> 52020121
#         mid = len(date_str) // 2
#         left = date_str[:mid]
#         right = date_str[mid:]
#         reversed_str = (right + left)[::-1]
#         password = reversed_str
#     else:
#         # 홀수일: 역순 (예: 20251209 -> 90215202)
#         password = date_str[::-1]
#     
#     return password

# 비밀번호 입력 확인 함수
# def check_password():
#     """비밀번호 입력창을 띄우고 확인"""
#     correct_password = get_password_from_date()
#     
#     # 임시 root 창 생성 (숨김)
#     temp_root = tk.Tk()
#     temp_root.withdraw()  # 숨기기
#     temp_root.attributes('-topmost', True)  # 최상위로
#     
#     while True:
#         # 비밀번호 입력창
#         user_input = simpledialog.askstring(
#             "비밀번호 입력",
#             "비밀번호를 입력하세요:",
#             parent=temp_root,
#             show='*'  # 비밀번호를 *로 표시
#         )
#         
#         # 사용자가 취소 버튼을 누르면 프로그램 종료
#         if user_input is None:
#             temp_root.destroy()
#             sys.exit(0)
#         
#         # 비밀번호 확인
#         if user_input == correct_password:
#             temp_root.destroy()
#             return True
#         else:
#             messagebox.showerror(
#                 "비밀번호 오류",
#                 "비밀번호가 일치하지 않습니다.\n다시 입력해주세요.",
#                 parent=temp_root
#             )
#             # 계속 반복하여 다시 입력받음

# Windows API 상수 정의
MOUSEEVENTF_LEFTDOWN = 0x0002
MOUSEEVENTF_LEFTUP = 0x0004
MOUSEEVENTF_MOVE = 0x0001
MOUSEEVENTF_ABSOLUTE = 0x8000
INPUT_MOUSE = 0
MOUSEEVENTF_ABSOLUTE = 0x8000

# Windows API 구조체 및 함수 정의
class MOUSEINPUT(ctypes.Structure):
    _fields_ = [("dx", ctypes.c_long),
                ("dy", ctypes.c_long),
                ("mouseData", ctypes.c_ulong),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong))]

class INPUT(ctypes.Structure):
    class _INPUT(ctypes.Union):
        _fields_ = [("mi", MOUSEINPUT)]
    _anonymous_ = ("_input",)
    _fields_ = [("type", ctypes.c_ulong),
                ("_input", _INPUT)]

# Windows API 메시지 상수
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_MOUSEMOVE = 0x0200
WM_ACTIVATE = 0x0006

# Windows API 함수 정의
user32 = ctypes.windll.user32
user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
user32.mouse_event.argtypes = [ctypes.c_uint, ctypes.c_uint, ctypes.c_uint, ctypes.c_uint, ctypes.POINTER(ctypes.c_ulong)]
user32.SendInput.argtypes = [ctypes.c_uint, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = ctypes.c_uint
user32.PostMessageW.argtypes = [ctypes.wintypes.HWND, ctypes.c_uint, ctypes.wintypes.WPARAM, ctypes.wintypes.LPARAM]
user32.SendMessageW.argtypes = [ctypes.wintypes.HWND, ctypes.c_uint, ctypes.wintypes.WPARAM, ctypes.wintypes.LPARAM]
user32.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
user32.FindWindowW.restype = ctypes.wintypes.HWND
user32.WindowFromPoint.argtypes = [ctypes.POINTER(ctypes.wintypes.POINT)]
user32.WindowFromPoint.restype = ctypes.wintypes.HWND
user32.GetWindowThreadProcessId.argtypes = [ctypes.wintypes.HWND, ctypes.POINTER(ctypes.c_ulong)]
user32.GetWindowThreadProcessId.restype = ctypes.c_ulong
user32.EnumWindows.argtypes = [ctypes.c_void_p, ctypes.POINTER(ctypes.c_long)]
user32.EnumWindows.restype = ctypes.c_bool
user32.IsWindowVisible.argtypes = [ctypes.wintypes.HWND]
user32.IsWindowVisible.restype = ctypes.c_bool
user32.GetWindowTextW.argtypes = [ctypes.wintypes.HWND, ctypes.c_wchar_p, ctypes.c_int]
user32.GetWindowTextW.restype = ctypes.c_int
user32.ScreenToClient.argtypes = [ctypes.wintypes.HWND, ctypes.POINTER(ctypes.wintypes.POINT)]
user32.ScreenToClient.restype = ctypes.c_bool
user32.SetForegroundWindow.argtypes = [ctypes.wintypes.HWND]
user32.SetForegroundWindow.restype = ctypes.c_bool
user32.BringWindowToTop.argtypes = [ctypes.wintypes.HWND]
user32.BringWindowToTop.restype = ctypes.c_bool
user32.ShowWindow.argtypes = [ctypes.wintypes.HWND, ctypes.c_int]
user32.ShowWindow.restype = ctypes.c_bool
user32.SetActiveWindow.argtypes = [ctypes.wintypes.HWND]
user32.SetActiveWindow.restype = ctypes.wintypes.HWND
user32.GetForegroundWindow.restype = ctypes.wintypes.HWND

# ShowWindow 상수
SW_RESTORE = 9
SW_SHOW = 5
SW_MAXIMIZE = 3

class MouseRecorder:
    def __init__(self, root):
        self.root = root
        self.root.title("마우스 위치 기록기")
        self.root.geometry("700x500")
        self.root.resizable(False, False)
        
        # 마우스 위치 저장 리스트 (최대 5개)
        self.positions = []
        self.max_positions = 5
        
        # 반복 주기 (초 단위, 기본값 0.5초) - 전체 루틴 반복 주기
        self.interval = 0.5
        
        # 실행 관련
        self.is_playing = False
        self.should_stop = False
        self.f5_hook_registered = False
        
        # 대상 프로그램 창 핸들 (X-Win64-Shipping.exe)
        self.target_hwnd = None
        self.target_process_name = "X-Win64-Shipping.exe"
        
        # 우리 프로그램의 창 핸들 저장 (최상위로 올라가지 않도록 하기 위해)
        self.our_hwnd = None
        self.root.after(100, self.store_our_window_handle)
        
        # 오버레이 창 관련
        self.overlay = None
        self.overlay_canvas = None
        self.circle_items = []  # 그려진 원들의 참조 저장
        self.overlay_mode = "add"  # "add" 또는 "view"
        self.highlighted_position = None  # 강조 표시할 위치 번호
        
        # 저장 파일 경로
        self.save_file = "mouse_positions.json"
        self.config_file = "config.json"
        
        # 저장된 위치 불러오기
        self.load_positions()
        
        # 설정 불러오기
        self.load_config()
        
        # UI 생성
        self.create_ui()
        
        # 전역 F5 키 후킹 설정 (프로그램이 백그라운드에 있어도 작동)
        self.setup_global_f5_hook()
        
    def create_ui(self):
        # 메인 컨테이너 (좌우 분할)
        main_container = tk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 왼쪽 프레임 (기능 버튼)
        left_frame = tk.Frame(main_container, width=300)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        left_frame.pack_propagate(False)
        
        # 제목
        title_label = tk.Label(
            left_frame, 
            text="마우스 위치 기록기", 
            font=("맑은 고딕", 14, "bold")
        )
        title_label.pack(pady=15)
        
        # 마우스 추가 버튼
        add_button = tk.Button(
            left_frame,
            text="마우스 추가",
            command=self.show_overlay,
            font=("맑은 고딕", 12),
            bg="#4CAF50",
            fg="white",
            padx=30,
            pady=10,
            width=20
        )
        add_button.pack(pady=5)
        
        # 상태 표시
        self.status_label = tk.Label(
            left_frame,
            text=f"저장된 위치: {len(self.positions)}/{self.max_positions}",
            font=("맑은 고딕", 10)
        )
        self.status_label.pack(pady=5)
        
        # 반복 주기 설정 프레임
        interval_frame = tk.Frame(left_frame)
        interval_frame.pack(pady=15)
        
        interval_label = tk.Label(
            interval_frame,
            text="루틴 반복 주기 (초):",
            font=("맑은 고딕", 10)
        )
        interval_label.pack(side=tk.LEFT, padx=5)
        
        self.interval_var = tk.DoubleVar(value=self.interval)
        interval_spinbox = tk.Spinbox(
            interval_frame,
            from_=0.1,
            to=10.0,
            increment=0.1,
            textvariable=self.interval_var,
            width=8,
            font=("맑은 고딕", 10),
            command=self.update_interval
        )
        interval_spinbox.pack(side=tk.LEFT, padx=5)
        
        # Spinbox 값 변경 시 자동 업데이트
        self.interval_var.trace('w', lambda *args: self.update_interval())
        
        # 실행 버튼
        self.play_button = tk.Button(
            left_frame,
            text="반복 실행 시작",
            command=self.toggle_play,
            font=("맑은 고딕", 11),
            bg="#2196F3",
            fg="white",
            padx=20,
            pady=8,
            width=20
        )
        self.play_button.pack(pady=10)
        
        # 실행 상태 표시
        self.play_status_label = tk.Label(
            left_frame,
            text="",
            font=("맑은 고딕", 9),
            fg="red"
        )
        self.play_status_label.pack(pady=5)
        
        # 전체 삭제 버튼
        delete_button = tk.Button(
            left_frame,
            text="전체 삭제",
            command=self.clear_all,
            font=("맑은 고딕", 10),
            bg="#F44336",
            fg="white",
            padx=20,
            pady=5,
            width=20
        )
        delete_button.pack(pady=5)
        
        # 오른쪽 프레임 (위치 목록)
        right_frame = tk.Frame(main_container, width=350)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        right_frame.pack_propagate(False)
        
        # 위치 목록 제목
        list_title = tk.Label(
            right_frame,
            text="저장된 위치 목록",
            font=("맑은 고딕", 12, "bold")
        )
        list_title.pack(pady=10)
        
        # 위치 목록 프레임
        list_container = tk.Frame(right_frame)
        list_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 리스트박스와 스크롤바
        scrollbar = tk.Scrollbar(list_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.position_listbox = tk.Listbox(
            list_container,
            font=("맑은 고딕", 11),
            yscrollcommand=scrollbar.set,
            height=15,
            selectmode=tk.SINGLE
        )
        self.position_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.position_listbox.yview)
        
        # 리스트박스 선택 이벤트 (동그라미 강조)
        self.position_listbox.bind('<<ListboxSelect>>', self.on_listbox_select)
        # 리스트박스 더블클릭 이벤트 (위치 확인 - 오버레이 열기)
        self.position_listbox.bind('<Double-Button-1>', self.show_selected_position)
        # Delete 키로 선택 항목 삭제 (모든 위젯에 바인딩하여 오버레이 중에도 작동)
        self.root.bind_all('<Delete>', lambda e: self.handle_delete_key(e))
        
        # 오버레이에서 좌표 드래그 관련 변수
        self.dragging_position_index = None
        self.drag_circle_id = None
        
        # 위치 목록 업데이트
        self.update_position_list()
        
    def show_overlay(self, mode="add", highlight_number=None, keep_open=False):
        """전체 화면 오버레이 표시"""
        if mode == "add":
            if len(self.positions) >= self.max_positions:
                # 메인 창이 숨겨져 있으면 먼저 표시
                if not self.root.winfo_viewable():
                    self.root.deiconify()
                messagebox.showwarning(
                    "저장 불가",
                    f"최대 {self.max_positions}개까지 저장할 수 있습니다.\n먼저 기존 항목을 삭제해주세요."
                )
                return
        
        # 기존 오버레이가 있고 keep_open이 False이면 제거
        if self.overlay and not keep_open:
            self.close_overlay()
        
        # 모드 및 강조 위치 설정
        if keep_open and self.overlay:
            # 기존 오버레이가 있으면 강조만 업데이트
            self.highlighted_position = highlight_number
            self.redraw_all_circles()
            return
        
        self.overlay_mode = mode
        self.highlighted_position = highlight_number
        
        # 메인 창 숨기기 (play 모드와 view 모드에서는 숨기지 않음)
        if mode == "add":
            # 메인 창이 이미 표시되어 있는지 확인
            try:
                if self.root.winfo_viewable():
                    self.root.withdraw()
            except:
                pass  # 창이 이미 없거나 오류 발생 시 무시
        
        # 전체 화면 오버레이 창 생성
        self.overlay = tk.Toplevel()
        self.overlay.attributes('-fullscreen', True)
        # view 모드일 때는 topmost를 설정하지 않음 (메인 창이 키 입력을 받을 수 있도록)
        if mode != "view":
            self.overlay.attributes('-topmost', True)
        self.overlay.attributes('-alpha', 0.3)  # 반투명
        self.overlay.overrideredirect(True)
        
        # add 모드일 때 ESC 키 바인딩을 가장 먼저 설정 (바로 ESC 가능하도록)
        if mode == "add":
            # 전역 ESC 키 바인딩 (오버레이가 키 입력을 받지 못할 경우를 대비) - 가장 먼저!
            self.root.bind_all('<Escape>', lambda e: self.handle_escape_in_add_mode(e))
            # 전역 키보드 후킹도 추가 (더 확실하게)
            try:
                keyboard.on_press_key('esc', lambda _: self.root.after(0, self.close_overlay_if_add_mode))
            except:
                pass
        
        # play 모드일 때는 TRANSPARENT를 설정하지 않음 (클릭이 작동하도록)
        # 대신 클릭할 때만 일시적으로 오버레이를 아래로 내림
        
        # view 모드일 때는 키 입력을 가로채지 않도록 설정
        if mode == "view":
            # 메인 창에 포커스 유지 및 최상위로
            self.root.lift()
            self.root.focus_force()
            # 리스트박스에 포커스 설정 (Delete 키 작동을 위해)
            self.root.after(150, lambda: self.position_listbox.focus_set())
        
        # 배경색 설정
        self.overlay.config(bg='black')
        
        # Canvas 생성 (전체 화면)
        screen_width = self.overlay.winfo_screenwidth()
        screen_height = self.overlay.winfo_screenheight()
        self.overlay_canvas = tk.Canvas(
            self.overlay,
            width=screen_width,
            height=screen_height,
            highlightthickness=0,
            bg='black'
        )
        self.overlay_canvas.pack(fill=tk.BOTH, expand=True)
        
        # 캔버스가 완전히 준비될 때까지 대기 (비동기로 처리하여 ESC 키 즉시 응답 가능)
        self.overlay.update_idletasks()
        self.overlay.update()
        
        # 기존에 저장된 위치에 동그라미 그리기
        self.redraw_all_circles()
        
        # 모드에 따라 마우스 클릭 이벤트 바인딩
        if mode == "add":
            self.overlay_canvas.bind('<Button-1>', self.on_canvas_click)
            # ESC 키로 종료 (오버레이와 캔버스 모두에 바인딩)
            self.overlay.bind('<Escape>', lambda e: self.close_overlay())
            self.overlay_canvas.bind('<Escape>', lambda e: self.close_overlay())
            # 오버레이에 포커스 설정 (키 입력을 받기 위해) - 즉시 + 지연 둘 다
            try:
                self.overlay.focus_set()
                self.overlay_canvas.focus_set()
            except:
                pass
            self.overlay.after(50, lambda: self.safe_focus_overlay())
            # 안내 메시지 표시
            self.show_instruction()
        elif mode == "play":
            # 실행 모드에서는 ESC로 중지
            self.overlay.bind('<Escape>', lambda e: self.stop_play())
            self.overlay_canvas.bind('<Escape>', lambda e: self.stop_play())
            # 실행 모드 안내 메시지
            self.show_play_instruction()
        else:
            # ESC 키로 종료
            self.overlay.bind('<Escape>', lambda e: self.close_overlay())
            self.overlay_canvas.bind('<Escape>', lambda e: self.close_overlay())
            # 메인 창에도 ESC 키 바인딩 (view 모드일 때)
            if mode == "view":
                self.root.bind('<Escape>', lambda e: self.close_overlay())
                # 보기 모드 안내 메시지
                self.show_view_instruction()
                # 메인 창 포커스 유지 (키 입력을 받을 수 있도록)
                self.root.after(100, lambda: self.root.focus_force())
                
                # 동그라미 드래그로 좌표 변경 기능
                self.overlay_canvas.bind('<Button-1>', self.on_circle_drag_start)
                self.overlay_canvas.bind('<B1-Motion>', self.on_circle_drag_motion)
                self.overlay_canvas.bind('<ButtonRelease-1>', self.on_circle_drag_end)
        
    def show_instruction(self):
        """오버레이에 안내 메시지 표시 (추가 모드)"""
        screen_width = self.overlay.winfo_screenwidth()
        screen_height = self.overlay.winfo_screenheight()
        
        # 반투명한 배경 박스
        self.overlay_canvas.create_rectangle(
            screen_width // 2 - 200,
            screen_height // 2 - 60,
            screen_width // 2 + 200,
            screen_height // 2 + 60,
            fill='black',
            outline='white',
            width=2,
            stipple='gray50'
        )
        
        # 안내 텍스트
        self.overlay_canvas.create_text(
            screen_width // 2,
            screen_height // 2 - 20,
            text="화면을 클릭하여 위치를 추가하세요",
            font=("맑은 고딕", 14, "bold"),
            fill='white'
        )
        self.overlay_canvas.create_text(
            screen_width // 2,
            screen_height // 2 + 20,
            text="ESC 키를 눌러 종료",
            font=("맑은 고딕", 11),
            fill='yellow'
        )
        
        # 3초 후 안내 메시지 제거
        self.overlay.after(3000, self.remove_instruction)
        
    def show_view_instruction(self):
        """오버레이에 안내 메시지 표시 (보기 모드)"""
        screen_width = self.overlay.winfo_screenwidth()
        screen_height = self.overlay.winfo_screenheight()
        
        # 반투명한 배경 박스 (더 크게)
        self.overlay_canvas.create_rectangle(
            screen_width // 2 - 220,
            screen_height // 2 - 55,
            screen_width // 2 + 220,
            screen_height // 2 + 55,
            fill='black',
            outline='white',
            width=2,
            stipple='gray50'
        )
        
        # 안내 텍스트
        if self.highlighted_position:
            self.overlay_canvas.create_text(
                screen_width // 2,
                screen_height // 2 - 25,
                text=f"{self.highlighted_position}번 위치 확인",
                font=("맑은 고딕", 14, "bold"),
                fill='white'
            )
        self.overlay_canvas.create_text(
            screen_width // 2,
            screen_height // 2 + 5,
            text="동그라미를 드래그하여 좌표 변경 가능",
            font=("맑은 고딕", 11),
            fill='cyan'
        )
        self.overlay_canvas.create_text(
            screen_width // 2,
            screen_height // 2 + 30,
            text="ESC 키를 눌러 종료",
            font=("맑은 고딕", 11),
            fill='yellow'
        )
        
        # 3초 후 안내 메시지 제거
        self.overlay.after(3000, self.remove_instruction)
        
    def show_play_instruction(self):
        """오버레이에 안내 메시지 표시 (실행 모드)"""
        screen_width = self.overlay.winfo_screenwidth()
        screen_height = self.overlay.winfo_screenheight()
        
        # 반투명한 배경 박스
        self.overlay_canvas.create_rectangle(
            screen_width // 2 - 200,
            screen_height // 2 - 40,
            screen_width // 2 + 200,
            screen_height // 2 + 40,
            fill='black',
            outline='white',
            width=2,
            stipple='gray50'
        )
        
        # 안내 텍스트
        self.overlay_canvas.create_text(
            screen_width // 2,
            screen_height // 2 - 10,
            text="반복 실행 중...",
            font=("맑은 고딕", 14, "bold"),
            fill='white'
        )
        self.overlay_canvas.create_text(
            screen_width // 2,
            screen_height // 2 + 15,
            text="ESC 키를 눌러 중지",
            font=("맑은 고딕", 11),
            fill='yellow'
        )
        
        # 3초 후 안내 메시지 제거
        self.overlay.after(3000, self.remove_instruction)
        
    def remove_instruction(self):
        """안내 메시지 제거"""
        if self.overlay_canvas:
            try:
                # 안내 메시지 아이템들을 태그로 관리하거나, 
                # 또는 모든 아이템 중에서 원 아이템이 아닌 것만 찾아서 삭제
                # 간단하게는 마지막 4개 아이템 중에서 원 아이템이 아닌 것만 삭제
                all_items = self.overlay_canvas.find_all()
                # 원 아이템 ID 목록 (circle, text, outer_circle)
                circle_ids = set()
                for item_tuple in self.circle_items:
                    if len(item_tuple) >= 2:
                        circle_ids.add(item_tuple[0])  # circle
                        circle_ids.add(item_tuple[1])  # text
                        if len(item_tuple) > 2 and item_tuple[2] is not None:
                            circle_ids.add(item_tuple[2])  # outer_circle
                
                # 원 아이템이 아닌 마지막 아이템들 제거 (안내 메시지)
                items_to_delete = []
                for item in reversed(all_items):
                    if item not in circle_ids:
                        items_to_delete.append(item)
                        if len(items_to_delete) >= 4:  # 사각형 + 텍스트 2개 + 기타
                            break
                
                for item in items_to_delete:
                    try:
                        self.overlay_canvas.delete(item)
                    except:
                        pass
            except Exception as e:
                print(f"안내 메시지 제거 오류: {str(e)}")
        
    def on_canvas_click(self, event):
        """Canvas 클릭 이벤트 처리"""
        x, y = event.x, event.y
        
        # 이미 최대 개수에 도달했으면 클릭 무시
        if len(self.positions) >= self.max_positions:
            return
        
        # 위치 저장
        position_data = {
            "number": len(self.positions) + 1,
            "x": x,
            "y": y
        }
        self.positions.append(position_data)
        
        # 넘버링 재정렬
        self.renumber_positions()
        
        # 동그라미 다시 그리기 (번호 업데이트를 위해)
        self.redraw_all_circles()
        
        # 저장
        self.save_positions()
        
        # 상태 업데이트
        self.update_status()
        self.update_position_list()
        
        # 최대 개수에 도달하면 클릭만 막고 오버레이는 유지
        if len(self.positions) >= self.max_positions:
            # 클릭 이벤트 제거
            if self.overlay_canvas:
                self.overlay_canvas.unbind('<Button-1>')
            # 안내 메시지 표시
            screen_width = self.overlay.winfo_screenwidth()
            screen_height = self.overlay.winfo_screenheight()
            self.overlay_canvas.create_text(
                screen_width // 2,
                screen_height - 50,
                text=f"{self.max_positions}개 위치가 모두 저장되었습니다. ESC 키를 눌러 종료하세요.",
                font=("맑은 고딕", 14, "bold"),
                fill='yellow'
            )
        
    def draw_circle(self, x, y, number, highlight=False):
        """동그라미와 번호 그리기"""
        if not self.overlay_canvas:
            return
        
        # 오버레이와 캔버스가 유효한지 확인
        try:
            if not self.overlay or not self.overlay.winfo_exists():
                return
        except:
            return
        
        # 강조 표시 여부에 따라 색상 및 크기 변경
        outer_circle = None
        if highlight:
            radius = 30
            outline_color = '#FF0000'  # 빨간색
            fill_color = '#FFD700'  # 금색
            outline_width = 5  # 더 두꺼운 테두리
            # 추가 외곽 테두리 (더 눈에 띄게)
            outer_circle = self.overlay_canvas.create_oval(
                x - 35, y - 35,
                x + 35, y + 35,
                outline='#FF4444',
                width=2,
                fill=''
            )
        else:
            radius = 20
            outline_color = '#FFD700'  # 금색
            fill_color = '#FFD700'  # 금색
            outline_width = 2
        
        # 동그라미 그리기
        circle = self.overlay_canvas.create_oval(
            x - radius, y - radius,
            x + radius, y + radius,
            outline=outline_color,
            width=outline_width,
            fill=fill_color,
            stipple='gray50'
        )
        
        # 번호 텍스트
        text_font_size = 14 if highlight else 12
        text = self.overlay_canvas.create_text(
            x, y,
            text=str(number),
            font=("맑은 고딕", text_font_size, "bold"),
            fill='black'
        )
        
        # 참조 저장
        if outer_circle:
            self.circle_items.append((circle, text, outer_circle, x, y, number, highlight))
        else:
            self.circle_items.append((circle, text, None, x, y, number, highlight))
        
    def redraw_all_circles(self):
        """저장된 모든 위치에 동그라미 다시 그리기"""
        if not self.overlay_canvas:
            return
        
        # 오버레이와 캔버스가 유효한지 확인
        try:
            if not self.overlay or not self.overlay.winfo_exists():
                return
        except:
            return
        
        try:
            # 기존 동그라미 모두 삭제 (안전하게)
            for item in self.circle_items:
                try:
                    if len(item) >= 2:
                        # 캔버스 아이템이 존재하는지 확인 후 삭제
                        try:
                            if self.overlay_canvas:
                                self.overlay_canvas.delete(item[0])  # circle
                        except:
                            pass
                        try:
                            if self.overlay_canvas:
                                self.overlay_canvas.delete(item[1])  # text
                        except:
                            pass
                        if len(item) > 2 and item[2] is not None:  # outer_circle
                            try:
                                if self.overlay_canvas:
                                    self.overlay_canvas.delete(item[2])
                            except:
                                pass
                except:
                    pass
            
            # 리스트 초기화
            self.circle_items.clear()
            
            # 캔버스 업데이트 강제 실행 (더 확실하게)
            try:
                self.overlay_canvas.update_idletasks()
                self.overlay.update_idletasks()
            except:
                pass
            
            # 저장된 모든 위치에 동그라미 다시 그리기
            for pos in self.positions:
                # 강조 표시 여부 확인
                highlight = (self.highlighted_position is not None and 
                            pos['number'] == self.highlighted_position)
                self.draw_circle(pos['x'], pos['y'], pos['number'], highlight)
            
            # 캔버스 업데이트 강제 실행 (더 확실하게)
            try:
                self.overlay_canvas.update_idletasks()
                self.overlay.update_idletasks()
            except:
                pass
        except Exception as e:
            print(f"동그라미 다시 그리기 오류: {str(e)}")
            import traceback
            traceback.print_exc()
            # 오류 발생 시에도 최소한 현재 위치들을 다시 그리기 시도
            try:
                if self.overlay_canvas:
                    self.circle_items.clear()
                    for pos in self.positions:
                        highlight = (self.highlighted_position is not None and 
                                    pos['number'] == self.highlighted_position)
                        self.draw_circle(pos['x'], pos['y'], pos['number'], highlight)
            except:
                pass
            
    def handle_escape_in_add_mode(self, event):
        """add 모드에서 ESC 키 처리"""
        if self.overlay_mode == "add" and self.overlay:
            self.close_overlay()
    
    def close_overlay_if_add_mode(self):
        """add 모드일 때만 오버레이 닫기 (전역 키보드 후킹용)"""
        try:
            if self.overlay_mode == "add" and self.overlay:
                self.close_overlay()
        except:
            pass
    
    def safe_focus_overlay(self):
        """오버레이에 안전하게 포커스 설정"""
        try:
            if self.overlay and self.overlay.winfo_exists():
                self.overlay.focus_set()
                if self.overlay_canvas:
                    self.overlay_canvas.focus_set()
        except:
            pass
    
    def close_overlay(self):
        """오버레이 닫기"""
        try:
            # add 모드일 때 전역 ESC 바인딩 제거
            if self.overlay_mode == "add":
                try:
                    self.root.unbind_all('<Escape>')
                except:
                    pass
                # 전역 키보드 ESC 후킹 해제 및 F5 후킹 재설정
                try:
                    keyboard.unhook_all()
                except:
                    pass
                # F5 후킹 다시 설정
                self.root.after(100, self.setup_global_f5_hook)
            
            if self.overlay:
                try:
                    # 오버레이가 존재하는지 확인 후 닫기
                    if self.overlay.winfo_exists():
                        self.overlay.destroy()
                except:
                    pass
                finally:
                    self.overlay = None
                    self.overlay_canvas = None
                    self.circle_items.clear()
                    self.dragging_position_index = None
            
            # 메인 창 다시 표시 (add 모드인 경우만)
            if self.overlay_mode == "add":
                try:
                    if not self.root.winfo_viewable():
                        self.root.deiconify()
                        self.root.update_idletasks()
                except:
                    pass
            
            # view 모드였으면 ESC 바인딩 제거
            if self.overlay_mode == "view":
                try:
                    self.root.unbind('<Escape>')
                except:
                    pass
            
            self.update_status()
        except Exception as e:
            print(f"오버레이 닫기 오류: {str(e)}")
            # 오류 발생 시에도 상태 정리
            try:
                self.overlay = None
                self.overlay_canvas = None
                self.circle_items.clear()
            except:
                pass
            # F5 후킹 다시 설정
            try:
                self.root.after(100, self.setup_global_f5_hook)
            except:
                pass
        
    def update_status(self):
        """상태 표시 업데이트"""
        self.status_label.config(text=f"저장된 위치: {len(self.positions)}/{self.max_positions}")
        
    def update_position_list(self):
        """저장된 위치 목록 업데이트"""
        self.position_listbox.delete(0, tk.END)
        for pos in self.positions:
            display_text = f"{pos['number']}번 - X: {pos['x']}, Y: {pos['y']}"
            self.position_listbox.insert(tk.END, display_text)
            
    def renumber_positions(self):
        """저장된 위치의 번호를 1부터 순서대로 재정렬"""
        for i, pos in enumerate(self.positions, 1):
            pos['number'] = i
            
    def delete_selected(self):
        """선택된 항목 삭제 (확인 메시지 포함)"""
        selection = self.position_listbox.curselection()
        if not selection:
            messagebox.showinfo("알림", "삭제할 항목을 선택해주세요.")
            return
            
        index = selection[0]
        pos = self.positions[index]
        
        if messagebox.askyesno("확인", f"위치 {pos['number']}번을 삭제하시겠습니까?"):
            self.positions.pop(index)
            # 넘버링 재정렬
            self.renumber_positions()
            # 오버레이가 열려있으면 동그라미 다시 그리기
            if self.overlay and self.overlay_canvas:
                self.redraw_all_circles()
            # 목록 및 상태 업데이트
            self.update_position_list()
            self.update_status()
            self.save_positions()
            messagebox.showinfo("완료", "위치가 삭제되었습니다.")
    
    def handle_delete_key(self, event):
        """Delete 키 처리 (오버레이 중에도 작동)"""
        # 리스트박스에 포커스가 있거나 선택된 항목이 있을 때만 삭제
        focus_widget = self.root.focus_get()
        if focus_widget == self.position_listbox or self.position_listbox.curselection():
            self.delete_selected_immediate(event)
    
    def delete_selected_immediate(self, event=None):
        """선택된 항목 즉시 삭제 (확인 없음)"""
        selection = self.position_listbox.curselection()
        if not selection:
            return
            
        index = selection[0]
        if index >= len(self.positions):
            return
            
        self.positions.pop(index)
        # 넘버링 재정렬
        self.renumber_positions()
        # 오버레이가 열려있으면 동그라미 다시 그리기
        if self.overlay and self.overlay_canvas:
            self.redraw_all_circles()
        # 목록 및 상태 업데이트
        self.update_position_list()
        self.update_status()
        self.save_positions()
            
    def find_circle_at_position(self, x, y):
        """클릭 위치에서 동그라미 찾기 (반환: 인덱스 또는 None)"""
        for i, pos in enumerate(self.positions):
            # 동그라미 반경 30픽셀 내 클릭 확인
            dx = x - pos['x']
            dy = y - pos['y']
            distance = (dx * dx + dy * dy) ** 0.5
            if distance <= 35:  # 클릭 영역을 약간 넓게
                return i
        return None
    
    def on_circle_drag_start(self, event):
        """동그라미 드래그 시작"""
        try:
            # 클릭한 위치에서 동그라미 찾기
            index = self.find_circle_at_position(event.x, event.y)
            if index is not None:
                self.dragging_position_index = index
                # 커서 변경
                self.overlay_canvas.config(cursor="fleur")
                # 드래그 시작 시 해당 항목 강조
                self.highlighted_position = self.positions[index]['number']
                self.redraw_all_circles()
                # 리스트박스에서도 선택
                self.position_listbox.selection_clear(0, tk.END)
                self.position_listbox.selection_set(index)
            else:
                self.dragging_position_index = None
        except Exception as e:
            print(f"드래그 시작 오류: {str(e)}")
            self.dragging_position_index = None
    
    def on_circle_drag_motion(self, event):
        """동그라미 드래그 중 - 실시간 위치 업데이트"""
        if self.dragging_position_index is None:
            return
        
        try:
            # 화면 범위 제한
            x = max(0, min(event.x, self.overlay.winfo_screenwidth()))
            y = max(0, min(event.y, self.overlay.winfo_screenheight()))
            
            # 위치 업데이트
            self.positions[self.dragging_position_index]['x'] = x
            self.positions[self.dragging_position_index]['y'] = y
            
            # 동그라미 다시 그리기
            self.redraw_all_circles()
            
            # 리스트 업데이트 (실시간)
            self.update_position_list()
            # 리스트박스 선택 유지
            self.position_listbox.selection_clear(0, tk.END)
            self.position_listbox.selection_set(self.dragging_position_index)
        except Exception as e:
            print(f"드래그 중 오류: {str(e)}")
    
    def on_circle_drag_end(self, event):
        """동그라미 드래그 종료 - 좌표 저장"""
        if self.dragging_position_index is None:
            return
        
        try:
            # 커서 원래대로
            self.overlay_canvas.config(cursor="")
            
            # 화면 범위 제한
            x = max(0, min(event.x, self.overlay.winfo_screenwidth()))
            y = max(0, min(event.y, self.overlay.winfo_screenheight()))
            
            # 최종 위치 저장
            self.positions[self.dragging_position_index]['x'] = x
            self.positions[self.dragging_position_index]['y'] = y
            
            # 저장
            self.save_positions()
            
            # UI 업데이트
            self.update_position_list()
            self.redraw_all_circles()
            
            # 리스트박스 선택 유지
            self.position_listbox.selection_clear(0, tk.END)
            self.position_listbox.selection_set(self.dragging_position_index)
        except Exception as e:
            print(f"드래그 종료 오류: {str(e)}")
        finally:
            self.dragging_position_index = None
    
    def on_listbox_select(self, event):
        """리스트박스 선택 시 동그라미 강조"""
        try:
            selection = self.position_listbox.curselection()
            if not selection:
                return
            
            index = selection[0]
            if index < len(self.positions):
                pos = self.positions[index]
                # 오버레이가 이미 열려있으면 강조만 업데이트
                if self.overlay and self.overlay_canvas:
                    self.highlighted_position = pos['number']
                    self.redraw_all_circles()
                # 오버레이가 없으면 view 모드로 오버레이 열기
                elif not self.is_playing:
                    self.show_overlay(mode="view", highlight_number=pos['number'], keep_open=False)
        except Exception as e:
            print(f"리스트박스 선택 오류: {str(e)}")
    
    def show_selected_position(self, event):
        """선택된 위치를 오버레이로 표시 (더블클릭)"""
        try:
            selection = self.position_listbox.curselection()
            if not selection:
                return
            
            index = selection[0]
            if index < len(self.positions):
                pos = self.positions[index]
                # 보기 모드로 오버레이 표시
                self.show_overlay(mode="view", highlight_number=pos['number'], keep_open=False)
        except Exception as e:
            print(f"위치 표시 오류: {str(e)}")
        
    def update_interval(self):
        """반복 주기 설정 업데이트"""
        try:
            self.interval = float(self.interval_var.get())
            if self.interval < 0.1:
                self.interval = 0.1
                self.interval_var.set(0.1)
            elif self.interval > 10.0:
                self.interval = 10.0
                self.interval_var.set(10.0)
            self.save_config()
        except:
            pass
            
    def clear_all(self):
        """모든 저장된 위치 삭제"""
        if not self.positions:
            messagebox.showinfo("알림", "삭제할 위치가 없습니다.")
            return
            
        if messagebox.askyesno("확인", "모든 저장된 위치를 삭제하시겠습니까?"):
            self.positions.clear()
            # 오버레이가 열려있으면 동그라미 모두 제거
            if self.overlay and self.overlay_canvas:
                self.overlay_canvas.delete("all")
                self.circle_items.clear()
            self.save_positions()
            self.update_position_list()
            self.update_status()
            messagebox.showinfo("완료", "모든 위치가 삭제되었습니다.")
        
    def save_positions(self):
        """저장된 위치를 파일에 저장"""
        try:
            with open(self.save_file, 'w', encoding='utf-8') as f:
                json.dump(self.positions, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"저장 오류: {str(e)}")
            
    def load_positions(self):
        """파일에서 저장된 위치 불러오기"""
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, 'r', encoding='utf-8') as f:
                    self.positions = json.load(f)
                    # 넘버링 확인 및 재정렬
                    for i, pos in enumerate(self.positions, 1):
                        pos['number'] = i
            except Exception as e:
                print(f"불러오기 오류: {str(e)}")
                self.positions = []
                
    def save_config(self):
        """설정을 파일에 저장"""
        try:
            config = {
                "interval": self.interval
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"설정 저장 오류: {str(e)}")
            
    def load_config(self):
        """파일에서 설정 불러오기"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.interval = config.get("interval", 0.5)
                    if self.interval < 0.1:
                        self.interval = 0.1
                    elif self.interval > 10.0:
                        self.interval = 10.0
            except Exception as e:
                print(f"설정 불러오기 오류: {str(e)}")
                self.interval = 0.5

    def toggle_play(self):
        """반복 실행 시작/중지"""
        if not self.positions:
            messagebox.showinfo("알림", "저장된 위치가 없습니다.")
            return
        
        if self.is_playing:
            # 실행 중이면 중지
            self.should_stop = True
            self.play_button.config(text="반복 실행 시작", bg="#2196F3")
            self.play_status_label.config(text="")
        else:
            # 실행 시작
            self.should_stop = False
            self.is_playing = True
            self.play_button.config(text="ESC/F5로 중지", bg="#FF5722")
            self.play_status_label.config(text="실행 중... ESC 또는 F5 키로 중지")
            
            # 오버레이는 표시하지 않음 (반복 실행 중에는 불필요)
            
            # 전역 ESC 및 F5 키 후킹 설정 (다른 프로그램에 포커스가 있어도 작동)
            try:
                keyboard.on_press_key('esc', lambda _: self.root.after(0, self.stop_play))
                keyboard.on_press_key('f5', lambda _: self.root.after(0, self.stop_play))
            except Exception as e:
                print(f"키보드 후킹 설정 오류: {str(e)}")
                # fallback: 일반 바인딩
                self.root.bind_all('<Escape>', lambda e: self.stop_play())
                self.root.bind_all('<F5>', lambda e: self.stop_play())
                self.root.focus_set()
            
            # 별도 스레드에서 실행
            thread = threading.Thread(target=self.play_sequence_loop, daemon=True)
            thread.start()
    
    def setup_global_f5_hook(self):
        """전역 F5 키 후킹 설정 (프로그램 시작 시)"""
        # tkinter 바인딩도 함께 설정 (프로그램 창에 포커스가 있을 때)
        try:
            self.root.bind_all('<F5>', lambda e: self.handle_f5_key())
            self.root.bind('<F5>', lambda e: self.handle_f5_key())
        except Exception as e:
            print(f"tkinter F5 바인딩 오류: {str(e)}")
        
        # 전역 키보드 후킹 (프로그램이 백그라운드에 있어도 작동)
        try:
            # 기존 후킹 해제
            keyboard.unhook_all()
            # 새로운 후킹 설정
            keyboard.on_press_key('f5', lambda _: self.root.after(0, self.handle_f5_key))
            self.f5_hook_registered = True
            print("F5 키 후킹 설정 완료")
        except Exception as e:
            print(f"전역 F5 키 후킹 설정 오류: {str(e)}")
            # 관리자 권한이 필요할 수 있습니다
            print("관리자 권한으로 실행하면 전역 후킹이 작동할 수 있습니다.")
    
    def handle_f5_key(self, event=None):
        """F5 키 처리 (전역 후킹 및 tkinter 바인딩)"""
        try:
            print(f"F5 키 감지됨 - is_playing: {self.is_playing}")  # 디버깅용
            # 실행 중이면 중지, 아니면 시작
            if self.is_playing:
                self.stop_play()
            else:
                self.toggle_play()
        except Exception as e:
            print(f"F5 키 처리 오류: {str(e)}")
            import traceback
            traceback.print_exc()
            
    def stop_play(self, event=None):
        """반복 실행 중지"""
        if self.is_playing:
            self.should_stop = True
            # UI 즉시 업데이트
            self.root.after(0, lambda: self.play_button.config(text="반복 실행 시작", bg="#2196F3"))
            self.root.after(0, lambda: self.play_status_label.config(text="중지 중..."))
            # 전역 키보드 후킹 해제 (ESC, F5)
            try:
                keyboard.unhook_all()
            except:
                pass
            # F5 후킹 다시 설정 (프로그램이 계속 실행 중이므로)
            self.root.after(100, self.setup_global_f5_hook)
            
    def find_target_window(self):
        """대상 프로그램(X-Win64-Shipping.exe)의 창 핸들 찾기 (현재 포커스된 창 우선)"""
        try:
            # 1. 현재 포그라운드(활성) 창 확인 (우선순위 최우선)
            current_fg = user32.GetForegroundWindow()
            if current_fg:
                try:
                    # 포그라운드 창의 프로세스 ID 확인
                    pid = ctypes.c_ulong()
                    user32.GetWindowThreadProcessId(current_fg, ctypes.byref(pid))
                    
                    # 포그라운드 창의 프로세스가 대상 프로그램인지 확인
                    try:
                        proc = psutil.Process(pid.value)
                        if proc.name() == self.target_process_name and user32.IsWindowVisible(current_fg):
                            # 현재 포그라운드 창이 대상 프로그램이면 그것을 사용
                            self.target_hwnd = current_fg
                            return current_fg
                    except:
                        pass
                except:
                    pass
            
            # 2. 캐시된 핸들이 유효하고 보이는지 확인
            if self.target_hwnd and user32.IsWindowVisible(self.target_hwnd):
                # 캐시된 핸들이 여전히 포그라운드인지 확인
                if current_fg == self.target_hwnd:
                    return self.target_hwnd
            
            # 3. 포그라운드 창이 대상 프로그램이 아니면, 모든 대상 프로그램 창 찾기
            # psutil을 사용하여 모든 대상 프로세스 찾기
            target_pids = []
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    if proc.info['name'] == self.target_process_name:
                        target_pids.append(proc.info['pid'])
                except:
                    continue
            
            if not target_pids:
                self.target_hwnd = None
                return None
            
            # 4. 포그라운드 창이 대상 프로그램 중 하나인지 확인
            if current_fg:
                try:
                    pid = ctypes.c_ulong()
                    user32.GetWindowThreadProcessId(current_fg, ctypes.byref(pid))
                    if pid.value in target_pids and user32.IsWindowVisible(current_fg):
                        self.target_hwnd = current_fg
                        return current_fg
                except:
                    pass
            
            # 5. 포그라운드 창이 아니면, 첫 번째 찾은 창 사용 (또는 포그라운드가 된 창 찾기)
            found_hwnds = []
            
            def enum_windows_proc(hwnd, lParam):
                try:
                    pid = ctypes.c_ulong()
                    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                    if pid.value in target_pids and user32.IsWindowVisible(hwnd):
                        found_hwnds.append(hwnd)
                        # 포그라운드 창이면 우선 저장
                        if hwnd == current_fg:
                            found_hwnds.insert(0, hwnd)  # 맨 앞에 추가
                except:
                    pass
                return True  # 모든 창 확인
            
            EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.wintypes.HWND, ctypes.POINTER(ctypes.c_long))
            user32.EnumWindows(EnumWindowsProc(enum_windows_proc), None)
            
            if found_hwnds:
                # 포그라운드 창이 있으면 우선, 없으면 첫 번째 창 사용
                self.target_hwnd = found_hwnds[0]
                return self.target_hwnd
            
            self.target_hwnd = None
            return None
        except Exception as e:
            print(f"창 찾기 오류: {str(e)}")
            return None
    
    def store_our_window_handle(self):
        """우리 프로그램의 창 핸들 저장"""
        try:
            # tkinter root 윈도우의 HWND 가져오기
            # tkinter의 winfo_id()는 Windows에서 HWND와 동일한 정수를 반환
            hwnd_int = self.root.winfo_id()
            # 정수를 HWND 타입으로 변환
            self.our_hwnd = ctypes.wintypes.HWND(hwnd_int)
            print(f"우리 프로그램 창 핸들 저장: {self.our_hwnd}")
        except Exception as e:
            print(f"창 핸들 저장 실패: {e}")
            self.our_hwnd = None
    
    def bring_window_to_front(self, hwnd):
        """창을 최상위로 가져오고 포커스 설정 (우리 프로그램이 아닌 경우에만)"""
        try:
            if not hwnd:
                return False
            
            # 우리 프로그램의 창 핸들과 비교 (있으면)
            if self.our_hwnd and hwnd == self.our_hwnd:
                return False  # 우리 프로그램은 최상위로 만들지 않음
            
            # 현재 포그라운드 창 확인
            current_fg = user32.GetForegroundWindow()
            
            # 이미 대상 창이 포그라운드면 빠르게 반환
            if current_fg == hwnd:
                return True
            
            # 창 복원 (최소화되어 있으면)
            user32.ShowWindow(hwnd, SW_RESTORE)
            
            # 창을 최상위로 가져오기
            user32.BringWindowToTop(hwnd)
            
            # 포그라운드로 설정
            user32.SetForegroundWindow(hwnd)
            time.sleep(0.05)  # 최소 대기 시간
            
            # 활성 창으로 설정
            user32.SetActiveWindow(hwnd)
            
            return True
        except Exception as e:
            print(f"창을 최상위로 가져오기 실패: {e}")
            return False
    
    def click_at_position(self, x, y):
        """Windows API를 사용하여 강제 클릭 (대상 프로그램에 직접 메시지 전송)"""
        # 재시도 로직 (최대 2회)
        for attempt in range(2):
            try:
                # 대상 프로그램 창 찾기 (매번 찾아서 최신 상태 유지)
                target_hwnd = self.find_target_window()
                
                # 마우스 이동
                user32.SetCursorPos(x, y)
                time.sleep(0.08 if attempt > 0 else 0.05)  # 재시도 시 더 긴 대기
                
                # 방법 1: 대상 프로그램 창이 있으면 직접 메시지 보내기
                if target_hwnd:
                    # 창을 최상위로 가져오기 (클릭이 작동하도록)
                    if self.bring_window_to_front(target_hwnd):
                        time.sleep(0.05)  # 창 전환 후 추가 대기
                    
                    # 스크린 좌표를 클라이언트 좌표로 변환
                    pt = ctypes.wintypes.POINT(x, y)
                    
                    if user32.ScreenToClient(target_hwnd, ctypes.byref(pt)):
                        # 클라이언트 좌표로 LPARAM 생성
                        lparam = (pt.y << 16) | (pt.x & 0xFFFF)
                    else:
                        # 변환 실패 시 스크린 좌표 사용
                        lparam = (y << 16) | (x & 0xFFFF)
                    
                    # 가장 빠른 방법: SendInput으로 실제 마우스 입력 (가장 확실하고 빠름)
                    mouse_down = INPUT()
                    mouse_down.type = INPUT_MOUSE
                    mouse_down.mi = MOUSEINPUT(0, 0, 0, MOUSEEVENTF_LEFTDOWN, 0, None)
                    result_down = user32.SendInput(1, ctypes.byref(mouse_down), ctypes.sizeof(INPUT))
                    time.sleep(0.04)  # 클릭 간격 증가
                    
                    mouse_up = INPUT()
                    mouse_up.type = INPUT_MOUSE
                    mouse_up.mi = MOUSEINPUT(0, 0, 0, MOUSEEVENTF_LEFTUP, 0, None)
                    result_up = user32.SendInput(1, ctypes.byref(mouse_up), ctypes.sizeof(INPUT))
                    time.sleep(0.03)
                    
                    # SendMessage도 빠르게 시도
                    try:
                        user32.SendMessageW(target_hwnd, WM_LBUTTONDOWN, 0x0001, lparam)
                        time.sleep(0.02)
                        user32.SendMessageW(target_hwnd, WM_LBUTTONUP, 0, lparam)
                    except:
                        pass
                    
                    if result_down == 1 and result_up == 1:
                        return
                    elif attempt == 0:
                        continue  # 재시도
                
                # 방법 2: 해당 위치의 윈도우 핸들 가져오기
                pt = ctypes.wintypes.POINT(x, y)
                hwnd = user32.WindowFromPoint(ctypes.byref(pt))
                
                if hwnd:
                    # 창을 최상위로 가져오기
                    if self.bring_window_to_front(hwnd):
                        time.sleep(0.05)
                    
                    # SendInput으로 빠르게 클릭
                    mouse_down = INPUT()
                    mouse_down.type = INPUT_MOUSE
                    mouse_down.mi = MOUSEINPUT(0, 0, 0, MOUSEEVENTF_LEFTDOWN, 0, None)
                    result_down = user32.SendInput(1, ctypes.byref(mouse_down), ctypes.sizeof(INPUT))
                    time.sleep(0.04)
                    
                    mouse_up = INPUT()
                    mouse_up.type = INPUT_MOUSE
                    mouse_up.mi = MOUSEINPUT(0, 0, 0, MOUSEEVENTF_LEFTUP, 0, None)
                    result_up = user32.SendInput(1, ctypes.byref(mouse_up), ctypes.sizeof(INPUT))
                    time.sleep(0.03)
                    
                    if result_down == 1 and result_up == 1:
                        return
                    elif attempt == 0:
                        continue  # 재시도
                
                # 방법 3: SendInput 직접 사용
                mouse_down = INPUT()
                mouse_down.type = INPUT_MOUSE
                mouse_down.mi = MOUSEINPUT(0, 0, 0, MOUSEEVENTF_LEFTDOWN, 0, None)
                result1 = user32.SendInput(1, ctypes.byref(mouse_down), ctypes.sizeof(INPUT))
                time.sleep(0.04)
                
                mouse_up = INPUT()
                mouse_up.type = INPUT_MOUSE
                mouse_up.mi = MOUSEINPUT(0, 0, 0, MOUSEEVENTF_LEFTUP, 0, None)
                result2 = user32.SendInput(1, ctypes.byref(mouse_up), ctypes.sizeof(INPUT))
                
                if result1 == 1 and result2 == 1:
                    return
                elif attempt == 0:
                    continue  # 재시도
                    
            except Exception as e:
                if attempt == 0:
                    time.sleep(0.05)  # 재시도 전 대기
                    continue
                # 마지막 시도 실패 시 폴백으로 진행
        
        # 방법 4: mouse_event 사용 (빠른 폴백)
        try:
            user32.mouse_event(MOUSEEVENTF_LEFTDOWN, 0, 0, 0, None)
            time.sleep(0.03)
            user32.mouse_event(MOUSEEVENTF_LEFTUP, 0, 0, 0, None)
        except Exception as e:
            # 방법 5: pyautogui (최종 폴백)
            try:
                pyautogui.click(x, y)
            except Exception as e:
                pass
    
    def play_sequence_loop(self):
        """저장된 모든 위치를 순서대로 무한 반복 실행 (ESC까지)"""
        if not self.positions:
            self.root.after(0, lambda: messagebox.showinfo("알림", "저장된 위치가 없습니다."))
            return
        
        # 현재 설정된 반복 주기 가져오기
        current_interval = self.interval
        if current_interval < 0.1:
            current_interval = 0.1
        elif current_interval > 10.0:
            current_interval = 10.0
        
        # 이동 간격은 50ms로 고정 (더 빠르게)
        move_interval = 0.05  # 50ms
        
        try:
            while not self.should_stop:
                # 1번부터 5번까지 순서대로 실행
                for i, pos in enumerate(self.positions):
                    if self.should_stop:
                        break
                    
                    # Windows API를 사용한 강제 클릭
                    self.click_at_position(pos['x'], pos['y'])
                    
                    # 마지막 위치가 아니면 100ms 대기
                    if i < len(self.positions) - 1:
                        time.sleep(move_interval)
                
                # 전체 루틴 완료 후 반복 주기만큼 대기 (ESC 체크를 위해 작은 단위로 나눔)
                if not self.should_stop:
                    elapsed = 0
                    while elapsed < current_interval and not self.should_stop:
                        time.sleep(0.1)  # 100ms 단위로 체크
                        elapsed += 0.1
            
            # 실행 종료
            self.is_playing = False
            self.root.after(0, lambda: self.play_button.config(text="반복 실행 시작", bg="#2196F3"))
            self.root.after(0, lambda: self.play_status_label.config(text=""))
            # 전역 키보드 후킹 해제
            try:
                keyboard.unhook_all()
            except:
                pass
            try:
                self.root.unbind_all('<Escape>')
                self.root.unbind_all('<F5>')
            except:
                pass
            # F5 후킹 다시 설정 (프로그램이 계속 실행 중이므로)
            self.root.after(100, self.setup_global_f5_hook)
            
        except Exception as e:
            self.is_playing = False
            self.root.after(0, lambda: messagebox.showerror("오류", f"실행 중 오류가 발생했습니다: {str(e)}"))
            self.root.after(0, lambda: self.play_button.config(text="반복 실행 시작", bg="#2196F3"))
            self.root.after(0, lambda: self.play_status_label.config(text=""))
            # 전역 키보드 후킹 해제
            try:
                keyboard.unhook_all()
            except:
                pass
            # F5 후킹 다시 설정
            self.root.after(100, self.setup_global_f5_hook)

def main():
    # 프로그램 시작 시 비밀번호 확인
    # check_password()
    
    # 비밀번호 확인 후 메인 프로그램 시작
    root = tk.Tk()
    app = MouseRecorder(root)
    
    # 프로그램 종료 시 오버레이도 함께 종료
    def on_closing():
        if app.is_playing:
            app.should_stop = True
            time.sleep(0.2)  # 스레드 종료 대기
        if app.overlay:
            app.close_overlay()
        # 전역 키보드 후킹 해제
        try:
            keyboard.unhook_all()
        except:
            pass
        root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

if __name__ == "__main__":
    main()
