import re

with open("app.py", "r", encoding="utf-8") as f:
    code = f.read()

# Replace Imports and top section
code = code.replace(
'''import requests
from tkinter import messagebox, filedialog

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")''',
'''import requests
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
ctk.set_default_color_theme("blue")'''
)


# Replace App init
code = code.replace(
'''    def __init__(self):
        super().__init__()

        self.title("PythonAnywhere CustomTkinter Manager")
        self.geometry("1000x700")

        self.api = None''',
'''    def __init__(self):
        super().__init__()

        self.title("PythonAnywhere Pro Manager")
        self.geometry("1100x750")
        self.configure(fg_color=BG_COLOR)

        self.api = None'''
)

# Replace Sidebar
code = code.replace(
'''        # Sidebar setup
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.pack(side="left", fill="y")
        self.sidebar_frame.pack_propagate(False)

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="PA Manager", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.pack(pady=30, padx=20)

        self.btn_settings = ctk.CTkButton(self.sidebar_frame, text="Settings", command=self.show_settings)
        self.btn_settings.pack(pady=10, padx=20)

        self.btn_webapps = ctk.CTkButton(self.sidebar_frame, text="Web Apps", command=self.show_webapps)
        self.btn_webapps.pack(pady=10, padx=20)

        self.btn_files = ctk.CTkButton(self.sidebar_frame, text="File Manager", command=self.show_files)
        self.btn_files.pack(pady=10, padx=20)

        self.btn_consoles_tasks = ctk.CTkButton(self.sidebar_frame, text="Consoles & Tasks", command=self.show_consoles_tasks)
        self.btn_consoles_tasks.pack(pady=10, padx=20)

        # Main frame setup
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(side="right", fill="both", expand=True, padx=10, pady=10)''',
'''        # Sidebar setup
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

        # Main frame setup
        self.main_frame = ctk.CTkFrame(self, fg_color=BG_COLOR)
        self.main_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)'''
)

# Replace Settings Frame
code = code.replace(
'''    # --- Settings Frame ---
    def setup_settings_frame(self):
        frame = ctk.CTkFrame(self.main_frame)
        self.frames["settings"] = frame

        ctk.CTkLabel(frame, text="Saved Accounts", font=ctk.CTkFont(size=26, weight="bold")).pack(pady=10)
        
        self.accounts_scroll = ctk.CTkScrollableFrame(frame, height=200)
        self.accounts_scroll.pack(fill="x", padx=20, pady=10)

        ctk.CTkLabel(frame, text="Add New Account", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=(20, 10))
        
        add_frame = ctk.CTkFrame(frame, fg_color="transparent")
        add_frame.pack(pady=5)
        
        ctk.CTkLabel(add_frame, text="Username:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.entry_username = ctk.CTkEntry(add_frame, width=200)
        self.entry_username.grid(row=0, column=1, padx=5, pady=5)

        ctk.CTkLabel(add_frame, text="API Token:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.entry_token = ctk.CTkEntry(add_frame, width=200, show="*")
        self.entry_token.grid(row=1, column=1, padx=5, pady=5)

        ctk.CTkLabel(add_frame, text="Host:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.entry_host = ctk.CTkEntry(add_frame, width=200)
        self.entry_host.insert(0, "www.pythonanywhere.com")
        self.entry_host.grid(row=2, column=1, padx=5, pady=5)

        ctk.CTkButton(add_frame, text="Save & Connect", command=self.add_and_connect).grid(row=3, column=0, columnspan=2, pady=15)''',
'''    # --- Settings Frame ---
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

        ctk.CTkButton(add_frame, text="Save & Connect", fg_color=SUCCESS_COLOR, hover_color=SUCCESS_HOVER, corner_radius=8, height=45, font=ctk.CTkFont(weight="bold", size=15), command=self.add_and_connect).grid(row=3, column=0, columnspan=2, pady=20)'''
)

