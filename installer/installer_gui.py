# -*- coding: utf-8 -*-
import ctypes
import os
import re
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


def resource_path(rel_path):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, rel_path)
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), rel_path)


def find_game_dir():
    candidates = [
        os.path.join(os.path.expanduser("~"), "Documents", "Angry Birds Space"),
        r"C:\Program Files (x86)\Rovio\Angry Birds Space",
        r"C:\Program Files\Rovio\Angry Birds Space",
        r"C:\Program Files (x86)\Steam\steamapps\common\Angry Birds Space",
        r"C:\Program Files\Steam\steamapps\common\Angry Birds Space",
    ]
    for path in candidates:
        if os.path.exists(os.path.join(path, "AngryBirdsSpace.exe")):
            return path
    return candidates[0]


def play_mp3_async(path):
    def _worker():
        winmm = ctypes.windll.winmm
        alias = "ab_preview"
        winmm.mciSendStringW(f"close {alias}", None, 0, None)
        winmm.mciSendStringW(f'open "{path}" type mpegvideo alias {alias}', None, 0, None)
        winmm.mciSendStringW(f"play {alias}", None, 0, None)
    threading.Thread(target=_worker, daemon=True).start()


PATCH_REL_FILES = [
    r"data\localization\TEXTS_APPRATER.dat",
    r"data\localization\TEXTS_BASIC.dat",
    r"data\localization\TEXTS_LANGUAGE_SELECTION.dat",
    r"data\localization\TEXTS_MARKETING.dat",
    r"data\localization\TEXTS_OVI_STORE.dat",
    r"data\fonts\1024x768\FONT_SPACE_BASIC.dat",
    r"data\fonts\1024x768\FONT_SPACE_BASIC.png",
    r"data\fonts\1024x768\FONT_SPACE_BASIC_SMALL.dat",
    r"data\fonts\1024x768\FONT_SPACE_BASIC_SMALL.png",
    r"data\fonts\1024x768\FONT_SPACE_BIG_HEADLINE.dat",
    r"data\fonts\1024x768\FONT_SPACE_BIG_HEADLINE.png",
    r"data\fonts\1024x768\FONT_SPACE_SCORE_TEXT.dat",
    r"data\fonts\1024x768\FONT_SPACE_SCORE_TEXT.png",
    r"data\images\pc\EPISODESELECTION2_ELEMENTS_1.png",
    r"data\images\pc\MENU_ELEMENTS_1.png",
    r"data\images\pc\MENU_RESULT_1.png",
    r"data\images\pc\RESULT_RESULT_1.png",
]

SOUND_PACKS = {
    "משולב: סופר מריו 8-ביט + קריינות עברית (מומלץ!)": "combo_mario_tts",
    "סופר מריו רטרו 8-ביט (קפיצות, מטבעות, ניצחון)": "mario_retro",
    "דיבוב TTS בעברית (אברי והילה)": "tts_hebrew",
    "ללא שינוי (סאונד מקורי)": None,
}


class SpaceInstallerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("מתקין העברית + מודים - ציפורים כועסות בחלל")
        self.root.geometry("660x680")
        self.root.resizable(False, False)
        self.root.configure(bg="#09152b")

        ico = resource_path(os.path.join("installer", "app.ico"))
        if os.path.exists(ico):
            try:
                self.root.iconbitmap(ico)
            except Exception:
                pass

        self.game_dir_var = tk.StringVar(value=find_game_dir())
        self.fullscreen_var = tk.BooleanVar(value=False)
        self.res_var = tk.StringVar(value="3840x2160")
        self.chars_var = tk.BooleanVar(value=True)
        self.sound_pack_var = tk.StringVar(
            value="משולב: סופר מריו 8-ביט + קריינות עברית (מומלץ!)"
        )
        self.tts_test_var = tk.StringVar(value="שלום! ברוכים הבאים לציפורים כועסות בחלל!")

        self._build_ui()
        self._load_config_lua()

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#0f2547", pady=14)
        header.pack(fill="x")

        tk.Label(
            header,
            text="ציפורים כועסות בחלל",
            font=("Arial", 22, "bold"),
            fg="#a8f028",
            bg="#0f2547",
        ).pack()
        tk.Label(
            header,
            text="תרגום מלא לעברית • דיבוב TTS • אפקטים של סופר מריו • הגדרות תצוגה",
            font=("Arial", 10),
            fg="#cbdcf7",
            bg="#0f2547",
        ).pack(pady=(4, 0))

        body = tk.Frame(self.root, bg="#09152b", padx=22, pady=12)
        body.pack(fill="both", expand=True)

        # Folder selector
        tk.Label(
            body,
            text=":תיקיית המשחק (Angry Birds Space)",
            font=("Arial", 10, "bold"),
            fg="#ffffff",
            bg="#09152b",
            anchor="e",
        ).pack(fill="x")

        path_row = tk.Frame(body, bg="#09152b")
        path_row.pack(fill="x", pady=(4, 10))

        tk.Button(
            path_row,
            text="עיון...",
            command=self._browse_dir,
            bg="#1e3c72",
            fg="#ffffff",
            relief="flat",
            padx=12,
            pady=4,
            font=("Arial", 10, "bold"),
            cursor="hand2",
        ).pack(side="left", padx=(0, 8))

        tk.Entry(
            path_row,
            textvariable=self.game_dir_var,
            font=("Consolas", 10),
            bg="#102240",
            fg="#e8f1ff",
            insertbackground="#ffffff",
            relief="flat",
        ).pack(side="left", fill="x", expand=True, ipady=5)

        # Sound Pack Panel
        sfx_frame = tk.LabelFrame(
            body,
            text="  חבילות סאונד ומודים מיוחדים (TTS עברית / סופר מריו 8-ביט)  ",
            font=("Arial", 10, "bold"),
            fg="#ffd54f",
            bg="#0e1e3a",
            bd=1,
            relief="groove",
            padx=12,
            pady=10,
        )
        sfx_frame.pack(fill="x", pady=(0, 10))

        sfx_row1 = tk.Frame(sfx_frame, bg="#0e1e3a")
        sfx_row1.pack(fill="x")

        ttk.Combobox(
            sfx_row1,
            textvariable=self.sound_pack_var,
            values=list(SOUND_PACKS.keys()),
            state="readonly",
            width=46,
        ).pack(side="right", fill="x", expand=True, padx=(8, 0))

        tk.Button(
            sfx_row1,
            text="השמע דוגמה",
            command=self.preview_sound_pack,
            bg="#ff9800",
            fg="#000000",
            relief="flat",
            font=("Arial", 9, "bold"),
            padx=10,
            pady=4,
            cursor="hand2",
        ).pack(side="left")

        sfx_row2 = tk.Frame(sfx_frame, bg="#0e1e3a")
        sfx_row2.pack(fill="x", pady=(8, 0))

        tk.Checkbutton(
            sfx_frame,
            text="התקן דמויות קרוסאובר חדשות: מריו, לואיג'י, בובספוג ופיקאצ'ו (4K איכות גבוהה)",
            variable=self.chars_var,
            fg="#a8f028",
            bg="#0e1e3a",
            selectcolor="#09152b",
            activebackground="#0e1e3a",
            activeforeground="#ffffff",
            font=("Arial", 10, "bold"),
        ).pack(anchor="e", pady=(8, 0))

        tk.Button(
            sfx_row2,
            text="הקרא TTS חי",
            command=self.speak_live_tts,
            bg="#00897b",
            fg="#ffffff",
            relief="flat",
            font=("Arial", 9, "bold"),
            padx=10,
            pady=4,
            cursor="hand2",
        ).pack(side="left", padx=(0, 8))

        tk.Entry(
            sfx_row2,
            textvariable=self.tts_test_var,
            font=("Arial", 10),
            bg="#102240",
            fg="#ffffff",
            justify="right",
            relief="flat",
        ).pack(side="left", fill="x", expand=True, ipady=4)

        # Main action buttons
        btn_row = tk.Frame(body, bg="#09152b")
        btn_row.pack(fill="x", pady=(2, 10))

        tk.Button(
            btn_row,
            text="התקן עברית + חבילת סאונד",
            command=self.install_patch,
            bg="#56ab2f",
            fg="#ffffff",
            activebackground="#449024",
            relief="flat",
            font=("Arial", 12, "bold"),
            pady=9,
            cursor="hand2",
        ).pack(side="right", fill="x", expand=True, padx=(8, 0))

        tk.Button(
            btn_row,
            text="שחזר הכול למקור",
            command=self.restore_backup,
            bg="#b23b3b",
            fg="#ffffff",
            activebackground="#8f2d2d",
            relief="flat",
            font=("Arial", 11, "bold"),
            pady=9,
            cursor="hand2",
        ).pack(side="left", fill="x", expand=True, padx=(0, 8))

        # Display Extras Panel
        extras = tk.LabelFrame(
            body,
            text="  הגדרות תצוגה מתקדמות (config.lua)  ",
            font=("Arial", 10, "bold"),
            fg="#a8f028",
            bg="#0e1e3a",
            bd=1,
            relief="groove",
            padx=12,
            pady=8,
        )
        extras.pack(fill="x", pady=(0, 10))

        row1 = tk.Frame(extras, bg="#0e1e3a")
        row1.pack(fill="x")

        tk.Button(
            row1,
            text="שמור הגדרות תצוגה",
            command=self.save_config_lua,
            bg="#2b5876",
            fg="#ffffff",
            relief="flat",
            font=("Arial", 9, "bold"),
            padx=10,
            pady=4,
            cursor="hand2",
        ).pack(side="left")

        ttk.Combobox(
            row1,
            textvariable=self.res_var,
            values=["1024x600", "1280x720", "1366x768", "1920x1080", "2560x1440", "3840x2160 (4K)"],
            width=16,
            state="readonly",
        ).pack(side="right", padx=(6, 12))

        tk.Label(
            row1, text=":רזולוציה", font=("Arial", 10), fg="#e0ecff", bg="#0e1e3a"
        ).pack(side="right")

        tk.Checkbutton(
            row1,
            text="מסך מלא",
            variable=self.fullscreen_var,
            fg="#e0ecff",
            bg="#0e1e3a",
            selectcolor="#09152b",
            activebackground="#0e1e3a",
            activeforeground="#ffffff",
            font=("Arial", 10),
        ).pack(side="right", padx=14)

        # Progress & Log
        self.progress = ttk.Progressbar(body, mode="determinate", maximum=len(PATCH_REL_FILES) + 16)
        self.progress.pack(fill="x", pady=(0, 6))

        self.log_box = tk.Text(
            body,
            height=6,
            bg="#060f1f",
            fg="#9ec5ff",
            font=("Consolas", 9),
            relief="flat",
            state="disabled",
        )
        self.log_box.pack(fill="both", expand=True)

        tk.Button(
            body,
            text="הפעל את Angry Birds Space",
            command=self.launch_game,
            bg="#1e3c72",
            fg="#ffffff",
            activebackground="#2a5298",
            relief="flat",
            font=("Arial", 11, "bold"),
            pady=8,
            cursor="hand2",
        ).pack(fill="x", pady=(8, 0))

        self._log("מוכן! בחר חבילת סאונד ולחץ 'התקן עברית + חבילת סאונד'.")

    def _log(self, msg):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", msg + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")
        self.root.update_idletasks()

    def _browse_dir(self):
        chosen = filedialog.askdirectory(initialdir=self.game_dir_var.get())
        if chosen:
            self.game_dir_var.set(chosen)
            self._load_config_lua()

    def preview_sound_pack(self):
        pack_id = SOUND_PACKS.get(self.sound_pack_var.get())
        if not pack_id:
            self._log("נבחר סאונד מקורי (אין תצוגה מקדימה).")
            return
        sample = resource_path(
            os.path.join("patch_packs", pack_id, "data", "audio", "sfx", "level clear military a1.mp3")
        )
        if os.path.exists(sample):
            play_mp3_async(sample)
            self._log(f"משמיע דוגמה מתוך: {pack_id}")

    def speak_live_tts(self):
        txt = self.tts_test_var.get().strip().replace("'", "")
        if not txt:
            return
        self._log(f"מקריא: {txt}")
        def _worker():
            ps = (
                "Add-Type -AssemblyName System.Speech; "
                "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
                "$v = $s.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -eq 'he-IL' } | Select-Object -First 1; "
                "if ($v) { $s.SelectVoice($v.VoiceInfo.Name) }; "
                f"$s.Speak('{txt}'); $s.Dispose()"
            )
            subprocess.run(["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps])
        threading.Thread(target=_worker, daemon=True).start()

    def _load_config_lua(self):
        cfg_path = os.path.join(self.game_dir_var.get(), "config.lua")
        if not os.path.exists(cfg_path):
            return
        try:
            with open(cfg_path, "r", encoding="utf-8", errors="ignore") as f:
                txt = f.read()
            mw = re.search(r"width\s*=\s*(\d+)", txt)
            mh = re.search(r"height\s*=\s*(\d+)", txt)
            mf = re.search(r"fullscreen\s*=\s*(true|false)", txt)
            if mw and mh:
                self.res_var.set(f"{mw.group(1)}x{mh.group(1)}")
            if mf:
                self.fullscreen_var.set(mf.group(1) == "true")
        except Exception:
            pass

    def save_config_lua(self):
        cfg_path = os.path.join(self.game_dir_var.get(), "config.lua")
        if not os.path.exists(cfg_path):
            messagebox.showerror("שגיאה", "לא נמצא קובץ config.lua בתיקיית המשחק.")
            return
        try:
            w, h = self.res_var.get().split(" ")[0].split("x")
            fs = "true" if self.fullscreen_var.get() else "false"
            with open(cfg_path, "r", encoding="utf-8", errors="ignore") as f:
                txt = f.read()
            txt = re.sub(r"width\s*=\s*\d+", f"width = {w}", txt)
            txt = re.sub(r"height\s*=\s*\d+", f"height = {h}", txt)
            txt = re.sub(r"fullscreen\s*=\s*(true|false)", f"fullscreen = {fs}", txt)
            with open(cfg_path, "w", encoding="utf-8") as f:
                f.write(txt)
            self._log(f"הגדרות תצוגה עודכנו: {w}x{h}, מסך מלא={fs}")
            messagebox.showinfo("נשמר", "הגדרות התצוגה נשמרו בהצלחה!")
        except Exception as e:
            messagebox.showerror("שגיאה", str(e))

    def install_patch(self):
        game_dir = self.game_dir_var.get().strip()
        if not os.path.exists(os.path.join(game_dir, "AngryBirdsSpace.exe")):
            messagebox.showerror("שגיאה", "לא נמצא AngryBirdsSpace.exe בתיקייה שנבחרה.")
            return

        src_root = resource_path("patch_files")
        bak_root = os.path.join(game_dir, "bak", "hebrew_patch_backup")
        self.progress["value"] = 0
        step = 0

        try:
            for rel in PATCH_REL_FILES:
                dst = os.path.join(game_dir, rel)
                src = os.path.join(src_root, rel)
                bak = os.path.join(bak_root, rel)
                if os.path.exists(dst) and not os.path.exists(bak):
                    os.makedirs(os.path.dirname(bak), exist_ok=True)
                    shutil.copy2(dst, bak)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
                step += 1
                self.progress["value"] = step
                self._log(f"הותקן תרגום: {rel}")

            pack_id = SOUND_PACKS.get(self.sound_pack_var.get())
            if pack_id:
                sfx_src_dir = resource_path(os.path.join("patch_packs", pack_id, "data", "audio", "sfx"))
                for fn in os.listdir(sfx_src_dir):
                    rel = os.path.join("data", "audio", "sfx", fn)
                    dst = os.path.join(game_dir, rel)
                    bak = os.path.join(bak_root, rel)
                    if os.path.exists(dst) and not os.path.exists(bak):
                        os.makedirs(os.path.dirname(bak), exist_ok=True)
                        shutil.copy2(dst, bak)
                    shutil.copy2(os.path.join(sfx_src_dir, fn), dst)
                    step += 1
                    self.progress["value"] = step
                self._log(f"הותקנה חבילת סאונד: {pack_id}")

            if self.chars_var.get():
                char_src = resource_path(os.path.join("patch_packs", "characters_crossover", "data", "images", "pc", "INGAME_COMMON_BIRDS_1.png"))
                rel = os.path.join("data", "images", "pc", "INGAME_COMMON_BIRDS_1.png")
                dst = os.path.join(game_dir, rel)
                bak = os.path.join(bak_root, rel)
                if os.path.exists(dst) and not os.path.exists(bak):
                    os.makedirs(os.path.dirname(bak), exist_ok=True)
                    shutil.copy2(dst, bak)
                shutil.copy2(char_src, dst)
                self._log("הותקנו דמויות קרוסאובר: מריו, לואיג'י, בובספוג ופיקאצ'ו!")

            messagebox.showinfo("התקנה הושלמה!", "המשחק עודכן בהצלחה! אפשר להפעיל וליהנות.")
        except Exception as e:
            messagebox.showerror("שגיאה בהתקנה", str(e))

    def restore_backup(self):
        game_dir = self.game_dir_var.get().strip()
        bak_root = os.path.join(game_dir, "bak", "hebrew_patch_backup")
        if not os.path.exists(bak_root):
            messagebox.showwarning("אין גיבוי", "לא נמצאה תיקיית גיבוי (hebrew_patch_backup).")
            return
        try:
            restored = 0
            for root_dir, _, files in os.walk(bak_root):
                for fn in files:
                    bak = os.path.join(root_dir, fn)
                    rel = os.path.relpath(bak, bak_root)
                    dst = os.path.join(game_dir, rel)
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    shutil.copy2(bak, dst)
                    restored += 1
            self._log(f"שוחזרו {restored} קבצים מקוריים (טקסט + סאונד).")
            messagebox.showinfo("שחזור הושלם", "המשחק שוחזר במלואו לגרסה המקורית.")
        except Exception as e:
            messagebox.showerror("שגיאה בשחזור", str(e))

    def launch_game(self):
        exe = os.path.join(self.game_dir_var.get().strip(), "AngryBirdsSpace.exe")
        if not os.path.exists(exe):
            messagebox.showerror("שגיאה", "לא נמצא AngryBirdsSpace.exe.")
            return
        subprocess.Popen([exe], cwd=os.path.dirname(exe))
        self._log("המשחק הופעל!")


if __name__ == "__main__":
    root = tk.Tk()
    app = SpaceInstallerApp(root)
    root.mainloop()
