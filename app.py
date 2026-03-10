import os
import threading
import io
import zipfile
import json
import customtkinter as ctk
import requests
from tkinter import messagebox, filedialog

# --- MODERN THEME COLORS ---
BG_COLOR = "#0B0F19"
SURFACE_COLOR = "#1A1F2B" 
SIDEBAR_COLOR = "#111827"
PRIMARY_COLOR = "#3B82F6"
PRIMARY_HOVER = "#2563EB"
SUCCESS_COLOR = "#10B981"
SUCCESS_HOVER = "#059669"
DANGER_COLOR = "#F43F5E"
DANGER_HOVER = "#E11D48"

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class PythonAnywhereAPI:
    def __init__(self, username, token, host="www.pythonanywhere.com"):
        self.username = username
        self.token = token
        self.host = host
        self.base_url = f"https://{self.host}/api/v0/user/{self.username}"
        self.headers = {"Authorization": f"Token {self.token}"}
        
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def get_cpu_info(self):
        res = self.session.get(f"{self.base_url}/cpu/")
        res.raise_for_status()
        return res.json()

    def check_auth(self):
        try:
            self.get_cpu_info()
            return True
        except:
            return False

    def get_webapps(self):
        res = self.session.get(f"{self.base_url}/webapps/")
        res.raise_for_status()
        return res.json()

    def reload_webapp(self, domain_name):
        res = self.session.post(f"{self.base_url}/webapps/{domain_name}/reload/")
        res.raise_for_status()

    def disable_webapp(self, domain_name):
        res = self.session.post(f"{self.base_url}/webapps/{domain_name}/disable/")
        res.raise_for_status()
        
    def enable_webapp(self, domain_name):
        res = self.session.post(f"{self.base_url}/webapps/{domain_name}/enable/")
        res.raise_for_status()

    def get_dir_contents(self, path):
        res = self.session.get(f"{self.base_url}/files/path{path}")
        res.raise_for_status()
        return res.json()

    def get_file_content(self, path):
        res = self.session.get(f"{self.base_url}/files/path{path}")
        res.raise_for_status()
        return res.content

    def save_file_content(self, path, content):
        files = {"content": (os.path.basename(path), content)}
        res = self.session.post(f"{self.base_url}/files/path{path}", files=files)
        res.raise_for_status()

    def delete_file(self, path):
        res = self.session.delete(f"{self.base_url}/files/path{path}")
        res.raise_for_status()

    # Consoles
    def get_consoles(self):
        res = self.session.get(f"{self.base_url}/consoles/")
        res.raise_for_status()
        return res.json()

    def get_console_output(self, console_id):
        res = self.session.get(f"{self.base_url}/consoles/{console_id}/get_latest_output/")
        res.raise_for_status()
        return res.json()

    def create_console(self, executable="bash"):
        res = self.session.post(f"{self.base_url}/consoles/", json={"executable": executable})
        res.raise_for_status()
        return res.json()

    def send_console_input(self, console_id, text_input):
        res = self.session.post(f"{self.base_url}/consoles/{console_id}/send_input/", json={"input": text_input})
        res.raise_for_status()

    def kill_console(self, console_id):
        res = self.session.delete(f"{self.base_url}/consoles/{console_id}/")
        res.raise_for_status()

    # Scheduled Tasks
    def get_schedule(self):
        res = self.session.get(f"{self.base_url}/schedule/")
        res.raise_for_status()
        return res.json()

    def delete_schedule(self, task_id):
        res = self.session.delete(f"{self.base_url}/schedule/{task_id}/")
        res.raise_for_status()

    # Always On Tasks
    def get_always_on(self):
        res = self.session.get(f"{self.base_url}/always_on/")
        res.raise_for_status()
        return res.json()

    def restart_always_on(self, task_id):
        res = self.session.post(f"{self.base_url}/always_on/{task_id}/restart/")
        res.raise_for_status()


