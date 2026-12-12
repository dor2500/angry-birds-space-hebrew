# -*- coding: utf-8 -*-
import os
import re
import sys
import shutil
import subprocess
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


class SpaceInstallerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("מתקין העברית - ציפורים כועסות בחלל")
        self.root.geometry("620x520")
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
        self.res_var = tk.StringVar(value="1280x720")

        self._build_ui()
        self._load_config_lua()

    def _build_ui(self):
        # Header banner
        header = tk.Frame(self.root, bg="#0f2547", pady=16)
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
            text="חבילת תרגום מלאה לעברית + כלים מיוחדים למשחק",
            font=("Arial", 11),
            fg="#cbdcf7",
            bg="#0f2547",
        ).pack(pady=(4, 0))

        body = tk.Frame(self.root, bg="#09152b", padx=24, pady=16)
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
        path_row.pack(fill="x", pady=(6, 14))

        tk.Button(
            path_row,
            text="עיון...",
            command=self._browse_dir,
            bg="#1e3c72",
            fg="#ffffff",
            activebackground="#2a5298",
            activeforeground="#ffffff",
            relief="flat",
            padx=12,
            pady=5,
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

        # Main action buttons
        btn_row = tk.Frame(body, bg="#09152b")
        btn_row.pack(fill="x", pady=(4, 14))

        tk.Button(
            btn_row,
            text="התקן תרגום לעברית",
            command=self.install_patch,
            bg="#56ab2f",
            fg="#ffffff",
            activebackground="#449024",
            activeforeground="#ffffff",
            relief="flat",
            font=("Arial", 12, "bold"),
            pady=10,
            cursor="hand2",
        ).pack(side="right", fill="x", expand=True, padx=(8, 0))

        tk.Button(
            btn_row,
            text="שחזר לאנגלית מקורית",
            command=self.restore_backup,
            bg="#b23b3b",
            fg="#ffffff",
            activebackground="#8f2d2d",
            activeforeground="#ffffff",
            relief="flat",
            font=("Arial", 11, "bold"),
            pady=10,
            cursor="hand2",
        ).pack(side="left", fill="x", expand=True, padx=(0, 8))

        # Cool Extras Panel
        extras = tk.LabelFrame(
            body,
            text="  כלים מיוחדים ומגניבים (הגדרות תצוגה)  ",
            font=("Arial", 10, "bold"),
            fg="#a8f028",
            bg="#0e1e3a",
            bd=1,
            relief="groove",
            padx=12,
            pady=10,
        )
        extras.pack(fill="x", pady=(0, 14))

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
            values=["1024x600", "1280x720", "1366x768", "1600x900", "1920x1080"],
            width=11,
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
        self.progress = ttk.Progressbar(body, mode="determinate", maximum=len(PATCH_REL_FILES))
        self.progress.pack(fill="x", pady=(0, 8))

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

        # Launch button
        tk.Button(
            body,
            text="הפעל את Angry Birds Space",
            command=self.launch_game,
            bg="#1e3c72",
            fg="#ffffff",
            activebackground="#2a5298",
            activeforeground="#ffffff",
            relief="flat",
            font=("Arial", 11, "bold"),
            pady=8,
            cursor="hand2",
        ).pack(fill="x", pady=(10, 0))

        self._log("מוכן להתקנה. בדוק שתיקיית המשחק נכונה ולחץ על 'התקן תרגום לעברית'.")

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
            w, h = self.res_var.get().split("x")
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

        try:
            for idx, rel in enumerate(PATCH_REL_FILES, start=1):
                dst = os.path.join(game_dir, rel)
                src = os.path.join(src_root, rel)
                bak = os.path.join(bak_root, rel)

                if os.path.exists(dst) and not os.path.exists(bak):
                    os.makedirs(os.path.dirname(bak), exist_ok=True)
                    shutil.copy2(dst, bak)

                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.copy2(src, dst)
                self.progress["value"] = idx
                self._log(f"[{idx}/{len(PATCH_REL_FILES)}] הותקן: {rel}")

            messagebox.showinfo("התקנה הושלמה!", "המשחק תורגם לעברית בהצלחה! אפשר להפעיל את המשחק.")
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
            for rel in PATCH_REL_FILES:
                bak = os.path.join(bak_root, rel)
                dst = os.path.join(game_dir, rel)
                if os.path.exists(bak):
                    shutil.copy2(bak, dst)
                    restored += 1
            self._log(f"שוחזרו {restored} קבצים מקוריים.")
            messagebox.showinfo("שחזור הושלם", "המשחק שוחזר לשפה האנגלית המקורית.")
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
