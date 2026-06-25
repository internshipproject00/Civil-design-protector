"""
=============================================================================
  SECURE BLUEPRINT & DESIGN PROTECTION SYSTEM
  Developed for: Gujarat Technological University (GTU) Internship Project
  4th Semester | Civil Engineering Department
  Technology: Python 3, Tkinter GUI, Fernet (AES-128) Encryption
=============================================================================
"""

import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from cryptography.fernet import Fernet, InvalidToken
import threading


# ─────────────────────────────────────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────
KEY_FILE       = "secret.key"
APP_TITLE      = "Secure Blueprint & Design Protection System"
ENC_EXTENSION  = ".enc"

# Professional civil-engineering inspired colour palette
BG_DARK        = "#0D1B2A"   # deep blueprint navy
BG_CARD        = "#1B2A3B"   # card surface
ACCENT_GOLD    = "#C8963E"   # engineering gold / CAD layer colour
ACCENT_STEEL   = "#4A90D9"   # steel blue
TEXT_LIGHT     = "#E8EDF2"   # near-white
TEXT_MUTED     = "#7A8FA6"   # muted label
SUCCESS_GREEN  = "#2ECC71"
ERROR_RED      = "#E74C3C"
WARN_AMBER     = "#F39C12"
FONT_HEADING   = ("Segoe UI", 18, "bold")
FONT_SUBHEAD   = ("Segoe UI", 11, "bold")
FONT_BODY      = ("Segoe UI", 10)
FONT_SMALL     = ("Segoe UI", 9)
FONT_MONO      = ("Consolas", 9)


# ─────────────────────────────────────────────────────────────────────────────
#  CORE CRYPTOGRAPHY LOGIC
# ─────────────────────────────────────────────────────────────────────────────

def generate_key() -> bytes:
    """Generate a new 256-bit Fernet key (URL-safe base64-encoded AES-128-CBC key)."""
    return Fernet.generate_key()


def save_key(key: bytes, path: str = KEY_FILE) -> None:
    with open(path, "wb") as f:
        f.write(key)


def load_key(path: str = KEY_FILE) -> bytes:
    with open(path, "rb") as f:
        return f.read()


def encrypt_file(file_path: str, key: bytes) -> str:
    """
    Read the target file in binary mode, encrypt its bytes using Fernet
    (AES-128-CBC + HMAC-SHA256), and write the ciphertext to a new .enc file.
    Returns the path of the encrypted output file.
    """
    fernet = Fernet(key)
    with open(file_path, "rb") as f:
        original_data = f.read()

    encrypted_data = fernet.encrypt(original_data)

    output_path = file_path + ENC_EXTENSION
    with open(output_path, "wb") as f:
        f.write(encrypted_data)

    return output_path


def decrypt_file(enc_file_path: str, key: bytes) -> str:
    """
    Read the .enc ciphertext file, verify the HMAC integrity token, decrypt
    using Fernet (AES-128-CBC), and write the plaintext back to the original
    filename (strips the .enc extension).
    Returns the path of the decrypted output file.
    Raises InvalidToken if the key is wrong or the file has been tampered with.
    """
    fernet = Fernet(key)
    with open(enc_file_path, "rb") as f:
        encrypted_data = f.read()

    decrypted_data = fernet.decrypt(encrypted_data)   # raises InvalidToken on failure

    if enc_file_path.endswith(ENC_EXTENSION):
        output_path = enc_file_path[: -len(ENC_EXTENSION)]
    else:
        output_path = enc_file_path + ".decrypted"

    with open(output_path, "wb") as f:
        f.write(decrypted_data)

    return output_path


# ─────────────────────────────────────────────────────────────────────────────
#  TKINTER APPLICATION CLASS
# ─────────────────────────────────────────────────────────────────────────────

