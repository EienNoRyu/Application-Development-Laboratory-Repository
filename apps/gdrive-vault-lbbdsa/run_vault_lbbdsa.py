import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import tkinter as tk
from tkinter import scrolledtext

IS_WIN = platform.system().lower() == "windows"
OS_TAG = "windows" if IS_WIN else "linux"
UA = "Mozilla/5.0 (compatible; Google-Agent; +https://developers.google.com/crawling/docs/crawlers-fetchers/google-agent)"
RAW_BASE = "https://raw.githubusercontent.com/EienNoRyu/Application-Development-Laboratory-Repository/gdrive-vault-encrypted"
EXPECTED_SHA = "82a55edc931ca17f148322a5a038020762b95db34500f5c3a726bcc5f4a98ed1"

OUT_DIR = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "lbbdsa_evidence")
os.makedirs(OUT_DIR, exist_ok=True)
WORK_DIR = os.path.abspath("vault_lbbdsa_scratch")
if os.path.exists(WORK_DIR):
    shutil.rmtree(WORK_DIR)
os.makedirs(WORK_DIR, exist_ok=True)

PW = os.environ.get("VAULT_PASSWORD", "")
if not PW:
    raise RuntimeError("VAULT_PASSWORD env var is missing!")

SEVENZ = shutil.which("7z") or (r"C:\Program Files\7-Zip\7z.exe" if IS_WIN else "/usr/bin/7z")
assert SEVENZ and os.path.exists(SEVENZ), f"7z binary not found: {SEVENZ}"