class EditorWindow(ctk.CTkToplevel):
    def __init__(self, parent, api, file_path):
        super().__init__(parent)
        self.title(f"Editing: {file_path}")
        self.geometry("800x600")
        self.api = api
        self.file_path = file_path

        self.textbox = ctk.CTkTextbox(self, font=ctk.CTkFont(family="Consolas", size=14))
        self.textbox.pack(fill="both", expand=True, padx=10, pady=10)

        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkButton(btn_frame, text="Save", command=self.save_file).pack(side="right", padx=5)
        ctk.CTkButton(btn_frame, text="Cancel", fg_color="red", command=self.destroy).pack(side="right", padx=5)
        
        self.load_file()

    def load_file(self):
        try:
            content = self.api.get_file_content(self.file_path)
            self.textbox.delete("1.0", ctk.END)
            self.textbox.insert("1.0", content.decode('utf-8'))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file: {e}")
            self.destroy()

    def save_file(self):
        content = self.textbox.get("1.0", ctk.END).encode('utf-8')
        try:
            self.api.save_file_content(self.file_path, content)
            messagebox.showinfo("Success", "File saved successfully!")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save file: {e}")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("PythonAnywhere Pro Manager")
        self.geometry("1100x750")
        self.configure(fg_color=BG_COLOR)

        self.api = None
        self.current_path = "/"
        self.file_list = []
        self.accounts = []
        
        self.cache_webapps = None
        self.cache_files = {}
        self.cache_ct = None

        self.connected_username = None
        self.connected_host = None

        # Sidebar setup
        self.sidebar_frame = ctk.CTkFrame(self, width=240, corner_radius=0, fg_color=SIDEBAR_COLOR)
        self.sidebar_frame.pack(side="left", fill="y")
        self.sidebar_frame.pack_propagate(False)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="⚡ PA Manager", font=ctk.CTkFont(size=24, weight="bold"), text_color=PRIMARY_COLOR)
        self.logo_label.pack(pady=40, padx=20)

        def add_sidebar_btn(text, cmd):
            btn = ctk.CTkButton(self.sidebar_frame, text=text, command=cmd, 
                                fg_color="transparent", hover_color=SURFACE_COLOR, 
                                anchor="w", font=ctk.CTkFont(size=16, weight="bold"), height=45, corner_radius=8)
            btn.pack(pady=5, padx=15, fill="x")
            return btn

        self.btn_settings = add_sidebar_btn("⚙️ Settings", self.show_settings)
        self.btn_webapps = add_sidebar_btn("🌐 Web Apps", self.show_webapps)
        self.btn_files = add_sidebar_btn("📁 File Manager", self.show_files)
        self.btn_consoles_tasks = add_sidebar_btn("💻 Consoles & Tasks", self.show_consoles_tasks)
        self.btn_database = add_sidebar_btn("🗄️ Database", self.show_database)

        # Main frame setup
        self.main_frame = ctk.CTkFrame(self, fg_color=BG_COLOR)
        self.main_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        self.frames = {}
        self.setup_settings_frame()
        self.setup_webapps_frame()
        self.setup_files_frame()
        self.setup_consoles_tasks_frame()
        self.setup_database_frame()

        self.show_settings()

    def hide_all_frames(self):
        for frame in self.frames.values():
            frame.pack_forget()

    # --- Settings Frame ---
    def setup_settings_frame(self):
        frame = ctk.CTkFrame(self.main_frame, fg_color=BG_COLOR)
        self.frames["settings"] = frame

        ctk.CTkLabel(frame, text="My Accounts", font=ctk.CTkFont(size=28, weight="bold")).pack(pady=(10, 20), anchor="w", padx=20)
        
        self.accounts_scroll = ctk.CTkScrollableFrame(frame, height=220, fg_color="transparent")
        self.accounts_scroll.pack(fill="x", padx=10)

        ctk.CTkLabel(frame, text="Add New Account", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(30, 15), anchor="w", padx=20)
        
        add_frame = ctk.CTkFrame(frame, fg_color=SURFACE_COLOR, corner_radius=12)
        add_frame.pack(pady=5, padx=20, fill="x")
        add_frame.columnconfigure(1, weight=1)
        
        ctk.CTkLabel(add_frame, text="Username:", font=ctk.CTkFont(size=14)).grid(row=0, column=0, padx=20, pady=20, sticky="e")
        self.entry_username = ctk.CTkEntry(add_frame, corner_radius=8, height=40)
        self.entry_username.grid(row=0, column=1, padx=20, pady=20, sticky="ew")

        ctk.CTkLabel(add_frame, text="API Token:", font=ctk.CTkFont(size=14)).grid(row=1, column=0, padx=20, pady=10, sticky="e")
        self.entry_token = ctk.CTkEntry(add_frame, show="*", corner_radius=8, height=40)
        self.entry_token.grid(row=1, column=1, padx=20, pady=10, sticky="ew")

        ctk.CTkLabel(add_frame, text="Host:", font=ctk.CTkFont(size=14)).grid(row=2, column=0, padx=20, pady=20, sticky="e")
        self.entry_host = ctk.CTkEntry(add_frame, corner_radius=8, height=40)
        self.entry_host.insert(0, "www.pythonanywhere.com")
        self.entry_host.grid(row=2, column=1, padx=20, pady=20, sticky="ew")

        ctk.CTkButton(add_frame, text="Save & Connect", fg_color=SUCCESS_COLOR, hover_color=SUCCESS_HOVER, corner_radius=8, height=45, font=ctk.CTkFont(weight="bold", size=15), command=self.add_and_connect).grid(row=3, column=0, columnspan=2, pady=20)

        self.lbl_status = ctk.CTkLabel(frame, text="Status: Waiting for connection", text_color="gray", font=ctk.CTkFont(size=15))
        self.lbl_status.pack(pady=10)
        
        self.cpu_frame = ctk.CTkFrame(frame, fg_color="transparent")
        self.cpu_frame.pack(pady=5)
        
        self.lbl_cpu = ctk.CTkLabel(self.cpu_frame, text="", font=ctk.CTkFont(size=15, weight="bold"))
        self.lbl_cpu.pack()

        self.load_config()

    def render_accounts(self):
        for w in self.accounts_scroll.winfo_children(): w.destroy()
        if not self.accounts:
            ctk.CTkLabel(self.accounts_scroll, text="No saved accounts. Add one below.", font=ctk.CTkFont(size=14, text_color="gray")).pack(pady=20)
            return

        for acc in self.accounts:
            f = ctk.CTkFrame(self.accounts_scroll, fg_color=SURFACE_COLOR, corner_radius=10)
            f.pack(fill="x", pady=6, padx=10)
            
            u, t, h = acc.get("username"), acc.get("token"), acc.get("host")
            is_connected = (self.connected_username == u and self.connected_host == h)
            
            ctk.CTkLabel(f, text=f"👤 {u}", font=ctk.CTkFont(size=16, weight="bold")).pack(side="left", padx=15, pady=15)
            ctk.CTkLabel(f, text=f"({h})", text_color="gray").pack(side="left")
            
            if is_connected:
                ctk.CTkButton(f, text="Connected", width=100, height=35, fg_color="#064E3B", hover_color="#064E3B", state="disabled", corner_radius=8).pack(side="right", padx=15, pady=15)
            else:
                ctk.CTkButton(f, text="Connect", width=100, height=35, fg_color=SUCCESS_COLOR, hover_color=SUCCESS_HOVER, corner_radius=8,
                              command=lambda u=u, t=t, h=h: self.connect_api(u, t, h)).pack(side="right", padx=15, pady=15)
                              
            ctk.CTkButton(f, text="Delete", width=80, height=35, fg_color=DANGER_COLOR, hover_color=DANGER_HOVER, corner_radius=8,
                          command=lambda acc=acc: self.delete_account(acc)).pack(side="right", padx=5, pady=15)

    def load_config(self):
        if os.path.exists("pa_config.json"):
            try:
                with open("pa_config.json", "r") as f:
                    data = json.load(f)
                    if isinstance(data, dict) and "accounts" in data:
                        self.accounts = data["accounts"]
                    elif isinstance(data, dict) and "username" in data:
                        # Migrate old config
                        self.accounts = [{"username": data["username"], "token": data["token"], "host": data.get("host", "www.pythonanywhere.com")}]
                    elif isinstance(data, list):
                        self.accounts = data
            except:
                pass
        self.render_accounts()

    def save_config(self):
        try:
            with open("pa_config.json", "w") as f:
                json.dump({"accounts": self.accounts}, f)
        except:
            pass

    def delete_account(self, acc):
        if acc in self.accounts:
            self.accounts.remove(acc)
            self.save_config()
            self.render_accounts()

    def add_and_connect(self):
        u = self.entry_username.get().strip()
        t = self.entry_token.get().strip()
        h = self.entry_host.get().strip()
        if not u or not t:
            messagebox.showerror("Error", "Username and Token are required.")
            return

        exists = False
        for acc in self.accounts:
            if acc["username"] == u and acc["host"] == h:
                acc["token"] = t
                exists = True
                break
        
        if not exists:
            self.accounts.append({"username": u, "token": t, "host": h})

        self.save_config()
        self.render_accounts()
        self.entry_username.delete(0, ctk.END)
        self.entry_token.delete(0, ctk.END)
        self.connect_api(u, t, h)

    def connect_api(self, username, token, host):
        self.lbl_status.configure(text=f"Status: Connecting to {username}...", text_color="yellow")
        self.api = PythonAnywhereAPI(username, token, host)
        
        self.cache_webapps = None
        self.cache_files = {}
        self.cache_ct = None
        
        def test():
            try:
                cpu_data = self.api.get_cpu_info()
                self.lbl_status.configure(text=f"Status: Connected. Pre-fetching data...", text_color="yellow")
                
                self.current_path = f"/home/{username}"
                
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                    f_webapps = executor.submit(self.api.get_webapps)
                    f_consoles = executor.submit(self.api.get_consoles)
                    f_schedule = executor.submit(self.api.get_schedule)
                    f_always_on = executor.submit(self.api.get_always_on)
                    f_files = executor.submit(self.api.get_dir_contents, self.current_path)

                    self.cache_webapps = f_webapps.result()
                    self.cache_ct = (f_consoles.result(), f_schedule.result(), f_always_on.result())
                    self.cache_files[self.current_path] = f_files.result()

                used = cpu_data.get('daily_cpu_total_usage_seconds', 0)
                limit = cpu_data.get('daily_cpu_limit_seconds', 0)
                
                self.connected_username = username
                self.connected_host = host
                
                self.after(0, lambda: self.lbl_cpu.configure(text=f"CPU Usage: {used:.2f} / {limit} seconds"))
                self.after(0, lambda: self.lbl_status.configure(text=f"Status: Connected and Ready ({username})", text_color="green"))
                self.after(0, self.render_accounts)
            except Exception as e:
                self.after(0, lambda: self.lbl_status.configure(text=f"Status: Connection Failed - {str(e)}", text_color="red"))
                self.api = None

        threading.Thread(target=test, daemon=True).start()

    def show_settings(self):
        self.hide_all_frames()
        self.frames["settings"].pack(fill="both", expand=True)

    # --- Webapps Frame ---
    def setup_webapps_frame(self):
        frame = ctk.CTkFrame(self.main_frame, fg_color=BG_COLOR)
        self.frames["webapps"] = frame

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", pady=10, padx=10)
        ctk.CTkLabel(header, text="🌐 Web Applications", font=ctk.CTkFont(size=28, weight="bold")).pack(side="left")

        self.webapps_scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent")
        self.webapps_scroll.pack(fill="both", expand=True, padx=0, pady=10)

    def refresh_webapps(self, force=False):
        if not self.api:
            messagebox.showwarning("Warning", "Please connect to the API in Settings first.")
            return

        if not force and self.cache_webapps is not None:
            self.populate_webapps(self.cache_webapps)
            def silent_fetch():
                try:
                    apps = self.api.get_webapps()
                    self.cache_webapps = apps
                    self.after(0, lambda: self.populate_webapps(apps))
                except: pass
            threading.Thread(target=silent_fetch, daemon=True).start()
            return

        for w in self.webapps_scroll.winfo_children(): w.destroy()
        ctk.CTkLabel(self.webapps_scroll, text="Fetching web apps...").pack()

        def fetch():
            try:
                apps = self.api.get_webapps()
                self.cache_webapps = apps
                self.after(0, lambda: self.populate_webapps(apps))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", str(e)))

        threading.Thread(target=fetch, daemon=True).start()

    def populate_webapps(self, apps):
        for w in self.webapps_scroll.winfo_children(): w.destroy()
        if not apps:
            ctk.CTkLabel(self.webapps_scroll, text="No web applications found.").pack(pady=20)
            return

        for app in apps:
            app_frame = ctk.CTkFrame(self.webapps_scroll, fg_color=SURFACE_COLOR, corner_radius=12)
            app_frame.pack(fill="x", pady=8, padx=10)

            domain = app.get("domain_name", "Unknown Domain")
            state = "Python version: " + str(app.get("python_version", "Unknown"))
            
            ctk.CTkButton(app_frame, text="🔄 Reload App", width=120, height=40, corner_radius=8, fg_color=PRIMARY_COLOR, hover_color=PRIMARY_HOVER, font=ctk.CTkFont(weight="bold"),
                          command=lambda d=domain: self.async_api_call(self.api.reload_webapp, d, "Reloaded!")).pack(side="right", padx=20, pady=20)
            
            info_frame = ctk.CTkFrame(app_frame, fg_color="transparent")
            info_frame.pack(side="left", fill="x", expand=True, padx=20, pady=20)
            ctk.CTkLabel(info_frame, text=domain, font=ctk.CTkFont(size=20, weight="bold"), text_color=PRIMARY_COLOR).pack(anchor="w")
            ctk.CTkLabel(info_frame, text=state, font=ctk.CTkFont(size=14, text_color="gray")).pack(anchor="w", pady=(5,0))

    def async_api_call(self, func, arg, success_msg, on_success=None):
        def task():
            try:
                func(arg)
                if success_msg:
                    self.after(0, lambda: messagebox.showinfo("Success", success_msg))
                if on_success:
                    self.after(0, on_success)
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", str(e)))
        threading.Thread(target=task, daemon=True).start()

    def show_webapps(self):
        self.hide_all_frames()
        self.frames["webapps"].pack(fill="both", expand=True)
        if self.api:
            self.refresh_webapps()

    # --- Files Frame ---
    def setup_files_frame(self):
        frame = ctk.CTkFrame(self.main_frame, fg_color=BG_COLOR)
        self.frames["files"] = frame

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", pady=10, padx=10)
        
        self.lbl_path = ctk.CTkLabel(header, text="📁 Path: /", font=ctk.CTkFont(size=22, weight="bold"))
        self.lbl_path.pack(side="left")

        btn_container = ctk.CTkFrame(header, fg_color="transparent")
        btn_container.pack(side="right")
        
        ctk.CTkButton(btn_container, text="➕ New File", width=110, height=38, corner_radius=8, font=ctk.CTkFont(weight="bold"), command=self.create_new_file).pack(side="right", padx=5)
        ctk.CTkButton(btn_container, text="📤 Upload", width=100, height=38, corner_radius=8, font=ctk.CTkFont(weight="bold"), command=self.upload_file).pack(side="right", padx=5)
        ctk.CTkButton(btn_container, text="📦 Download (ZIP)", width=140, height=38, corner_radius=8, fg_color=PRIMARY_COLOR, hover_color=PRIMARY_HOVER, font=ctk.CTkFont(weight="bold"), command=self.download_zip).pack(side="right", padx=5)
        ctk.CTkButton(btn_container, text="🐙 GitHub Deploy", width=140, height=38, corner_radius=8, fg_color=SUCCESS_COLOR, hover_color=SUCCESS_HOVER, font=ctk.CTkFont(weight="bold"), command=self.deploy_from_github).pack(side="right", padx=5)
        
        path_input_frame = ctk.CTkFrame(frame, fg_color="transparent")
        path_input_frame.pack(fill="x", padx=10, pady=10)
        
        self.entry_path = ctk.CTkEntry(path_input_frame, height=45, corner_radius=8, font=ctk.CTkFont(size=14), placeholder_text="Enter path manually (e.g. /home/yourname/mysite)")
        self.entry_path.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(path_input_frame, text="🚀 Go", width=60, height=45, corner_radius=8, fg_color=SURFACE_COLOR, hover_color="#2A3143", font=ctk.CTkFont(weight="bold"), command=self.go_to_path).pack(side="left")

        self.files_scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent")
        self.files_scroll.pack(fill="both", expand=True, padx=0, pady=10)

    def load_files(self, force=False):
        if not self.api:
            messagebox.showwarning("Warning", "Connect to API first.")
            return

        self.lbl_path.configure(text=f"Path: {self.current_path}")
        self.entry_path.delete(0, ctk.END)
        self.entry_path.insert(0, self.current_path)

        if not force and self.current_path in self.cache_files:
            self.populate_files(self.cache_files[self.current_path])
            def silent_fetch():
                try:
                    dir_data = self.api.get_dir_contents(self.current_path)
                    self.cache_files[self.current_path] = dir_data
                    self.after(0, lambda p=self.current_path: self.populate_files(dir_data) if self.current_path == p else None)
                except: pass
            threading.Thread(target=silent_fetch, daemon=True).start()
            return

        for w in self.files_scroll.winfo_children(): w.destroy()
        ctk.CTkLabel(self.files_scroll, text="Loading file tree... this may take a moment.").pack()

        def fetch():
            try:
                dir_data = self.api.get_dir_contents(self.current_path)
                self.cache_files[self.current_path] = dir_data
                self.after(0, lambda: self.populate_files(dir_data))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", f"Failed to get directory view: {str(e)}"))

        threading.Thread(target=fetch, daemon=True).start()

    def go_to_path(self):
        p = self.entry_path.get().strip()
        if p:
            self.current_path = p
            self.load_files()

    def populate_files(self, dir_data):
        for w in self.files_scroll.winfo_children(): w.destroy()
        
        self.file_list = []
        if isinstance(dir_data, dict):
            for name, info in dir_data.items():
                if isinstance(info, dict) and info.get("type") == "directory":
                    self.file_list.append(name + "/")
                else:
                    self.file_list.append(name)
        elif isinstance(dir_data, list):
            self.file_list = dir_data

        if not self.file_list and self.current_path == "/":
            ctk.CTkLabel(self.files_scroll, text="Directory is empty or no files found.").pack()
            return

        # Add a "Go Back" item if we are not at root
        if self.current_path != "/" and self.current_path.strip("/") != "":
            back_frame = ctk.CTkFrame(self.files_scroll, fg_color=SURFACE_COLOR, corner_radius=8)
            back_frame.pack(fill="x", pady=3, padx=10)
            lbl = ctk.CTkLabel(back_frame, text="⬅️ .. (Go up)", font=ctk.CTkFont(size=14, weight="bold"), justify="left", anchor="w", cursor="hand2")
            lbl.pack(side="left", padx=15, pady=12, fill="x", expand=True)
            lbl.bind("<Double-Button-1>", lambda e: self.go_up_directory())
            back_frame.bind("<Double-Button-1>", lambda e: self.go_up_directory())

        for fp in sorted(self.file_list):
            item_frame = ctk.CTkFrame(self.files_scroll, fg_color=SURFACE_COLOR, corner_radius=8)
            item_frame.pack(fill="x", pady=3, padx=10)
            
            # Detect if it's a directory
            is_dir = fp.endswith('/')
            icon = "📁 " if is_dir else "📄 "
            
            lbl = ctk.CTkLabel(item_frame, text=icon + fp, font=ctk.CTkFont(size=14), justify="left", anchor="w")
            if is_dir:
                lbl.configure(text_color=PRIMARY_COLOR, cursor="hand2", font=ctk.CTkFont(size=14, weight="bold"))
                
            lbl.pack(side="left", padx=15, pady=12, fill="x", expand=True)

            if is_dir:
                lbl.bind("<Double-Button-1>", lambda e, p=fp: self.enter_directory(p))
                item_frame.bind("<Double-Button-1>", lambda e, p=fp: self.enter_directory(p))

            if not is_dir:
                ctk.CTkButton(item_frame, text="✏️ Edit", width=70, height=32, corner_radius=6, fg_color=PRIMARY_COLOR, hover_color=PRIMARY_HOVER, font=ctk.CTkFont(weight="bold"),
                              command=lambda p=fp: self.edit_file(p)).pack(side="right", padx=5, pady=5)
            
            ctk.CTkButton(item_frame, text="🗑️ Delete", width=70, height=32, corner_radius=6, fg_color=DANGER_COLOR, hover_color=DANGER_HOVER, font=ctk.CTkFont(weight="bold"),
                          command=lambda p=fp: self.delete_file(p)).pack(side="right", padx=10, pady=5)

    def enter_directory(self, rel_path):
        self.current_path = os.path.join(self.current_path, rel_path).replace("\\", "/")
        self.load_files()

    def go_up_directory(self):
        parent = os.path.dirname(self.current_path.rstrip('/'))
        if not parent or parent == "\\": parent = "/"
        self.current_path = parent.replace("\\", "/")
        self.load_files()

    def edit_file(self, rel_path):
        full_path = os.path.join(self.current_path, rel_path).replace("\\", "/")
        EditorWindow(self, self.api, full_path)

    def delete_file(self, rel_path):
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{rel_path}'?"):
            full_path = os.path.join(self.current_path, rel_path).replace("\\", "/")
            threading.Thread(target=self._api_delete, args=(full_path,), daemon=True).start()

    def _api_delete(self, path):
        try:
            self.api.delete_file(path)
            self.after(0, lambda: messagebox.showinfo("Deleted", "File/Folder deleted!"))
            self.after(0, lambda: self.load_files(force=True))
        except Exception as e:
            self.after(0, lambda: messagebox.showerror("Error", str(e)))

    def download_zip(self):
        if not self.api: return
        if not self.file_list:
            messagebox.showinfo("Empty", "No files to zip in the current path.")
            return

        save_path = filedialog.asksaveasfilename(defaultextension=".zip", title="Save ZIP file", 
                                                 initialfile="pythonanywhere_backup.zip")
        if not save_path:
            return

        def process_download():
            try:
                with zipfile.ZipFile(save_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                    for rel_path in self.file_list:
                        # skip directories or just add empty entries
                        if rel_path.endswith('/'):
                            continue
                            
                        full_path = os.path.join(self.current_path, rel_path).replace("\\", "/")
                        content = self.api.get_file_content(full_path)
                        zipf.writestr(rel_path, content)
                self.after(0, lambda: messagebox.showinfo("Success", f"Successfully downloaded all files to:\n{save_path}"))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Download Error", str(e)))

        ctk.CTkLabel(self.files_scroll, text="Downloading files and creating ZIP... please wait.").pack()
        threading.Thread(target=process_download, daemon=True).start()

    def upload_file(self):
        if not self.api: return
        file_path = filedialog.askopenfilename(title="Select file to upload")
        if not file_path: return
        
        filename = os.path.basename(file_path)
        dest_path = os.path.join(self.current_path, filename).replace("\\", "/")
        
        def do_upload():
            try:
                with open(file_path, "rb") as f:
                    content = f.read()
                self.api.save_file_content(dest_path, content)
                self.after(0, lambda: messagebox.showinfo("Success", f"{filename} uploaded!"))
                self.after(0, lambda: self.load_files(force=True))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", str(e)))
                
        threading.Thread(target=do_upload, daemon=True).start()

    def create_new_file(self):
        if not self.api: return
        dialog = ctk.CTkInputDialog(text="Enter new file name (e.g. script.py):", title="New File")
        filename = dialog.get_input()
        if not filename: return
        
        dest_path = os.path.join(self.current_path, filename).replace("\\", "/")
        def do_create():
            try:
                self.api.save_file_content(dest_path, b"")
                self.after(0, lambda: self.load_files(force=True))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", str(e)))
                
        threading.Thread(target=do_create, daemon=True).start()

    def deploy_from_github(self):
        if not self.api: return
        dep_win = ctk.CTkToplevel(self)
        dep_win.title(f"Deploy GitHub Repo to: {self.current_path}")
        dep_win.geometry("500x350")

        ctk.CTkLabel(dep_win, text="Deploy from GitHub", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        ctk.CTkLabel(dep_win, text="GitHub Clone URL:").pack(anchor="w", padx=20)
        entry_url = ctk.CTkEntry(dep_win, width=460, placeholder_text="https://github.com/user/repo.git")
        entry_url.pack(padx=20, pady=5)
        
        ctk.CTkLabel(dep_win, text="Shell Script to Run (.sh) (Optional):").pack(anchor="w", padx=20, pady=(10,0))
        entry_script = ctk.CTkEntry(dep_win, width=460, placeholder_text="e.g. setup.sh veya install.sh")
        entry_script.pack(padx=20, pady=5)

        def execute():
            repo_url = entry_url.get().strip()
            script_name = entry_script.get().strip()
            if not repo_url:
                messagebox.showerror("Error", "GitHub URL is required.")
                return
            
            repo_name = repo_url.rstrip('/').split('/')[-1]
            if repo_name.endswith('.git'):
                repo_name = repo_name[:-4]

            # Construct the command
            cmd = f"cd {self.current_path} && git clone {repo_url}"
            if script_name:
                cmd += f" && cd {repo_name} && chmod +x {script_name} && ./{script_name}"
            cmd += "\n"

            def runner():
                try:
                    c = self.api.create_console(executable="bash")
                    cid = c["id"]
                    self.api.send_console_input(cid, cmd)
                    self.after(0, lambda: messagebox.showinfo("Deployed", f"Deployment started! A new Bash console was created to clone '{repo_name}'.\n\nGo to 'Consoles & Tasks' -> 'View Output' to monitor the progress."))
                    self.after(0, dep_win.destroy)
                except Exception as e:
                    self.after(0, lambda: messagebox.showerror("API Error", str(e)))
            
            threading.Thread(target=runner, daemon=True).start()

        ctk.CTkButton(dep_win, text="Clone & Run", fg_color="green", command=execute).pack(pady=20)

    def show_files(self):
        self.hide_all_frames()
        self.frames["files"].pack(fill="both", expand=True)
        if self.current_path and self.api and not self.file_list:
            self.load_files()

    # --- Consoles & Tasks Frame ---
    def setup_consoles_tasks_frame(self):
        frame = ctk.CTkFrame(self.main_frame, fg_color=BG_COLOR)
        self.frames["consoles_tasks"] = frame

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", pady=10, padx=10)
        ctk.CTkLabel(header, text="💻 Consoles & Tasks", font=ctk.CTkFont(size=28, weight="bold")).pack(side="left")

        self.ct_scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent")
        self.ct_scroll.pack(fill="both", expand=True, padx=0, pady=10)

    def show_consoles_tasks(self):
        self.hide_all_frames()
        self.frames["consoles_tasks"].pack(fill="both", expand=True)
        if self.api:
            self.refresh_consoles_tasks()

    def refresh_consoles_tasks(self, force=False):
        if not self.api:
            messagebox.showwarning("Warning", "Connect to API first.")
            return

        if not force and self.cache_ct is not None:
            self.populate_consoles_tasks(*self.cache_ct)
            def silent_fetch():
                try:
                    import concurrent.futures
                    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                        consoles = executor.submit(self.api.get_consoles).result()
                        schedule = executor.submit(self.api.get_schedule).result()
                        always_on = executor.submit(self.api.get_always_on).result()
                    self.cache_ct = (consoles, schedule, always_on)
                    self.after(0, lambda: self.populate_consoles_tasks(consoles, schedule, always_on))
                except: pass
            threading.Thread(target=silent_fetch, daemon=True).start()
            return

        for w in self.ct_scroll.winfo_children(): w.destroy()
        ctk.CTkLabel(self.ct_scroll, text="Fetching data...").pack()

        def fetch():
            try:
                import concurrent.futures
                with concurrent.futures.ThreadPoolExecutor(max_workers=3) as executor:
                    f_consoles = executor.submit(self.api.get_consoles)
                    f_schedule = executor.submit(self.api.get_schedule)
                    f_always_on = executor.submit(self.api.get_always_on)
                    
                    consoles = f_consoles.result()
                    schedule = f_schedule.result()
                    always_on = f_always_on.result()
                
                self.cache_ct = (consoles, schedule, always_on)
                self.after(0, lambda: self.populate_consoles_tasks(consoles, schedule, always_on))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", str(e)))

        threading.Thread(target=fetch, daemon=True).start()

    def populate_consoles_tasks(self, consoles, schedule, always_on):
        for w in self.ct_scroll.winfo_children(): w.destroy()

        # Consoles Section
        ctk.CTkLabel(self.ct_scroll, text="💻 Consoles", font=ctk.CTkFont(size=20, weight="bold"), text_color=PRIMARY_COLOR).pack(anchor="w", pady=(10, 10), padx=10)
        if not consoles:
            ctk.CTkLabel(self.ct_scroll, text="No active consoles.", text_color="gray").pack(anchor="w", padx=20)
        else:
            for c in consoles:
                f = ctk.CTkFrame(self.ct_scroll, fg_color=SURFACE_COLOR, corner_radius=10)
                f.pack(fill="x", pady=4, padx=10)
                name = c.get("name", "Unknown")
                cid = c.get("id")
                ctk.CTkLabel(f, text=f"[{cid}] {name}", font=ctk.CTkFont(size=15, weight="bold")).pack(side="left", padx=20, pady=15)
                
                ctk.CTkButton(f, text="Kill", width=80, height=35, corner_radius=6, fg_color=DANGER_COLOR, hover_color=DANGER_HOVER, font=ctk.CTkFont(weight="bold"),
                              command=lambda i=cid: self.async_api_call(self.api.kill_console, i, f"Killed console {i}", lambda: self.refresh_consoles_tasks(force=True))).pack(side="right", padx=15, pady=15)
                ctk.CTkButton(f, text="View Output", width=120, height=35, corner_radius=6, fg_color=PRIMARY_COLOR, hover_color=PRIMARY_HOVER, font=ctk.CTkFont(weight="bold"),
                              command=lambda i=cid, n=name: self.view_console_output(i, n)).pack(side="right", padx=5, pady=15)

        # Always On Section
        ctk.CTkLabel(self.ct_scroll, text="⚡ Always-On Tasks", font=ctk.CTkFont(size=20, weight="bold"), text_color=SUCCESS_COLOR).pack(anchor="w", pady=(30, 10), padx=10)
        if not always_on:
            ctk.CTkLabel(self.ct_scroll, text="No always-on tasks.", text_color="gray").pack(anchor="w", padx=20)
        else:
            for ao in always_on:
                f = ctk.CTkFrame(self.ct_scroll, fg_color=SURFACE_COLOR, corner_radius=10)
                f.pack(fill="x", pady=4, padx=10)
                desc = ao.get("description", "Unknown")
                aid = ao.get("id")
                ctk.CTkLabel(f, text=f"[{aid}] {desc}", font=ctk.CTkFont(size=15)).pack(side="left", padx=20, pady=15)
                ctk.CTkButton(f, text="Restart", width=90, height=35, corner_radius=6, font=ctk.CTkFont(weight="bold"),
                              command=lambda i=aid: self.async_api_call(self.api.restart_always_on, i, f"Restarted task {i}", lambda: self.refresh_consoles_tasks(force=True))).pack(side="right", padx=15, pady=15)

        # Scheduled Section
        ctk.CTkLabel(self.ct_scroll, text="🕒 Scheduled Tasks", font=ctk.CTkFont(size=20, weight="bold"), text_color="#F59E0B").pack(anchor="w", pady=(30, 10), padx=10)
        if not schedule:
            ctk.CTkLabel(self.ct_scroll, text="No scheduled tasks.", text_color="gray").pack(anchor="w", padx=20)
        else:
            for s in schedule:
                f = ctk.CTkFrame(self.ct_scroll, fg_color=SURFACE_COLOR, corner_radius=10)
                f.pack(fill="x", pady=4, padx=10)
                cmd = s.get("command", "")
                sid = s.get("id")
                ctk.CTkLabel(f, text=f"[{sid}] {s.get('time', '')} - {cmd[:40]}...", font=ctk.CTkFont(size=14)).pack(side="left", padx=20, pady=15)
                ctk.CTkButton(f, text="Delete", width=80, height=35, corner_radius=6, fg_color=DANGER_COLOR, hover_color=DANGER_HOVER, font=ctk.CTkFont(weight="bold"),
                              command=lambda i=sid: self.async_api_call(self.api.delete_schedule, i, f"Deleted task {i}", lambda: self.refresh_consoles_tasks(force=True))).pack(side="right", padx=15, pady=15)

    # --- Database Frame ---
    def setup_database_frame(self):
        frame = ctk.CTkFrame(self.main_frame, fg_color=BG_COLOR)
        self.frames["database"] = frame

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", pady=10, padx=10)
        ctk.CTkLabel(header, text="🗄️ Database Manager (MySQL)", font=ctk.CTkFont(size=28, weight="bold"), text_color="#10B981").pack(side="left")

        # Credentials Panel
        cred_frame = ctk.CTkFrame(frame, fg_color=SURFACE_COLOR, corner_radius=12)
        cred_frame.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(cred_frame, text="DB Password:", font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, padx=15, pady=15, sticky="e")
        self.entry_db_pass = ctk.CTkEntry(cred_frame, show="*", width=150, corner_radius=8, height=35)
        self.entry_db_pass.grid(row=0, column=1, padx=5, pady=15, sticky="w")

        ctk.CTkLabel(cred_frame, text="DB Name (Optional):", font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=2, padx=15, pady=15, sticky="e")
        self.entry_db_name = ctk.CTkEntry(cred_frame, width=150, placeholder_text="target_db", corner_radius=8, height=35)
        self.entry_db_name.grid(row=0, column=3, padx=5, pady=15, sticky="w")

        # Query Panel
        query_frame = ctk.CTkFrame(frame, fg_color="transparent")
        query_frame.pack(fill="both", expand=True, padx=10, pady=10)

        ctk.CTkLabel(query_frame, text="SQL Query:", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", pady=(0, 5))
        self.text_query = ctk.CTkTextbox(query_frame, font=ctk.CTkFont(family="Consolas", size=15), height=120, corner_radius=8, fg_color="#0F172A", border_width=1, border_color="#334155")
        self.text_query.pack(fill="x", pady=5)
        self.text_query.insert("1.0", "SHOW DATABASES;")

        btn_run = ctk.CTkButton(query_frame, text="▶ Run Query", fg_color=PRIMARY_COLOR, hover_color=PRIMARY_HOVER, corner_radius=8, height=45, font=ctk.CTkFont(weight="bold", size=15), command=self.run_sql_query)
        btn_run.pack(anchor="e", pady=5)

        # Results Panel
        ctk.CTkLabel(query_frame, text="Results:", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", pady=(10, 5))
        self.text_db_results = ctk.CTkTextbox(query_frame, font=ctk.CTkFont(family="Consolas", size=13), corner_radius=8, fg_color="#0B0F19", border_width=1, border_color="#1E293B")
        self.text_db_results.pack(fill="both", expand=True, pady=5)
        self.text_db_results.configure(state="disabled")

    def show_database(self):
        self.hide_all_frames()
        self.frames["database"].pack(fill="both", expand=True)
        if not self.api:
            messagebox.showwarning("Warning", "Please connect to the API in Settings first.")
            return
        
        # Auto-fill DB if matching the format username$dbname
        if not self.entry_db_name.get() and self.connected_username:
            self.entry_db_name.insert(0, f"{self.connected_username}$default")

    def run_sql_query(self):
        if not self.api:
            messagebox.showwarning("Warning", "Connect to API first.")
            return

        db_pass = self.entry_db_pass.get()
        if not db_pass:
            messagebox.showwarning("Warning", "Please enter your Database Password.")
            return
            
        db_name = self.entry_db_name.get().strip() or "None"
        query = self.text_query.get("1.0", ctk.END).strip()
        if not query:
            return

        self.text_db_results.configure(state="normal")
        self.text_db_results.delete("1.0", ctk.END)
        self.text_db_results.insert("1.0", "Executing query... please wait.")
        self.text_db_results.configure(state="disabled")

        import json, time

        runner_script = """import sys, json, os

db_host = sys.argv[1]
db_user = sys.argv[2]
db_pass = sys.argv[3]
db_name = sys.argv[4]

home = os.path.expanduser('~')
query_file = os.path.join(home, ".pa_manager_query.sql")
result_file = os.path.join(home, ".pa_manager_result.json")

try:
    import pymysql
    kwargs = {"host": db_host, "user": db_user, "password": db_pass}
    if db_name and db_name != 'None':
        kwargs['database'] = db_name
        
    conn = pymysql.connect(**kwargs)
    cur = conn.cursor(pymysql.cursors.DictCursor)
    with open(query_file, 'r', encoding='utf-8') as f:
        query = f.read()
    
    cur.execute(query)
    conn.commit()
    rows = []
    if cur.description:
        rows = cur.fetchall()
        # Convert date/time/bytes objects to strings
        for row in rows:
            for k, v in row.items():
                if hasattr(v, 'isoformat'): row[k] = v.isoformat()
                elif isinstance(v, bytes): row[k] = v.decode('utf-8', 'ignore')
                
    with open(result_file, 'w', encoding='utf-8') as f:
        json.dump({"status": "success", "data": rows}, f)
except Exception as e:
    with open(result_file, 'w', encoding='utf-8') as f:
        json.dump({"status": "error", "message": str(e)}, f)
"""

        host = f"{self.connected_username}.mysql.pythonanywhere-services.com"
        user = self.connected_username
        
        def run_thread():
            try:
                # 1. Clean up old result if exists
                try: self.api.delete_file(f"/home/{user}/.pa_manager_result.json")
                except: pass
                
                # 2. Upload runner script and query
                self.api.save_file_content(f"/home/{user}/.pa_manager_db.py", runner_script.encode('utf-8'))
                self.api.save_file_content(f"/home/{user}/.pa_manager_query.sql", query.encode('utf-8'))
                
                # 3. Create console and run script
                c = self.api.create_console(executable="bash")
                cid = c["id"]
                cmd = f"python3 ~/.pa_manager_db.py '{host}' '{user}' '{db_pass}' '{db_name}'\n"
                self.api.send_console_input(cid, cmd)
                
                # 4. Poll for results 
                result_json = None
                for _ in range(15):
                    time.sleep(1)
                    try:
                        content = self.api.get_file_content(f"/home/{user}/.pa_manager_result.json")
                        result_json = json.loads(content)
                        break
                    except:
                        pass
                
                # Try killing console to clean up
                try: self.api.kill_console(cid)
                except: pass
                try: self.api.delete_file(f"/home/{user}/.pa_manager_query.sql")
                except: pass

                def update_ui(txt):
                    self.text_db_results.configure(state="normal")
                    self.text_db_results.delete("1.0", ctk.END)
                    self.text_db_results.insert("1.0", txt)
                    self.text_db_results.configure(state="disabled")

                if not result_json:
                    self.after(0, lambda: update_ui("Error: Query timed out or script failed. Check database credentials."))
                    return

                if result_json.get("status") == "error":
                    self.after(0, lambda: update_ui(f"MySQL Error: \n{result_json.get('message')}"))
                else:
                    data = result_json.get("data", [])
                    if not data:
                        self.after(0, lambda: update_ui("Query executed successfully. (0 rows returned)"))
                    else:
                        formatted = json.dumps(data, indent=4, ensure_ascii=False)
                        self.after(0, lambda: update_ui(f"Returned {len(data)} rows:\n\n{formatted}"))
                        
            except Exception as e:
                self.after(0, lambda e=e: messagebox.showerror("Error", str(e)))

        threading.Thread(target=run_thread, daemon=True).start()

    def view_console_output(self, cid, name):
        def fetch():
            try:
                data = self.api.get_console_output(cid)
                output_text = data.get("output", "No output returned.")
                self.after(0, lambda: self.show_output_window(name, output_text))
            except Exception as e:
                self.after(0, lambda: messagebox.showerror("Error", str(e)))
        threading.Thread(target=fetch, daemon=True).start()

    def show_output_window(self, name, text):
        win = ctk.CTkToplevel(self)
        win.title(f"Console Output: {name}")
        win.geometry("800x600")
        textbox = ctk.CTkTextbox(win, font=ctk.CTkFont(family="Consolas", size=13))
        textbox.pack(fill="both", expand=True, padx=10, pady=10)
        textbox.insert("1.0", text)
        textbox.configure(state="disabled")

if __name__ == "__main__":
    app = App()
    app.mainloop()