# Replace Render Accounts UI
code = code.replace(
'''    def render_accounts(self):
        for w in self.accounts_scroll.winfo_children(): w.destroy()
        if not self.accounts:
            ctk.CTkLabel(self.accounts_scroll, text="No saved accounts. Add one below.").pack(pady=10)
            return

        for acc in self.accounts:
            f = ctk.CTkFrame(self.accounts_scroll)
            f.pack(fill="x", pady=5)
            
            u, t, h = acc.get("username"), acc.get("token"), acc.get("host")
            is_connected = (self.connected_username == u and self.connected_host == h)
            
            ctk.CTkLabel(f, text=f"{u} ({h})", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10)
            
            if is_connected:
                ctk.CTkButton(f, text="Connected", width=80, fg_color="#2c6b2f", hover_color="#2c6b2f", state="disabled").pack(side="right", padx=5, pady=5)
            else:
                ctk.CTkButton(f, text="Connect", width=80, fg_color="green", hover_color="darkgreen",
                              command=lambda u=u, t=t, h=h: self.connect_api(u, t, h)).pack(side="right", padx=5, pady=5)
                              
            ctk.CTkButton(f, text="Delete", width=60, fg_color="red", hover_color="darkred",
                          command=lambda acc=acc: self.delete_account(acc)).pack(side="right", padx=5, pady=5)''',
'''    def render_accounts(self):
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
                          command=lambda acc=acc: self.delete_account(acc)).pack(side="right", padx=5, pady=15)'''
)

# Status & CPU label style
code = code.replace(
'''        self.lbl_status = ctk.CTkLabel(frame, text="Status: Disconnected", text_color="gray", font=ctk.CTkFont(size=14))
        self.lbl_status.pack(pady=10)
        
        self.cpu_frame = ctk.CTkFrame(frame, fg_color="transparent")
        self.cpu_frame.pack(pady=5)
        
        self.lbl_cpu = ctk.CTkLabel(self.cpu_frame, text="", font=ctk.CTkFont(size=14))
        self.lbl_cpu.pack()''',
'''        self.lbl_status = ctk.CTkLabel(frame, text="Status: Waiting for connection", text_color="gray", font=ctk.CTkFont(size=15))
        self.lbl_status.pack(pady=10)
        
        self.cpu_frame = ctk.CTkFrame(frame, fg_color="transparent")
        self.cpu_frame.pack(pady=5)
        
        self.lbl_cpu = ctk.CTkLabel(self.cpu_frame, text="", font=ctk.CTkFont(size=15, weight="bold"))
        self.lbl_cpu.pack()'''
)

# Webapps Setup
code = code.replace(
'''    def setup_webapps_frame(self):
        frame = ctk.CTkFrame(self.main_frame)
        self.frames["webapps"] = frame

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", pady=10, padx=10)
        ctk.CTkLabel(header, text="Web Applications", font=ctk.CTkFont(size=24, weight="bold")).pack(side="left")

        self.webapps_scroll = ctk.CTkScrollableFrame(frame)
        self.webapps_scroll.pack(fill="both", expand=True, padx=10, pady=10)''',
'''    def setup_webapps_frame(self):
        frame = ctk.CTkFrame(self.main_frame, fg_color=BG_COLOR)
        self.frames["webapps"] = frame

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", pady=10, padx=10)
        ctk.CTkLabel(header, text="🌐 Web Applications", font=ctk.CTkFont(size=28, weight="bold")).pack(side="left")

        self.webapps_scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent")
        self.webapps_scroll.pack(fill="both", expand=True, padx=0, pady=10)'''
)

code = code.replace(
'''        for app in apps:
            app_frame = ctk.CTkFrame(self.webapps_scroll)
            app_frame.pack(fill="x", pady=5, padx=5)

            domain = app.get("domain_name", "Unknown Domain")
            state = "Python version: " + str(app.get("python_version", "Unknown"))
            
            info_frame = ctk.CTkFrame(app_frame, fg_color="transparent")
            info_frame.pack(side="left", padx=15, pady=10)
            ctk.CTkLabel(info_frame, text=domain, font=ctk.CTkFont(size=18, weight="bold")).pack(anchor="w")
            ctk.CTkLabel(info_frame, text=state).pack(anchor="w")
            
            ctk.CTkButton(app_frame, text="Reload App", width=120, 
                          command=lambda d=domain: self.async_api_call(self.api.reload_webapp, d, "Reloaded!")).pack(side="right", padx=10, pady=10)''',
'''        for app in apps:
            app_frame = ctk.CTkFrame(self.webapps_scroll, fg_color=SURFACE_COLOR, corner_radius=12)
            app_frame.pack(fill="x", pady=8, padx=10)

            domain = app.get("domain_name", "Unknown Domain")
            state = "Python version: " + str(app.get("python_version", "Unknown"))
            
            info_frame = ctk.CTkFrame(app_frame, fg_color="transparent")
            info_frame.pack(side="left", padx=20, pady=20)
            ctk.CTkLabel(info_frame, text=domain, font=ctk.CTkFont(size=22, weight="bold"), text_color=PRIMARY_COLOR).pack(anchor="w")
            ctk.CTkLabel(info_frame, text=state, font=ctk.CTkFont(size=14, text_color="gray")).pack(anchor="w", pady=(5,0))
            
            ctk.CTkButton(app_frame, text="🔄 Reload App", width=130, height=40, corner_radius=8, fg_color=PRIMARY_COLOR, hover_color=PRIMARY_HOVER, font=ctk.CTkFont(weight="bold"),
                          command=lambda d=domain: self.async_api_call(self.api.reload_webapp, d, "Reloaded!")).pack(side="right", padx=20, pady=20)'''
)