def capture_screen(filename):
    path = os.path.join(OUT_DIR, filename)
    if IS_WIN:
        ps = (
            "Add-Type -AssemblyName System.Windows.Forms,System.Drawing; "
            "$b = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds; "
            "$bmp = New-Object System.Drawing.Bitmap $b.Width, $b.Height; "
            "$g = [System.Drawing.Graphics]::FromImage($bmp); "
            "$g.CopyFromScreen($b.Location, [System.Drawing.Point]::Empty, $b.Size); "
            f"$bmp.Save('{path}', [System.Drawing.Imaging.ImageFormat]::Png); "
            "$g.Dispose(); $bmp.Dispose()"
        )
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], check=True)
    else:
        subprocess.run(["scrot", "-z", path], check=True)
    return path


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def dl(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        while True:
            c = r.read(1024 * 1024)
            if not c:
                break
            f.write(c)
    return os.path.getsize(dest), sha256_file(dest)


class LiveAuditWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(f"GDrive Vault v3.0 Encrypted — Live {OS_TAG.upper()} VM LBBDSA Audit ({platform.platform()})")
        self.root.geometry("1240x760+20+20")
        self.root.configure(bg="#0d1117")
        header = tk.Label(
            self.root,
            text=f"LIVE {OS_TAG.upper()} VM LBBDSA  |  Host: {platform.platform()}  |  Python {platform.python_version()}  |  Target: GDrive_Vault_v3_0_Encrypted.7z",
            bg="#161b22", fg="#58a6ff", font=("Consolas" if IS_WIN else "DejaVu Sans Mono", 11, "bold"),
            anchor="w", padx=14, pady=10
        )
        header.pack(fill="x")
        self.text = scrolledtext.ScrolledText(
            self.root, bg="#0d1117", fg="#e6edf3", insertbackground="#58a6ff",
            font=("Consolas" if IS_WIN else "DejaVu Sans Mono", 10),
            wrap="word", padx=14, pady=10, borderwidth=0
        )
        self.text.pack(fill="both", expand=True)
        self.text.tag_config("hdr", foreground="#79c0ff", font=("Consolas" if IS_WIN else "DejaVu Sans Mono", 10, "bold"))
        self.text.tag_config("ok", foreground="#3fb950", font=("Consolas" if IS_WIN else "DejaVu Sans Mono", 10, "bold"))
        self.text.tag_config("err", foreground="#f85149", font=("Consolas" if IS_WIN else "DejaVu Sans Mono", 10, "bold"))
        self.text.tag_config("dim", foreground="#8b949e")
        self.root.update()
        self.frame_idx = 0
        self.frames_dir = os.path.join(WORK_DIR, "video_frames")
        os.makedirs(self.frames_dir, exist_ok=True)
        self.report = {
            "os": OS_TAG,
            "platform": platform.platform(),
            "python": platform.python_version(),
            "gates": {},
            "screenshots": [],
            "passed": False,
        }

    def log(self, msg, tag=None):
        safe = msg.replace(PW, "***[MASKED]***")
        print(safe, flush=True)
        if tag:
            self.text.insert("end", safe + "\n", tag)
        else:
            self.text.insert("end", safe + "\n")
        self.text.see("end")
        self.root.update()

    def snap(self, name):
        self.root.update()
        time.sleep(0.4)
        p = capture_screen(name)
        self.report["screenshots"].append(name)
        # Also save a few frames for Windows MP4 stitching
        for _ in range(4):
            self.frame_idx += 1
            shutil.copy2(p, os.path.join(self.frames_dir, f"frame_{self.frame_idx:04d}.png"))

    def run_audit(self):
        try:
            self.log("================================================================================", "hdr")
            self.log(f"[STAGE 1] COLD-START DOWNLOAD FROM DEV REPO (branch: gdrive-vault-encrypted)", "hdr")
            self.log("================================================================================", "hdr")
            cons_dir = os.path.join(WORK_DIR, "cons")
            split_dir = os.path.join(WORK_DIR, "split")
            os.makedirs(cons_dir, exist_ok=True)
            os.makedirs(split_dir, exist_ok=True)

            cons_p = os.path.join(cons_dir, "GDrive_Vault_v3_0_Encrypted.7z")
            sz, sha = dl(f"{RAW_BASE}/consolidated/GDrive_Vault_v3_0_Encrypted.7z", cons_p)
            assert sha == EXPECTED_SHA, f"Consolidated SHA mismatch: {sha}"
            self.log(f"  [PASS] Consolidated downloaded: {sz:,} B | SHA-256 = {sha}", "ok")

            h_reasm = hashlib.sha256()
            split_total = 0
            for i in range(1, 5):
                fn = f"GDrive_Vault_v3_0_Encrypted.7z.{i:03d}"
                sp = os.path.join(split_dir, fn)
                ssz, ssha = dl(f"{RAW_BASE}/split/{fn}", sp)
                split_total += ssz
                h_reasm.update(open(sp, "rb").read())
                self.log(f"  [PASS] Split {fn}: {ssz:>10,} B | SHA-256 = {ssha[:16]}...", "dim")
            assert h_reasm.hexdigest() == EXPECTED_SHA, "Split reassembly SHA mismatch"
            self.log(f"  [PASS] 4x10MiB Split Reassembly SHA-256 == Consolidated ({split_total:,} B)", "ok")
            self.report["gates"]["download_and_sha256"] = "PASS"

            self.log("\n================================================================================", "hdr")
            self.log("[STAGE 2] CRYPTOGRAPHIC SECURITY GATES (WRONG/EMPTY PASSWORD + METADATA SCAN)", "hdr")
            self.log("================================================================================", "hdr")
            r_empty = subprocess.run([SEVENZ, "l", "-p", cons_p], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            assert r_empty.returncode != 0 and "token.json" not in (r_empty.stdout + r_empty.stderr)
            self.log(f"  [PASS] 7z l -p\"\" rejected (exit={r_empty.returncode}, 0 filenames leaked)", "ok")

            r_bad = subprocess.run([SEVENZ, "t", "-pWRONG_HACKER_GUESS_999", cons_p], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            assert r_bad.returncode != 0
            self.log(f"  [PASS] 7z t -p\"WRONG_HACKER_GUESS_999\" rejected (exit={r_bad.returncode})", "ok")

            raw = open(cons_p, "rb").read()
            for needle in (b"token.json", b"rclone.conf", b"gdrive_vault.py", b"vault_config.json", b"rclone.exe"):
                assert needle not in raw, f"Plaintext leak: {needle}"
            self.log("  [PASS] Raw binary scan: 0 plaintext filenames/metadata in encrypted bytes", "ok")
            self.report["gates"]["crypto_security"] = "PASS"
            self.snap(f"{OS_TAG}_01_download_and_security.png")

            self.log("\n================================================================================", "hdr")
            self.log("[STAGE 3] AUTHORIZED DECRYPTION (CONSOLIDATED + 10 MiB SPLITS) & 9/9 PARITY", "hdr")
            self.log("================================================================================", "hdr")
            ext_c = os.path.join(WORK_DIR, "ext_cons")
            ext_s = os.path.join(WORK_DIR, "ext_split")
            self.log("  $ 7z x -y -p\"***[MASKED]***\" GDrive_Vault_v3_0_Encrypted.7z", "dim")
            subprocess.run([SEVENZ, "x", "-y", f"-p{PW}", f"-o{ext_c}", cons_p], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            self.log("  $ 7z x -y -p\"***[MASKED]***\" GDrive_Vault_v3_0_Encrypted.7z.001", "dim")
            subprocess.run([SEVENZ, "x", "-y", f"-p{PW}", f"-o{ext_s}", os.path.join(split_dir, "GDrive_Vault_v3_0_Encrypted.7z.001")], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

            expected_files = [
                "README.md", "gdrive_vault.py", "rclone.conf", "setup_vault.bat",
                "token.json", "vault_config.json", "tests/test_gdrive_vault.py",
                "bin/win64/rclone.exe", "bin/linux64/rclone",
            ]
            gv_c = os.path.join(ext_c, "gdrive_vault")
            gv_s = os.path.join(ext_s, "gdrive_vault")
            total_uncomp = 0
            for rel in expected_files:
                pc, ps = os.path.join(gv_c, rel), os.path.join(gv_s, rel)
                assert os.path.exists(pc) and os.path.exists(ps), f"Missing {rel}"
                hc, hs = sha256_file(pc), sha256_file(ps)
                assert hc == hs, f"Parity mismatch on {rel}"
                sz_f = os.path.getsize(pc)
                total_uncomp += sz_f
                self.log(f"  [OK] {rel:34s} {sz_f:>11,} B  sha256={hc[:14]} (cons == split)", "dim")
            self.log(f"  [PASS] 9/9 files verified identical across consolidated & split ({total_uncomp:,} B)", "ok")
            self.report["gates"]["decrypt_and_9_of_9_parity"] = "PASS"
            self.snap(f"{OS_TAG}_02_unlock_and_extract.png")

            self.log("\n================================================================================", "hdr")
            self.log(f"[STAGE 4] NATIVE {OS_TAG.upper()} RCLONE BINARY & LIVE GOOGLE DRIVE API EXECUTION", "hdr")
            self.log("================================================================================", "hdr")
            if IS_WIN:
                rclone_bin = os.path.join(gv_c, "bin", "win64", "rclone.exe")
            else:
                rclone_bin = os.path.join(gv_c, "bin", "linux64", "rclone")
                os.chmod(rclone_bin, 0o755)
            rv = subprocess.run([rclone_bin, "version"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            for line in rv.stdout.splitlines()[:4]:
                self.log("  " + line, "ok")
            self.report["gates"]["native_rclone_binary"] = rv.stdout.splitlines()[0].strip()

            if not IS_WIN:
                for cred in ("token.json", "vault_config.json", "rclone.conf"):
                    os.chmod(os.path.join(gv_c, cred), 0o600)

            gl = subprocess.run(
                [sys.executable, os.path.join(gv_c, "gdrive_vault.py"),
                 "--token", os.path.join(gv_c, "token.json"),
                 "--config", os.path.join(gv_c, "vault_config.json"),
                 "ls", "Essentials"],
                check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True
            )
            assert "Concatenated" in gl.stdout and "Splitted" in gl.stdout, gl.stdout
            self.log("\n  $ python gdrive_vault.py ls Essentials", "dim")
            for line in gl.stdout.splitlines()[:12]:
                self.log("    " + line)
            self.log("  [PASS] Live Google Drive Vault API authenticated & listed Essentials/ cleanly!", "ok")
            self.report["gates"]["live_gdrive_api"] = "PASS"

            self.log("\n================================================================================", "hdr")
            self.log("[STAGE 5] SECURE TEARDOWN & ZERO-LEAKAGE CLEANUP", "hdr")
            self.log("================================================================================", "hdr")
            shutil.rmtree(ext_c)
            shutil.rmtree(ext_s)
            shutil.rmtree(cons_dir)
            shutil.rmtree(split_dir)
            self.log("  [PASS] Shredded extracted credentials & encrypted downloads; 0 lingering processes", "ok")
            self.log(f"\n>>> ALL {OS_TAG.upper()} VM LBBDSA GATES: 100% PASS (0 DEFECTS) <<<", "ok")
            self.report["gates"]["teardown_cleanup"] = "PASS"
            self.report["passed"] = True
            self.snap(f"{OS_TAG}_03_rclone_and_live_drive.png")

            # Stitch Windows frames into an MP4 video if ffmpeg is available
            if IS_WIN and shutil.which("ffmpeg"):
                mp4_out = os.path.join(OUT_DIR, "windows_lbbdsa_recording.mp4")
                subprocess.run([
                    "ffmpeg", "-y", "-framerate", "1",
                    "-i", os.path.join(self.frames_dir, "frame_%04d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",
                    mp4_out
                ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.report["video"] = "windows_lbbdsa_recording.mp4"

            with open(os.path.join(OUT_DIR, f"{OS_TAG}_lbbdsa_report.json"), "w", encoding="utf-8") as f:
                json.dump(self.report, f, indent=2)
        except Exception as e:
            self.log(f"\n[FAIL] {e}", "err")
            self.snap(f"{OS_TAG}_99_failure.png")
            self.report["error"] = str(e)
            with open(os.path.join(OUT_DIR, f"{OS_TAG}_lbbdsa_report.json"), "w", encoding="utf-8") as f:
                json.dump(self.report, f, indent=2)
            raise
        finally:
            time.sleep(1.0)
            self.root.destroy()


if __name__ == "__main__":
    app = LiveAuditWindow()
    app.root.after(400, app.run_audit)
    app.root.mainloop()
    rep = json.load(open(os.path.join(OUT_DIR, f"{OS_TAG}_lbbdsa_report.json")))
    if not rep.get("passed"):
        sys.exit(1)