class SecureBlueprintApp(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.resizable(False, False)
        self.configure(bg=BG_DARK)
        self._center_window(860, 620)
        self._build_ui()

    # ── window helpers ────────────────────────────────────────────────────────

    def _center_window(self, w: int, h: int):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - w) // 2
        y  = (sh - h) // 2
        self.geometry(f"{w}x{h}+{x}+{y}")

    # ── UI construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        # ── Header bar ──────────────────────────────────────────────────────
        header = tk.Frame(self, bg=ACCENT_GOLD, height=6)
        header.pack(fill="x", side="top")

        title_frame = tk.Frame(self, bg=BG_DARK, pady=18)
        title_frame.pack(fill="x")

        tk.Label(
            title_frame,
            text="🔒  Secure Blueprint & Design Protection System",
            font=FONT_HEADING,
            bg=BG_DARK,
            fg=TEXT_LIGHT,
        ).pack()
        tk.Label(
            title_frame,
            text="AES-Grade File Encryption for Civil Engineering Assets",
            font=FONT_SMALL,
            bg=BG_DARK,
            fg=TEXT_MUTED,
        ).pack()

        # ── Thin separator ───────────────────────────────────────────────────
        tk.Frame(self, bg=ACCENT_GOLD, height=1).pack(fill="x", padx=30)

        # ── Main content area ────────────────────────────────────────────────
        content = tk.Frame(self, bg=BG_DARK, padx=30, pady=20)
        content.pack(fill="both", expand=True)

        # Left column: action cards
        left = tk.Frame(content, bg=BG_DARK)
        left.pack(side="left", fill="y", padx=(0, 20))

        # Right column: status log
        right = tk.Frame(content, bg=BG_DARK)
        right.pack(side="right", fill="both", expand=True)

        # ── Action cards ─────────────────────────────────────────────────────
        self._build_key_card(left)
        self._build_encrypt_card(left)
        self._build_decrypt_card(left)

        # ── Activity log ─────────────────────────────────────────────────────
        self._build_log_panel(right)

        # ── Status bar ───────────────────────────────────────────────────────
        self._build_status_bar()

    def _card(self, parent, title: str, subtitle: str, icon: str) -> tk.Frame:
        """Create a uniform card widget and return its inner body frame."""
        outer = tk.Frame(parent, bg=BG_CARD, bd=0, relief="flat", padx=16, pady=14)
        outer.pack(fill="x", pady=(0, 12))

        hdr = tk.Frame(outer, bg=BG_CARD)
        hdr.pack(fill="x")

        tk.Label(hdr, text=icon, font=("Segoe UI Emoji", 18),
                 bg=BG_CARD, fg=ACCENT_GOLD).pack(side="left", padx=(0, 8))

        txt = tk.Frame(hdr, bg=BG_CARD)
        txt.pack(side="left", fill="x")
        tk.Label(txt, text=title, font=FONT_SUBHEAD,
                 bg=BG_CARD, fg=TEXT_LIGHT).pack(anchor="w")
        tk.Label(txt, text=subtitle, font=FONT_SMALL,
                 bg=BG_CARD, fg=TEXT_MUTED, wraplength=300, justify="left").pack(anchor="w")

        body = tk.Frame(outer, bg=BG_CARD)
        body.pack(fill="x", pady=(10, 0))
        return body

    def _action_btn(self, parent, label: str, command, color=ACCENT_STEEL) -> tk.Button:
        return tk.Button(
            parent,
            text=label,
            font=FONT_SUBHEAD,
            bg=color,
            fg="#FFFFFF",
            activebackground=ACCENT_GOLD,
            activeforeground="#000000",
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
            command=command,
        )

    # ── Card builders ─────────────────────────────────────────────────────────

    def _build_key_card(self, parent):
        body = self._card(
            parent,
            "Step 1 — Generate Security Key",
            "Creates a unique 256-bit Fernet key and saves it as 'secret.key'.\n"
            "Keep this file safe — without it, encrypted files cannot be recovered.",
            "🗝️",
        )
        row = tk.Frame(body, bg=BG_CARD)
        row.pack(fill="x")
        self._action_btn(row, " Generate & Save Key", self._on_generate_key, ACCENT_GOLD).pack(side="left")
        self.key_status_lbl = tk.Label(row, text="", font=FONT_SMALL, bg=BG_CARD, fg=TEXT_MUTED)
        self.key_status_lbl.pack(side="left", padx=10)

    def _build_encrypt_card(self, parent):
        body = self._card(
            parent,
            "Step 2 — Encrypt Civil Design File",
            "Select any .dwg, .pdf, .xlsx, .rvt or other project file.\n"
            "An encrypted '.enc' copy will be saved alongside the original.",
            "🔐",
        )
        self._action_btn(body, " Encrypt File", self._on_encrypt).pack(anchor="w")

    def _build_decrypt_card(self, parent):
        body = self._card(
            parent,
            "Step 3 — Decrypt Civil Design File",
            "Select the encrypted '.enc' file produced in Step 2.\n"
            "The original file is restored using the loaded 'secret.key'.",
            "🔓",
        )
        self._action_btn(body, " Decrypt File", self._on_decrypt, SUCCESS_GREEN).pack(anchor="w")

    # ── Log panel ─────────────────────────────────────────────────────────────

    def _build_log_panel(self, parent):
        tk.Label(parent, text="Activity Log", font=FONT_SUBHEAD,
                 bg=BG_DARK, fg=TEXT_MUTED).pack(anchor="w")

        log_frame = tk.Frame(parent, bg=BG_CARD, bd=0)
        log_frame.pack(fill="both", expand=True, pady=(6, 0))

        self.log_text = tk.Text(
            log_frame,
            bg=BG_CARD,
            fg=TEXT_LIGHT,
            font=FONT_MONO,
            relief="flat",
            wrap="word",
            state="disabled",
            padx=10,
            pady=8,
            cursor="arrow",
            selectbackground=ACCENT_STEEL,
        )
        scrollbar = ttk.Scrollbar(log_frame, orient="vertical",
                                   command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.log_text.pack(side="left", fill="both", expand=True)

        # Colour tags
        self.log_text.tag_configure("ok",   foreground=SUCCESS_GREEN)
        self.log_text.tag_configure("err",  foreground=ERROR_RED)
        self.log_text.tag_configure("warn", foreground=WARN_AMBER)
        self.log_text.tag_configure("info", foreground=ACCENT_STEEL)
        self.log_text.tag_configure("muted",foreground=TEXT_MUTED)

        self._log("System initialised. Ready to protect your civil design files.", "info")
        self._check_existing_key()

    # ── Status bar ────────────────────────────────────────────────────────────

    def _build_status_bar(self):
        bar = tk.Frame(self, bg="#0A1520", height=28)
        bar.pack(fill="x", side="bottom")
        bar.pack_propagate(False)

        self.status_var = tk.StringVar(value="● Ready")
        tk.Label(bar, textvariable=self.status_var, font=FONT_SMALL,
                 bg="#0A1520", fg=TEXT_MUTED, anchor="w").pack(side="left", padx=14)
        tk.Label(bar, text="GTU Civil Engineering | AES-128-CBC + HMAC-SHA256",
                 font=FONT_SMALL, bg="#0A1520", fg=TEXT_MUTED).pack(side="right", padx=14)

    # ── Logging helpers ───────────────────────────────────────────────────────

    def _log(self, message: str, tag: str = "info"):
        prefix = {"ok": "✔ ", "err": "✘ ", "warn": "⚠ ", "info": "ℹ ", "muted": "  "}.get(tag, "  ")
        self.log_text.configure(state="normal")
        self.log_text.insert("end", f"{prefix}{message}\n", tag)
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _set_status(self, text: str):
        self.status_var.set(f"● {text}")

    # ── Startup key check ─────────────────────────────────────────────────────

    def _check_existing_key(self):
        if os.path.exists(KEY_FILE):
            self.key_status_lbl.config(text="✔ secret.key found", fg=SUCCESS_GREEN)
            self._log(f"Existing key file detected: {os.path.abspath(KEY_FILE)}", "ok")
        else:
            self.key_status_lbl.config(text="⚠ No key found", fg=WARN_AMBER)
            self._log("No 'secret.key' found. Click 'Generate & Save Key' before encrypting.", "warn")

    # ── Button handlers ───────────────────────────────────────────────────────

    def _on_generate_key(self):
        """Generate a new Fernet key, warn if overwriting, then save."""
        try:
            if os.path.exists(KEY_FILE):
                overwrite = messagebox.askyesno(
                    "Overwrite Existing Key?",
                    "A 'secret.key' already exists.\n\n"
                    "⚠  WARNING: Generating a new key will make ALL previously\n"
                    "encrypted files PERMANENTLY unrecoverable!\n\n"
                    "Are you absolutely sure you want to replace it?",
                )
                if not overwrite:
                    self._log("Key generation cancelled by user.", "warn")
                    return

            key = generate_key()
            save_key(key)

            abs_path = os.path.abspath(KEY_FILE)
            self.key_status_lbl.config(text="✔ secret.key saved", fg=SUCCESS_GREEN)
            self._log(f"New security key generated and saved → {abs_path}", "ok")
            self._set_status("Security key generated successfully")

            messagebox.showinfo(
                "Key Generated Successfully",
                f"✔  Security key saved to:\n{abs_path}\n\n"
                "⚠  IMPORTANT: Back up this file immediately.\n"
                "Loss of 'secret.key' means your encrypted files\n"
                "cannot be decrypted — ever.",
            )
        except PermissionError:
            self._show_error("Permission denied while saving key file.\n"
                             "Try running the application with appropriate permissions.")
        except OSError as e:
            self._show_error(f"File system error: {e}")

    def _on_encrypt(self):
        """Open file dialog and encrypt the chosen file in a background thread."""
        if not os.path.exists(KEY_FILE):
            messagebox.showwarning(
                "Key Not Found",
                "No 'secret.key' file found.\n\n"
                "Please click 'Generate & Save Key' first.",
            )
            self._log("Encryption aborted — secret.key is missing.", "warn")
            return

        file_path = filedialog.askopenfilename(
            title="Select Civil Design File to Encrypt",
            filetypes=[
                ("All Files",             "*.*"),
                ("AutoCAD Drawing",       "*.dwg"),
                ("PDF Document",          "*.pdf"),
                ("Revit Project",         "*.rvt"),
                ("Excel Spreadsheet",     "*.xlsx *.xls"),
                ("Image Files",           "*.png *.jpg *.jpeg *.tif *.tiff"),
                ("ZIP Archive",           "*.zip"),
            ],
        )
        if not file_path:
            return   # user cancelled

        self._set_status("Encrypting…")
        threading.Thread(target=self._encrypt_worker, args=(file_path,), daemon=True).start()

    def _encrypt_worker(self, file_path: str):
        try:
            key         = load_key()
            output_path = encrypt_file(file_path, key)
            size_kb     = os.path.getsize(output_path) / 1024

            self._log(f"Encrypted: {os.path.basename(file_path)}", "ok")
            self._log(f"  → Output : {output_path}", "muted")
            self._log(f"  → Size   : {size_kb:.1f} KB", "muted")
            self._set_status("Encryption complete")

            messagebox.showinfo(
                "Encryption Successful",
                f"✔  File encrypted successfully!\n\n"
                f"Original file : {os.path.basename(file_path)}\n"
                f"Encrypted file: {os.path.basename(output_path)}\n"
                f"Location      : {os.path.dirname(output_path)}\n\n"
                "The encrypted '.enc' file is now safe to store or transfer.\n"
                "Only the correct 'secret.key' can unlock it.",
            )
        except FileNotFoundError:
            self._show_error(f"File not found:\n{file_path}")
        except PermissionError:
            self._show_error("Permission denied. Close the file if it is open in another application.")
        except OSError as e:
            self._show_error(f"File system error during encryption:\n{e}")

    def _on_decrypt(self):
        """Open file dialog limited to .enc files and decrypt in a background thread."""
        if not os.path.exists(KEY_FILE):
            messagebox.showwarning(
                "Key Not Found",
                "No 'secret.key' file found.\n\n"
                "Decryption requires the same key that was used to encrypt the file.",
            )
            self._log("Decryption aborted — secret.key is missing.", "warn")
            return

        file_path = filedialog.askopenfilename(
            title="Select Encrypted (.enc) File to Decrypt",
            filetypes=[
                ("Encrypted Files", "*.enc"),
                ("All Files",       "*.*"),
            ],
        )
        if not file_path:
            return

        self._set_status("Decrypting…")
        threading.Thread(target=self._decrypt_worker, args=(file_path,), daemon=True).start()

    def _decrypt_worker(self, enc_file_path: str):
        try:
            key         = load_key()
            output_path = decrypt_file(enc_file_path, key)

            self._log(f"Decrypted: {os.path.basename(enc_file_path)}", "ok")
            self._log(f"  → Restored : {output_path}", "muted")
            self._set_status("Decryption complete")

            messagebox.showinfo(
                "Decryption Successful",
                f"✔  File decrypted and restored!\n\n"
                f"Encrypted file : {os.path.basename(enc_file_path)}\n"
                f"Restored file  : {os.path.basename(output_path)}\n"
                f"Location       : {os.path.dirname(output_path)}\n\n"
                "You can now open the restored file in its original application.",
            )
        except FileNotFoundError:
            self._show_error(f"Encrypted file not found:\n{enc_file_path}")
        except InvalidToken:
            self._show_error(
                "Decryption FAILED — Invalid Key or Corrupted File\n\n"
                "Possible causes:\n"
                "  • Wrong 'secret.key' (key was regenerated after encryption)\n"
                "  • The '.enc' file has been modified or corrupted\n"
                "  • The selected file was not encrypted by this system\n\n"
                "Use the exact 'secret.key' that was active during encryption."
            )
            self._log("Decryption failed: InvalidToken — wrong key or tampered file.", "err")
        except PermissionError:
            self._show_error("Permission denied while writing decrypted output.")
        except OSError as e:
            self._show_error(f"File system error during decryption:\n{e}")

    # ── Shared error display ──────────────────────────────────────────────────

    def _show_error(self, message: str):
        self._log(message.splitlines()[0], "err")
        self._set_status("Error — see log")
        messagebox.showerror("Operation Failed", message)


# ─────────────────────────────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = SecureBlueprintApp()
    app.mainloop()

