import re

with open("app.py", "r", encoding="utf-8") as f:
    code = f.read()

# 1. Add sidebar button for Database
sidebar_btn = 'self.btn_consoles_tasks = add_sidebar_btn("💻 Consoles & Tasks", self.show_consoles_tasks)'
if "self.btn_database" not in code:
    code = code.replace(
        sidebar_btn,
        sidebar_btn + '\n        self.btn_database = add_sidebar_btn("🗄️ Database", self.show_database)'
    )

# 2. Add setup_database_frame call in __init__
setup_calls = 'self.setup_consoles_tasks_frame()'
if "self.setup_database_frame()" not in code:
    code = code.replace(
        setup_calls,
        setup_calls + '\n        self.setup_database_frame()'
    )

# 3. Add the DB Frame setup and logic
DB_FRAME_CODE = '''    # --- Database Frame ---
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
                cmd = f"python3 ~/.pa_manager_db.py '{host}' '{user}' '{db_pass}' '{db_name}'\\n"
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
                    self.after(0, lambda: update_ui(f"MySQL Error: \\n{result_json.get('message')}"))
                else:
                    data = result_json.get("data", [])
                    if not data:
                        self.after(0, lambda: update_ui("Query executed successfully. (0 rows returned)"))
                    else:
                        formatted = json.dumps(data, indent=4, ensure_ascii=False)
                        self.after(0, lambda: update_ui(f"Returned {len(data)} rows:\\n\\n{formatted}"))
                        
            except Exception as e:
                self.after(0, lambda e=e: messagebox.showerror("Error", str(e)))

        threading.Thread(target=run_thread, daemon=True).start()
'''

if "def setup_database_frame" not in code:
    # insert before view_console_output
    target = '    def view_console_output'
    code = code.replace(target, DB_FRAME_CODE + '\n' + target)

with open("app.py", "w", encoding="utf-8") as f:
    f.write(code)

print("Database modification complete.")
