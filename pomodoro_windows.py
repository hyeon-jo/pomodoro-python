import threading
import time
import tkinter as tk
from tkinter import ttk

try:
    import winsound
except ImportError:
    winsound = None

class PomodoroWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("맥 뽀모도로")
        self.root.geometry("360x520")
        self.root.minsize(300, 420)
        self.root.resizable(True, True)

        self.presets = [5, 10, 15, 30, 60, 120]

        self.selected_minutes = 5
        self.remaining_seconds = 5 * 60
        self.is_running = False
        self.completed_count = 0
        self.session_kind = "focus"
        self.timer_id = None
        self.preset_active_bg = "#2563eb"
        self.preset_inactive_bg = "#e5e7eb"
        self.preset_inactive_fg = "#111827"

        self._build_ui()
        self.refresh_ui()
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

    @property
    def focus_seconds(self):
        return self.selected_minutes * 60

    @property
    def rest_seconds(self):
        return max(1, (self.selected_minutes * 60) // 2)

    @property
    def session_seconds(self):
        return self.focus_seconds if self.session_kind == "focus" else self.rest_seconds

    @property
    def session_color(self):
        return "red" if self.session_kind == "focus" else "blue"

    @property
    def session_title(self):
        return "집중 시간" if self.session_kind == "focus" else "휴식 시간"

    @property
    def formatted_time(self):
        minutes = self.remaining_seconds // 60
        seconds = self.remaining_seconds % 60
        return f"{minutes:02d}:{seconds:02d}"

    def _build_ui(self):
        container = tk.Frame(self.root)
        container.pack(fill="both", expand=True, padx=20, pady=16)

        tk.Label(
            container,
            text="맥 뽀모도로",
            font=("SF Pro Display", 30, "bold")
        ).pack(pady=(0, 16))

        tk.Label(container, text="시간 선택", font=("SF Pro Text", 13, "bold")).pack()
        self.selected_label = tk.Label(
            container,
            text=f"선택: {self.selected_minutes}분",
            font=("SF Pro Text", 11),
            fg="#666666"
        )
        self.selected_label.pack(pady=(2, 8))

        button_frame = tk.Frame(container)
        button_frame.pack(fill="x")
        for col in range(3):
            button_frame.grid_columnconfigure(col, weight=1, uniform="preset")
        self.preset_buttons = {}
        for index, minutes in enumerate(self.presets):
            row = index // 3
            col = index % 3
            button = tk.Button(
                button_frame,
                text=f"{minutes}분",
                command=lambda value=minutes: self.change_duration(value),
                height=1,
                fg=self.preset_inactive_fg,
                bg=self.preset_inactive_bg,
                activeforeground=self.preset_inactive_fg,
                activebackground=self.preset_inactive_bg,
                relief=tk.RAISED,
                bd=1
            )
            button.grid(row=row, column=col, padx=4, pady=4, sticky="ew")
            self.preset_buttons[minutes] = button

        self.refresh_preset_buttons()

        self.session_label = tk.Label(
            container,
            text=self.session_title,
            font=("SF Pro Text", 14, "bold"),
            fg=self.session_color
        )
        self.session_label.pack(pady=(16, 8))

        self.time_label = tk.Label(
            container,
            text=self.formatted_time,
            font=("SF Mono", 56, "bold"),
            fg="#111111"
        )
        self.time_label.pack()

        self.progress_var = tk.DoubleVar(value=0)
        self.progress = ttk.Progressbar(
            container,
            orient="horizontal",
            mode="determinate",
            maximum=1000,
            variable=self.progress_var,
            length=0
        )
        self.progress.pack(pady=(10, 0), fill="x")

        action_frame = tk.Frame(container)
        action_frame.pack(pady=(16, 6))

        self.start_button = tk.Button(
            action_frame,
            text="시작",
            font=("SF Pro Text", 12, "bold"),
            width=12,
            bg="#16a34a",
            fg="#111827",
            activeforeground="#111827",
            activebackground="#15803d",
            relief=tk.RAISED,
            bd=1,
            command=self.toggle_running
        )
        self.start_button.grid(row=0, column=0, padx=6, sticky="ew")

        self.reset_button = tk.Button(
            action_frame,
            text="초기화",
            font=("SF Pro Text", 12),
            width=12,
            bg="#f3f4f6",
            fg="#111827",
            activebackground="#e5e7eb",
            activeforeground="#111827",
            relief=tk.RAISED,
            bd=1,
            command=self.reset
        )
        self.reset_button.grid(row=0, column=1, padx=6, sticky="ew")
        action_frame.columnconfigure(0, weight=1)
        action_frame.columnconfigure(1, weight=1)

        tk.Button(
            container,
            text="앱 종료",
            font=("SF Pro Text", 10, "bold"),
            bg="#dc2626",
            fg="#111827",
            activeforeground="#111827",
            activebackground="#b91c1c",
            relief=tk.RAISED,
            bd=1,
            width=10,
            command=self._on_close
        ).pack(pady=(4, 10))

        footer = tk.Frame(container)
        footer.pack(side="bottom", fill="x", pady=(10, 0))

        self.completed_label = tk.Label(
            footer,
            text=f"완료: {self.completed_count}회",
            fg="#777777",
            font=("SF Pro Text", 11)
        )
        self.completed_label.pack()

        tk.Label(
            footer,
            text="종료 시 소리로만 알려줘요",
            fg="#888888",
            font=("SF Pro Text", 9)
        ).pack(pady=(4, 0))

    def change_duration(self, minutes):
        self.selected_minutes = minutes
        self.pause_timer()
        self.session_kind = "focus"
        self.remaining_seconds = self.focus_seconds
        self.refresh_ui()

    def toggle_running(self):
        if self.is_running:
            self.pause_timer()
            return
        self.start_timer()

    def start_timer(self):
        if self.remaining_seconds <= 0:
            self.remaining_seconds = self.session_seconds
        self.is_running = True
        self._tick()
        self.refresh_ui()

    def pause_timer(self):
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None
        self.is_running = False
        self.refresh_ui()

    def reset(self):
        self.pause_timer()
        self.session_kind = "focus"
        self.remaining_seconds = self.focus_seconds
        self.refresh_ui()

    def _tick(self):
        self.refresh_ui()
        if not self.is_running:
            return

        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self.timer_id = self.root.after(1000, self._tick)
        else:
            self.finish_session()

    def finish_session(self):
        ended_session = self.session_kind
        self.completed_count += 1
        self.play_alert_sound(ended_session == "focus")

        self.session_kind = "rest" if self.session_kind == "focus" else "focus"
        self.remaining_seconds = self.session_seconds
        self.start_timer()

    def play_alert_sound(self, is_focus_session):
        if winsound is None:
            self.root.bell()
            return

        sound = winsound.Beep
        if sound is None:
            self.root.bell()
            return

        frequency = 800 if is_focus_session else 1200
        duration_ms = 150

        def worker():
            for i in range(5):
                try:
                    sound(frequency, duration_ms)
                except Exception:
                    pass
                if i < 4:
                    time.sleep(1.0)

        threading.Thread(target=worker, daemon=True).start()

    def refresh_ui(self):
        self.selected_label.configure(text=f"선택: {self.selected_minutes}분")
        self.session_label.configure(text=self.session_title, fg=self.session_color)
        self.time_label.configure(text=self.formatted_time, fg=self.session_color)

        total = max(1, self.session_seconds)
        remaining_ratio = 1 - (self.remaining_seconds / total)
        self.progress_var.set(max(0.0, min(1000.0, remaining_ratio * 1000)))

        self.start_button.configure(text="일시정지" if self.is_running else "시작")
        self.completed_label.configure(text=f"완료: {self.completed_count}회")
        self.refresh_preset_buttons()
        self.start_button.configure(
            fg="#111827",
            bg="#16a34a",
            activeforeground="#111827",
            activebackground="#15803d"
        )

    def refresh_preset_buttons(self):
        for minutes, button in self.preset_buttons.items():
            if minutes == self.selected_minutes:
                button.configure(
                    bg=self.preset_active_bg,
                    fg=self.preset_inactive_fg,
                    activebackground=self.preset_active_bg,
                    activeforeground=self.preset_inactive_fg,
                    font=("SF Pro Text", 12, "bold")
                )
            else:
                button.configure(
                    bg=self.preset_inactive_bg,
                    fg=self.preset_inactive_fg,
                    activebackground=self.preset_inactive_bg,
                    activeforeground=self.preset_inactive_fg,
                    font=("SF Pro Text", 11)
                )

    def _on_close(self):
        self.pause_timer()
        self.root.destroy()

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = PomodoroWindow()
    app.run()