# Files setup
code = code.replace(
'''    def setup_files_frame(self):
        frame = ctk.CTkFrame(self.main_frame)
        self.frames["files"] = frame

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", pady=10, padx=10)
        
        self.lbl_path = ctk.CTkLabel(header, text="Path: /", font=ctk.CTkFont(weight="bold"))
        self.lbl_path.pack(side="left")

        btn_container = ctk.CTkFrame(header, fg_color="transparent")
        btn_container.pack(side="right")
        
        ctk.CTkButton(btn_container, text="New File", width=100, command=self.create_new_file).pack(side="right", padx=5)
        ctk.CTkButton(btn_container, text="Upload", width=100, command=self.upload_file).pack(side="right", padx=5)
        ctk.CTkButton(btn_container, text="Download (ZIP)", width=120, fg_color="blue", command=self.download_zip).pack(side="right", padx=5)
        ctk.CTkButton(btn_container, text="GitHub Deploy", width=120, fg_color="green", command=self.deploy_from_github).pack(side="right", padx=5)
        
        path_input_frame = ctk.CTkFrame(frame, fg_color="transparent")
        path_input_frame.pack(fill="x", padx=10, pady=5)
        
        self.entry_path = ctk.CTkEntry(path_input_frame, placeholder_text="Enter path manually (e.g. /home/yourname/mysite)")
        self.entry_path.pack(side="left", fill="x", expand=True, padx=(0, 10))
        ctk.CTkButton(path_input_frame, text="Go", width=50, command=self.go_to_path).pack(side="left")

        self.files_scroll = ctk.CTkScrollableFrame(frame)
        self.files_scroll.pack(fill="both", expand=True, padx=10, pady=10)''',
'''    def setup_files_frame(self):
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
        self.files_scroll.pack(fill="both", expand=True, padx=0, pady=10)'''
)

code = code.replace(
'''        if self.current_path != "/" and self.current_path.strip("/") != "":
            back_frame = ctk.CTkFrame(self.files_scroll)
            back_frame.pack(fill="x", pady=2, padx=2)
            lbl = ctk.CTkLabel(back_frame, text="📁 .. (Go up)", justify="left", anchor="w", text_color="yellow", cursor="hand2")
            lbl.pack(side="left", padx=10, pady=5, fill="x", expand=True)
            lbl.bind("<Double-Button-1>", lambda e: self.go_up_directory())
            back_frame.bind("<Double-Button-1>", lambda e: self.go_up_directory())

        for fp in sorted(self.file_list):
            item_frame = ctk.CTkFrame(self.files_scroll)
            item_frame.pack(fill="x", pady=2, padx=2)
            
            # Detect if it's a directory
            is_dir = fp.endswith('/')
            icon = "📁 " if is_dir else "📄 "
            
            lbl = ctk.CTkLabel(item_frame, text=icon + fp, justify="left", anchor="w")
            if is_dir:
                lbl.configure(text_color="lightblue", cursor="hand2")
                
            lbl.pack(side="left", padx=10, pady=5, fill="x", expand=True)

            if is_dir:
                lbl.bind("<Double-Button-1>", lambda e, p=fp: self.enter_directory(p))
                item_frame.bind("<Double-Button-1>", lambda e, p=fp: self.enter_directory(p))

            if not is_dir:
                ctk.CTkButton(item_frame, text="Edit", width=60, 
                              command=lambda p=fp: self.edit_file(p)).pack(side="right", padx=5, pady=5)
            
            ctk.CTkButton(item_frame, text="Delete", width=60, fg_color="red", hover_color="darkred",
                          command=lambda p=fp: self.delete_file(p)).pack(side="right", padx=5, pady=5)''',
'''        if self.current_path != "/" and self.current_path.strip("/") != "":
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
                          command=lambda p=fp: self.delete_file(p)).pack(side="right", padx=10, pady=5)'''
)

# Replace Consoles
code = code.replace(
'''    def setup_consoles_tasks_frame(self):
        frame = ctk.CTkFrame(self.main_frame)
        self.frames["consoles_tasks"] = frame

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", pady=10, padx=10)
        ctk.CTkLabel(header, text="Consoles & Tasks", font=ctk.CTkFont(size=24, weight="bold")).pack(side="left")

        self.ct_scroll = ctk.CTkScrollableFrame(frame)
        self.ct_scroll.pack(fill="both", expand=True, padx=10, pady=10)''',
'''    def setup_consoles_tasks_frame(self):
        frame = ctk.CTkFrame(self.main_frame, fg_color=BG_COLOR)
        self.frames["consoles_tasks"] = frame

        header = ctk.CTkFrame(frame, fg_color="transparent")
        header.pack(fill="x", pady=10, padx=10)
        ctk.CTkLabel(header, text="💻 Consoles & Tasks", font=ctk.CTkFont(size=28, weight="bold")).pack(side="left")

        self.ct_scroll = ctk.CTkScrollableFrame(frame, fg_color="transparent")
        self.ct_scroll.pack(fill="both", expand=True, padx=0, pady=10)'''
)

code = code.replace(
'''        # Consoles Section
        ctk.CTkLabel(self.ct_scroll, text="Consoles", font=ctk.CTkFont(size=18, weight="bold"), text_color="lightblue").pack(anchor="w", pady=(10, 5))
        if not consoles:
            ctk.CTkLabel(self.ct_scroll, text="No active consoles.").pack(anchor="w")
        else:
            for c in consoles:
                f = ctk.CTkFrame(self.ct_scroll)
                f.pack(fill="x", pady=2)
                name = c.get("name", "Unknown")
                cid = c.get("id")
                ctk.CTkLabel(f, text=f"Console {cid}: {name}").pack(side="left", padx=10)
                
                ctk.CTkButton(f, text="Kill", width=60, fg_color="red", hover_color="darkred",
                              command=lambda i=cid: self.async_api_call(self.api.kill_console, i, f"Killed console {i}", lambda: self.refresh_consoles_tasks(force=True))).pack(side="right", padx=5, pady=5)
                ctk.CTkButton(f, text="View Output", width=100,
                              command=lambda i=cid, n=name: self.view_console_output(i, n)).pack(side="right", padx=5, pady=5)

        # Always On Section
        ctk.CTkLabel(self.ct_scroll, text="Always-On Tasks", font=ctk.CTkFont(size=18, weight="bold"), text_color="lightgreen").pack(anchor="w", pady=(20, 5))
        if not always_on:
            ctk.CTkLabel(self.ct_scroll, text="No always-on tasks.").pack(anchor="w")
        else:
            for ao in always_on:
                f = ctk.CTkFrame(self.ct_scroll)
                f.pack(fill="x", pady=2)
                desc = ao.get("description", "Unknown")
                aid = ao.get("id")
                ctk.CTkLabel(f, text=f"Task {aid}: {desc}").pack(side="left", padx=10)
                ctk.CTkButton(f, text="Restart", width=60,
                              command=lambda i=aid: self.async_api_call(self.api.restart_always_on, i, f"Restarted task {i}", lambda: self.refresh_consoles_tasks(force=True))).pack(side="right", padx=5, pady=5)

        # Scheduled Section
        ctk.CTkLabel(self.ct_scroll, text="Scheduled Tasks", font=ctk.CTkFont(size=18, weight="bold"), text_color="orange").pack(anchor="w", pady=(20, 5))
        if not schedule:
            ctk.CTkLabel(self.ct_scroll, text="No scheduled tasks.").pack(anchor="w")
        else:
            for s in schedule:
                f = ctk.CTkFrame(self.ct_scroll)
                f.pack(fill="x", pady=2)
                cmd = s.get("command", "")
                sid = s.get("id")
                ctk.CTkLabel(f, text=f"Task {sid} [ {s.get('time', '')} ]: {cmd[:30]}...").pack(side="left", padx=10)
                ctk.CTkButton(f, text="Delete", width=60, fg_color="red", hover_color="darkred",
                              command=lambda i=sid: self.async_api_call(self.api.delete_schedule, i, f"Deleted task {i}", lambda: self.refresh_consoles_tasks(force=True))).pack(side="right", padx=5, pady=5)''',

'''        # Consoles Section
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
                              command=lambda i=sid: self.async_api_call(self.api.delete_schedule, i, f"Deleted task {i}", lambda: self.refresh_consoles_tasks(force=True))).pack(side="right", padx=15, pady=15)'''
)

with open("app.py", "w", encoding="utf-8") as f:
    f.write(code)

print("Upgrade complete")
