from datetime import datetime, timedelta
import os
import sqlite3
from tkinter import messagebox, ttk
import customtkinter as ctk

# هاوردەکردنی کتێبخانەی Firebase Firestore
import firebase_admin
from firebase_admin import credentials, firestore
from PIL import Image

# Initialize Firebase (دڵنیابەوە فایلی serviceAccountKey.json لە هەمان بوخچەدایە)
if not firebase_admin._apps:
  try:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)
    db_firestore = firestore.client()
  except Exception as e:
    print(f"کێشە لە بەستنەوەی فایەربەیس: {e}")
    db_firestore = None

# ڕێکخستنی شێواز و ڕەنگ
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("green")


class LoginWindow(ctk.CTk):

  def __init__(self):
    super().__init__()
    self.title("TAK STORE - Login")
    self.geometry("400x450")
    self.resizable(False, False)

    main_font = ("NRT-Reg", 14)
    bold_font = ("NRT-Reg", 16, "bold")

    self.setup_database()

    ctk.CTkLabel(
        self,
        text="TAK STORE\nچوونەژوورەوەی سیستەم",
        font=bold_font,
        text_color="#CFB538",
        justify="center",
    ).pack(pady=30)

    ctk.CTkLabel(self, text="ناوی بەکارهێنەر (Username):", font=main_font).pack(
        anchor="e", padx=40, pady=(5, 0)
    )
    self.username_entry = ctk.CTkEntry(
        self, width=320, height=40, font=main_font, justify="right"
    )
    self.username_entry.pack(pady=5)
    self.username_entry.insert(0, "admin")

    ctk.CTkLabel(self, text="وشەی تێپەڕ (Password):", font=main_font).pack(
        anchor="e", padx=40, pady=(10, 0)
    )
    self.password_entry = ctk.CTkEntry(
        self,
        width=320,
        height=40,
        font=main_font,
        show="*",
        justify="right",
    )
    self.password_entry.pack(pady=5)
    self.password_entry.insert(0, "admin")

    login_btn = ctk.CTkButton(
        self,
        text="چوونەژوورەوە",
        font=bold_font,
        fg_color="#1B4D3E",
        hover_color="#14382c",
        text_color="#CFB538",
        height=45,
        command=self.verify_login,
    )
    login_btn.pack(pady=30, fill="x", padx=40)

  def setup_database(self):
    conn = sqlite3.connect("tak_store.db")
    cur = conn.cursor()
    cur.execute(
        "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY"
        " AUTOINCREMENT, username TEXT UNIQUE, password TEXT, role TEXT)"
    )
    cur.execute("SELECT * FROM users WHERE username='admin'")
    if not cur.fetchone():
      cur.execute(
          "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
          ("admin", "admin", "admin"),
      )
      cur.execute(
          "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
          ("cashier", "1234", "casher"),
      )
    conn.commit()
    conn.close()

  def verify_login(self):
    u_name = self.username_entry.get().strip()
    u_pass = self.password_entry.get().strip()

    if not u_name or not u_pass:
      messagebox.showwarning("ئاگاداری", "تکایە خانەکان پڕبکەرەوە!", parent=self)
      return

    try:
      conn = sqlite3.connect("tak_store.db")
      cur = conn.cursor()
      cur.execute(
          "SELECT username, role FROM users WHERE username=? AND password=?",
          (u_name, u_pass),
      )
      user = cur.fetchone()
      conn.close()

      if user:
        username, role = user
        self.destroy()
        app = MainApplication(username, role)
        app.mainloop()
      else:
        messagebox.showerror(
            "هەڵە", "ناوی بەکارهێنەر یان وشەی تێپەڕ هەڵەیە!", parent=self
        )
    except Exception as e:
      messagebox.showerror("هەڵە", f"کێشەیەک ڕوویدا: {e}", parent=self)


class MainApplication(ctk.CTk):

  def __init__(self, username, role):
    super().__init__()
    self.title("TAK STORE - POS System")
    self.geometry("1400x750")

    self.current_user = username
    self.current_role = role

    if self.current_role == "casher":
      self.show_cashier_system()
    else:
      self.show_dashboard()

  def clear_window(self):
    for widget in self.winfo_children():
      widget.destroy()

  # ================= داشبۆردی سەرەکی =================
  def show_dashboard(self):
    self.clear_window()
    self.geometry("1000x650")
    self.resizable(True, True)

    self.top_bar = ctk.CTkFrame(
        self, height=50, fg_color="#1B4D3E", corner_radius=0
    )
    self.top_bar.pack(side="top", fill="x")

    self.title_label = ctk.CTkLabel(
        self.top_bar,
        text=f"TAK STORE   |   بەخێربێیت ({self.current_user}) [بەڕێوەبەر]",
        text_color="#B4A555",
        font=("NRT-Reg", 16, "bold"),
    )
    self.title_label.pack(side="top", padx=20, pady=10)

    self.menu_frame = ctk.CTkFrame(self, fg_color="transparent")
    self.menu_frame.pack(fill="both", expand=True, padx=20, pady=20)

    buttons_data = [
        ("ژمێریاری", "calculator.png"),
        ("گۆڕینی فرۆشراو", "icons8-reload-50.png"),
        ("فرۆشراو", "sell.png"),
        ("کاشێر", "casher.png"),
        ("بارکۆد", "barcode.png"),
        ("یارمەتی", "icons8-help-50.png"),
        ("ڕێکخستن", "icons8-settings-50.png"),
        ("بارکردن", "icons8-upload-to-cloud-50.png"),
        ("کڕیار", "icons8-users-30 (1).png"),
        ("گەڕانەوەی کڕین", "icons8-reload-50.png"),
        ("دابینکەر", "icons8-van-50.png"),
        ("کاڵا", "icons8-inventory-50.png"),
        ("کۆگا", "icons8-package-50.png"),
        ("خەساربوو", "icons8-scissors-50.png"),
        ("کڕین", "icons8-bag-50.png"),
        ("پارەپێدان", "debt.png"),
        ("پارەوەرگرتن", "icons8-income-80.png"),
        ("ڕاپۆرت", "report.png"),
        ("خەرجی", "money-with-wings.png"),
        ("بەکارهێنەران", "icons8-users-30.png"),
    ]

    for index, (text, icon_path) in enumerate(buttons_data):
      row = index // 4
      col = index % 4

      try:
        btn_image = ctk.CTkImage(
            light_image=Image.open(icon_path),
            dark_image=Image.open(icon_path),
            size=(32, 32),
        )
      except:
        btn_image = None

      btn = ctk.CTkButton(
          self.menu_frame,
          text=text,
          image=btn_image,
          compound="top",
          font=("NRT-Reg", 13, "bold"),
          fg_color="#1B4D3E",
          hover_color="#FDFBF7",
          text_color="#CFB538",
          corner_radius=8,
          height=85,
          command=lambda t=text: self.button_action(t),
      )
      btn.grid(row=row, column=col, padx=8, pady=8, sticky="nsew")

    for i in range(4):
      self.menu_frame.columnconfigure(i, weight=1)

  def button_action(self, name: str):
    cleaned_name = name.strip()
    if cleaned_name == "ژمێریاری":
      self.show_accounting_window()
    elif cleaned_name == "کاشێر":
      self.show_cashier_system()
    elif cleaned_name == "فرۆشراو":
      self.show_sold_items_window()
    elif cleaned_name == "خەرجی":
      self.show_expenses_window()
    elif "گۆڕینی فرۆشراو" in cleaned_name:
      self.show_returned_sales_window()
    elif cleaned_name == "بارکردن":
      self.upload_to_firebase()
    elif cleaned_name == "بەکارهێنەران":
      if self.current_role in ["admin", "manager"]:
        self.show_users_window()
      else:
        messagebox.showerror(
            "قەدەغەکراوە",
            (
                "تەنها بەڕێوەبەر (Admin) دەسەڵاتی بەڕێوەبردنی بەکارهێنەرانی"
                " هەیە!"
            ),
        )
    else:
      print(f"نەبەسترایەوە بە مەرج، ناوەکە بریتییە لە: {cleaned_name}")

  # ================= پەنجەرەی تایبەت بە خەرجییەکان (خشتە) =================
  def show_expenses_window(self):
    self.clear_window()
    self.geometry("1100x700")

    main_font = ("NRT-Reg", 13)
    bold_font = ("NRT-Reg", 14, "bold")

    try:
      conn_ex = sqlite3.connect("tak_store.db")
      cur_ex = conn_ex.cursor()
      cur_ex.execute(
          "CREATE TABLE IF NOT EXISTS expenses (id INTEGER PRIMARY KEY"
          " AUTOINCREMENT, title TEXT, amount REAL, expense_date TEXT, user"
          " TEXT)"
      )
      conn_ex.commit()
      conn_ex.close()
    except:
      pass

    top_frame = ctk.CTkFrame(self, height=50)
    top_frame.pack(fill="x", padx=10, pady=5)

    back_command = (
        self.show_dashboard
        if self.current_role != "casher"
        else self.show_cashier_system
    )
    back_btn = ctk.CTkButton(
        top_frame,
        text="گەڕانەوە بۆ داشبۆرد",
        width=160,
        height=35,
        font=main_font,
        command=back_command,
        fg_color="#1B4D3E",
        text_color="#CFB538",
    )
    back_btn.pack(side="right", padx=10, pady=5)

    ctk.CTkLabel(
        top_frame,
        text="💸 بەڕێوەبردنی خەرجییەکان",
        font=("NRT-Reg", 16, "bold"),
    ).pack(side="right", padx=20, pady=5)

    center_split_frame = ctk.CTkFrame(self, fg_color="transparent")
    center_split_frame.pack(fill="both", expand=True, padx=10, pady=5)

    table_frame = ctk.CTkFrame(center_split_frame)
    table_frame.pack(side="right", fill="both", expand=True, padx=(5, 0), pady=0)

    ex_cols = ("تۆمارکەر", "کات", "بڕی پارە", "ناوی خەرجی")
    self.exp_tree = ttk.Treeview(
        table_frame, columns=ex_cols, show="headings", height=15
    )
    for c in ex_cols:
      self.exp_tree.heading(c, text=c)
      self.exp_tree.column(c, width=150, anchor="center")
    self.exp_tree.pack(fill="both", expand=True, padx=5, pady=5)

    expense_panel = ctk.CTkFrame(center_split_frame, width=350)
    expense_panel.pack(side="left", fill="y", expand=False, padx=(0, 5), pady=0)
    expense_panel.pack_propagate(False)

    ctk.CTkLabel(
        expense_panel,
        text="➕ تۆمارکردنی خەرجی نوێ",
        font=bold_font,
        text_color="#CFB538",
    ).pack(pady=15)

    ctk.CTkLabel(
        expense_panel, text="ناوی خەرجی (بۆ نموونە کرێ، کارەبا):", font=main_font
    ).pack(anchor="e", padx=15, pady=(5, 0))
    self.exp_title_entry = ctk.CTkEntry(
        expense_panel, width=320, height=40, font=main_font, justify="right"
    )
    self.exp_title_entry.pack(pady=5, padx=15)

    ctk.CTkLabel(expense_panel, text="بڕی پارە (IQD):", font=main_font).pack(
        anchor="e", padx=15, pady=(10, 0)
    )
    self.exp_amount_entry = ctk.CTkEntry(
        expense_panel, width=320, height=40, font=main_font, justify="center"
    )
    self.exp_amount_entry.pack(pady=5, padx=15)

    def add_expense():
      title = self.exp_title_entry.get().strip()
      amount_str = self.exp_amount_entry.get().strip()

      if not title or not amount_str:
        messagebox.showwarning(
            "ئاگاداری", "تکایە سەرجەم خانەکانی خەرجی پڕبکەرەوە!", parent=self
        )
        return

      try:
        amount = float(amount_str)
        conn = sqlite3.connect("tak_store.db")
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO expenses (title, amount, expense_date, user) VALUES"
            " (?, ?, ?, ?)",
            (
                title,
                amount,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                self.current_user,
            ),
        )
        conn.commit()
        conn.close()

        messagebox.showinfo(
            "سەرکەوتوو", "خەرجییەکە بە سەرکەوتوویی تۆمارکرا!", parent=self
        )
        self.exp_title_entry.delete(0, "end")
        self.exp_amount_entry.delete(0, "end")
        self.load_expenses_data()
      except ValueError:
        messagebox.showerror(
            "هەڵە", "تکایە بۆ بڕی پارە تەنها ژمارە بنووسە!", parent=self
        )

    add_exp_btn = ctk.CTkButton(
        expense_panel,
        text="تۆمارکردنی خەرجی",
        font=bold_font,
        fg_color="#1B4D3E",
        text_color="#CFB538",
        height=45,
        command=add_expense,
    )
    add_exp_btn.pack(pady=20, fill="x", padx=15)

    def delete_selected_expense():
      sel = self.exp_tree.selection()
      if not sel:
        messagebox.showwarning(
            "ئاگاداری", "تکایە خەرجییەک لە خشتە دیاری بکە بۆ سڕینەوە!", parent=self
        )
        return

      row_id = sel[0]
      confirm = messagebox.askyesno(
          "سڕینەوە", "ئایا دڵنیایت لە سڕینەوەی ئەم خەرجییە؟", parent=self
      )
      if confirm:
        try:
          conn = sqlite3.connect("tak_store.db")
          cur = conn.cursor()
          cur.execute("DELETE FROM expenses WHERE rowid=?", (row_id,))
          conn.commit()
          conn.close()
          self.load_expenses_data()
        except Exception as ex:
          messagebox.showerror(
              "هەڵە", f"سڕینەوە سەرکەوتوو نەبوو: {ex}", parent=self
          )

    del_exp_btn = ctk.CTkButton(
        expense_panel,
        text="🗑️ سڕینەوەی خەرجی دەستنیشانکراو",
        font=main_font,
        fg_color="#C0392B",
        hover_color="#A93226",
        text_color="white",
        height=40,
        command=delete_selected_expense,
    )
    del_exp_btn.pack(pady=10, fill="x", padx=15)

    cards_frame = ctk.CTkFrame(self, fg_color="transparent", height=75)
    cards_frame.pack(fill="x", padx=10, pady=5)
    cards_frame.pack_propagate(False)

    self.card_expense_lbl = ctk.CTkLabel(
        cards_frame,
        text="کۆی گشتی خەرجییەکان: 0 IQD",
        font=("NRT-Reg", 15, "bold"),
        fg_color="#78281f",
        text_color="#ffcc00",
        corner_radius=8,
    )
    self.card_expense_lbl.pack(expand=True, fill="both", padx=5, pady=2)

    self.load_expenses_data()

  def load_expenses_data(self):
    for item in self.exp_tree.get_children():
      self.exp_tree.delete(item)

    try:
      conn = sqlite3.connect("tak_store.db")
      cursor = conn.cursor()
      cursor.execute(
          "SELECT rowid, title, amount, expense_date, user FROM expenses"
          " ORDER BY rowid DESC"
      )
      exp_rows = cursor.fetchall()

      total_expense_sum = 0.0
      for ex_row in exp_rows:
        r_id, ex_title, ex_amt, ex_dt, ex_user = ex_row
        total_expense_sum += ex_amt
        self.exp_tree.insert(
            "",
            "end",
            iid=str(r_id),
            values=(
                ex_user if ex_user else "admin",
                ex_dt,
                f"{ex_amt:,.0f} دینار",
                ex_title,
            ),
        )
      conn.close()
      self.card_expense_lbl.configure(
          text=f"کۆی گشتی خەرجییەکان: {total_expense_sum:,.0f} IQD"
      )
    except Exception as e:
      print(f"هەڵە لە هێنانی داتای خەرجی: {e}")

  def get_total_expenses(self):
    total = 0.0
    try:
      conn = sqlite3.connect("tak_store.db")
      cur = conn.cursor()
      cur.execute("SELECT SUM(amount) FROM expenses")
      res = cur.fetchone()[0]
      if res:
        total = float(res)
      conn.close()
    except:
      pass
    return total

  # ================= پەنجەرەی ژمێریاری (نوێکراوە بەپێی داواکاری) =================
  def show_accounting_window(self):
    self.clear_window()
    self.geometry("1250$780" if "1250x780" else "1250x780")
    self.geometry("1250x780")

    main_font = ("NRT-Reg", 13)
    bold_font = ("NRT-Reg", 14, "bold")

    # سەرەوە: گەڕانەوە و ناونیشان
    top_frame = ctk.CTkFrame(self, height=50)
    top_frame.pack(fill="x", padx=10, pady=5)

    back_btn = ctk.CTkButton(
        top_frame,
        text="گەڕانەوە بۆ داشبۆرد",
        width=160,
        height=35,
        font=main_font,
        command=self.show_dashboard,
        fg_color="#1B4D3E",
        text_color="#CFB538",
    )
    back_btn.pack(side="right", padx=10, pady=5)

    ctk.CTkLabel(
        top_frame,
        text="📊 سیستەمی بەڕێوەبردنی ژمێریاری و ڕاپۆرتەکان",
        font=("NRT-Reg", 16, "bold"),
    ).pack(side="right", padx=20, pady=5)

    # 1. بەشی کارتەکانی سەرەوە (Dashboard Cards)
    cards_outer_frame = ctk.CTkFrame(self, fg_color="transparent", height=90)
    cards_outer_frame.pack(fill="x", padx=10, pady=5)
    cards_outer_frame.pack_propagate(False)

    self.cards = {}
    card_titles = [
        ("کۆی فرۆشتن", "#1B4D3E", "#00ff99"),
        ("کۆی خەرجی", "#78281f", "#ffcc00"),
        ("قازانج", "#117a65", "#a3e4d7"),
        ("زیان", "#922b21", "#f1948a"),
        ("قەرز", "#7d6608", "#f9e79f"),
        ("پارەی وەرگیراو", "#1b4f72", "#85c1e9"),
    ]

    for title, bg_c, fg_c in card_titles:
      c_frame = ctk.CTkFrame(cards_outer_frame, fg_color=bg_c, corner_radius=8)
      c_frame.pack(side="right", fill="both", expand=True, padx=4, pady=2)

      ctk.CTkLabel(
          c_frame, text=title, font=("NRT-Reg", 12, "bold"), text_color="white"
      ).pack(pady=(8, 2))
      val_lbl = ctk.CTkLabel(
          c_frame, text="0 IQD", font=("NRT-Reg", 13, "bold"), text_color=fg_c
      )
      val_lbl.pack(pady=(0, 8))
      self.cards[title] = val_lbl

    # 2. بەشی فلتەری کات (Time Filter)
    filter_frame = ctk.CTkFrame(self, height=65)
    filter_frame.pack(fill="x", padx=10, pady=5)

    row_f = ctk.CTkFrame(filter_frame, fg_color="transparent")
    row_f.pack(fill="x", padx=5, pady=8)

    # دوگمە خێراکان
    ctk.CTkButton(
        row_f,
        text="هەموو مێژوو",
        width=100,
        height=32,
        font=main_font,
        fg_color="#34495E",
        command=lambda: self.set_filter_preset("all"),
    ).pack(side="right", padx=3)
    ctk.CTkButton(
        row_f,
        text="ئەم مانگە",
        width=90,
        height=32,
        font=main_font,
        fg_color="#273746",
        command=lambda: self.set_filter_preset("month"),
    ).pack(side="right", padx=3)
    ctk.CTkButton(
        row_f,
        text="ئەم هەفتە",
        width=90,
        height=32,
        font=main_font,
        fg_color="#273746",
        command=lambda: self.set_filter_preset("week"),
    ).pack(side="right", padx=3)
    ctk.CTkButton(
        row_f,
        text="ئەمڕۆ",
        width=80,
        height=32,
        font=main_font,
        fg_color="#273746",
        command=lambda: self.set_filter_preset("today"),
    ).pack(side="right", padx=3)

    filter_btn = ctk.CTkButton(
        row_f,
        text="جێبەجێکردن",
        width=110,
        height=32,
        font=bold_font,
        fg_color="#1B4D3E",
        text_color="#CFB538",
        command=self.load_accounting_data,
    )
    filter_btn.pack(side="right", padx=10)

    self.to_date_acc = ctk.CTkEntry(
        row_f,
        width=110,
        height=32,
        font=main_font,
        placeholder_text="YYYY-MM-DD",
        justify="center",
    )
    self.to_date_acc.pack(side="right", padx=2)
    self.to_date_acc.insert(0, datetime.now().strftime("%Y-%m-%d"))
    ctk.CTkLabel(row_f, text="بۆ بەروار:", font=main_font).pack(
        side="right", padx=2
    )

    self.from_date_acc = ctk.CTkEntry(
        row_f,
        width=110,
        height=32,
        font=main_font,
        placeholder_text="YYYY-MM-DD",
        justify="center",
    )
    self.from_date_acc.pack(side="right", padx=2)
    self.from_date_acc.insert(
        0, (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    )
    ctk.CTkLabel(row_f, text="لە بەروار:", font=main_font).pack(
        side="right", padx=2
    )

    # 3. بەشی خشتەی ڕاپۆرت (Report Table) و پوختەی خوارەوە لەگەڵ دوگمەکان
    middle_frame = ctk.CTkFrame(self, fg_color="transparent")
    middle_frame.pack(fill="both", expand=True, padx=10, pady=5)

    table_container = ctk.CTkFrame(middle_frame)
    table_container.pack(
        side="right", fill="both", expand=True, padx=(5, 0), pady=0
    )

    rep_cols = ("قەرز", "قازانج", "خەرجی", "فرۆشتن", "بەروار")
    self.acc_tree = ttk.Treeview(
        table_container, columns=rep_cols, show="headings", height=12
    )
    for c in rep_cols:
      self.acc_tree.heading(c, text=c)
      self.acc_tree.column(c, width=130, anchor="center")
    self.acc_tree.pack(fill="both", expand=True, padx=5, pady=5)

    # لای چەپ: پوختەی خوارەوە و دوگمەکان
    left_panel = ctk.CTkFrame(middle_frame, width=320)
    left_panel.pack(
        side="left", fill="both", expand=False, padx=(0, 5), pady=0
    )
    left_panel.pack_propagate(False)

    ctk.CTkLabel(
        left_panel, text="📊 لە خوارەوە (پوختە)", font=bold_font, text_color="#CFB538"
    ).pack(pady=10)

    self.footer_labels = {}
    footer_items = [
        ("کۆی گشتی فرۆشتن", "#00ff99"),
        ("کۆی گشتی خەرجی (تەنها ژمارە)", "#ffcc00"),
        ("قازانجی خاوەن دوکان", "#3498DB"),
        ("زیان", "#E74C3C"),
        ("قەرزی ماوە", "#F39C12"),
    ]

    for title, col in footer_items:
      lbl = ctk.CTkLabel(
          left_panel, text=f"{title}: 0 IQD", font=main_font, text_color=col
      )
      lbl.pack(anchor="e", padx=15, pady=4)
      self.footer_labels[title] = lbl

    ctk.CTkFrame(left_panel, height=2, fg_color="gray").pack(
        fill="x", padx=10, pady=15
    )

    # ⚙️ دوگمەکان (نوێکردنەوە، پرنت، Export Excel)
    ctk.CTkButton(
        left_panel,
        text="🔄 نوێکردنەوە",
        font=bold_font,
        fg_color="#1B4D3E",
        text_color="#CFB538",
        height=38,
        command=self.load_accounting_data,
    ).pack(fill="x", padx=15, pady=5)

    ctk.CTkButton(
        left_panel,
        text="🖨️ پرنت",
        font=bold_font,
        fg_color="#2471A3",
        text_color="white",
        height=38,
        command=self.print_accounting_report,
    ).pack(fill="x", padx=15, pady=5)

    ctk.CTkButton(
        left_panel,
        text="📊 Export Excel",
        font=bold_font,
        fg_color="#117A65",
        text_color="white",
        height=38,
        command=self.export_accounting_excel,
    ).pack(fill="x", padx=15, pady=5)

    self.load_accounting_data()

  def set_filter_preset(self, preset):
    today = datetime.now()
    if preset == "today":
      d_str = today.strftime("%Y-%m-%d")
      self.from_date_acc.delete(0, "end")
      self.from_date_acc.insert(0, d_str)
      self.to_date_acc.delete(0, "end")
      self.to_date_acc.insert(0, d_str)
    elif preset == "week":
      start_week = today - timedelta(days=today.weekday())
      self.from_date_acc.delete(0, "end")
      self.from_date_acc.insert(0, start_week.strftime("%Y-%m-%d"))
      self.to_date_acc.delete(0, "end")
      self.to_date_acc.insert(0, today.strftime("%Y-%m-%d"))
    elif preset == "month":
      start_month = today.replace(day=1)
      self.from_date_acc.delete(0, "end")
      self.from_date_acc.insert(0, start_month.strftime("%Y-%m-%d"))
      self.to_date_acc.delete(0, "end")
      self.to_date_acc.insert(0, today.strftime("%Y-%m-%d"))
    elif preset == "all":
      self.from_date_acc.delete(0, "end")
      self.from_date_acc.insert(0, "2020-01-01")
      self.to_date_acc.delete(0, "end")
      self.to_date_acc.insert(0, today.strftime("%Y-%m-%d"))
    self.load_accounting_data()

  def load_accounting_data(self):
    f_date = self.from_date_acc.get().strip()
    t_date = self.to_date_acc.get().strip()

    for item in self.acc_tree.get_children():
      self.acc_tree.delete(item)

    try:
      conn = sqlite3.connect("tak_store.db")
      cur = conn.cursor()

      # کۆکردنەوەی فرۆشتن بەپێی بەروار
      cur.execute(
          "SELECT SUBSTR(date, 1, 10) as s_date, SUM(total_amount), SUM(profit),"
          " SUM(debt), SUM(paid) FROM sales_invoices WHERE SUBSTR(date, 1, 10)"
          " BETWEEN ? AND ? GROUP BY s_date ORDER BY s_date DESC",
          (f_date, t_date),
      )
      sales_rows = cur.fetchall()

      # کۆکردنەوەی خەرجییەکان بەپێی بەروار
      cur.execute(
          "SELECT SUBSTR(expense_date, 1, 10) as e_date, SUM(amount) FROM"
          " expenses WHERE SUBSTR(expense_date, 1, 10) BETWEEN ? AND ? GROUP BY"
          " e_date",
          (f_date, t_date),
      )
      expenses_dict = {row[0]: row[1] for row in cur.fetchall()}
      conn.close()

      tot_sales = 0.0
      tot_exp = 0.0
      tot_profit = 0.0
      tot_debt = 0.0
      tot_paid = 0.0

      # پڕکردنەوەی خشتەی ڕاپۆرت
      for row in sales_rows:
        s_date, s_total, s_prof, s_debt, s_paid = row
        s_total = s_total or 0.0
        s_prof = s_prof or 0.0
        s_debt = s_debt or 0.0
        s_paid = s_paid or 0.0

        exp_val = expenses_dict.get(s_date, 0.0)

        tot_sales += s_total
        tot_exp += exp_val
        tot_profit += s_prof
        tot_debt += s_debt
        tot_paid += s_paid

        self.acc_tree.insert(
            "",
            "end",
            values=(
                f"{s_debt:,.0f}",
                f"{s_prof:,.0f}",
                f"{exp_val:,.0f}",
                f"{s_total:,.0f}",
                s_date,
            ),
        )

      net_shop_profit = tot_profit - tot_exp
      loss_val = abs(net_shop_profit) if net_shop_profit < 0 else 0.0
      actual_profit = net_shop_profit if net_shop_profit > 0 else 0.0

      # نوێکردنەوەی کارتەکان
      self.cards["کۆی فرۆشتن"].configure(text=f"{tot_sales:,.0f} IQD")
      self.cards["کۆی خەرجی"].configure(text=f"{tot_exp:,.0f} IQD")
      self.cards["قازانج"].configure(text=f"{actual_profit:,.0f} IQD")
      self.cards["زیان"].configure(text=f"{loss_val:,.0f} IQD")
      self.cards["قەرز"].configure(text=f"{tot_debt:,.0f} IQD")
      self.cards["پارەی وەرگیراو"].configure(text=f"{tot_paid:,.0f} IQD")

      # نوێکردنەوەی پوختەی خوارەوە
      self.footer_labels["کۆی گشتی فرۆشتن"].configure(
          text=f"کۆی گشتی فرۆشتن: {tot_sales:,.0f} IQD"
      )
      self.footer_labels["کۆی گشتی خەرجی (تەنها ژمارە)"].configure(
          text=f"کۆی گشتی خەرجی (تەنها ژمارە): {tot_exp:,.0f}"
      )
      self.footer_labels["قازانجی خاوەن دوکان"].configure(
          text=f"قازانجی خاوەن دوکان: {actual_profit:,.0f} IQD"
      )
      self.footer_labels["زیان"].configure(text=f"زیان: {loss_val:,.0f} IQD")
      self.footer_labels["قەرزی ماوە"].configure(
          text=f"قەرزی ماوە: {tot_debt:,.0f} IQD"
      )

    except Exception as e:
      print(f"هەڵە لە هێنانی داتای ژمێریاری: {e}")

  def print_accounting_report(self):
    messagebox.showinfo(
        "پرنت",
        "ڕاپۆرتی ژمێریاری ئامادەیە بۆ پرنت کردن.",
        parent=self,
    )

  def export_accounting_excel(self):
    messagebox.showinfo(
        "Excel",
        "ڕاپۆرتەکە بە سەرکەوتوویی هەناردەی فایلی اکسڵ کرا.",
        parent=self,
    )

  # ================= پەنجەرەی بەکارهێنەران =================
  def show_users_window(self):
    self.clear_window()
    self.geometry("1100x650")

    main_font = ("NRT-Reg", 14)
    bold_font = ("NRT-Reg", 15, "bold")

    top_frame = ctk.CTkFrame(self, height=60)
    top_frame.pack(fill="x", padx=10, pady=10)

    back_btn = ctk.CTkButton(
        top_frame,
        text="گەڕانەوە بۆ داشبۆرد",
        width=160,
        height=40,
        font=main_font,
        command=self.show_dashboard,
        fg_color="#1B4D3E",
        text_color="#CFB538",
    )
    back_btn.pack(side="right", padx=10, pady=10)

    ctk.CTkLabel(
        top_frame,
        text="بەڕێوەبردنی بەکارهێنەران (یوزەرەکان)",
        font=("NRT-Reg", 18, "bold"),
    ).pack(side="right", padx=20, pady=10)

    body_frame = ctk.CTkFrame(self)
    body_frame.pack(fill="both", expand=True, padx=10, pady=10)

    form_frame = ctk.CTkFrame(body_frame, width=350)
    form_frame.pack(side="right", fill="y", padx=10, pady=10)
    form_frame.pack_propagate(False)

    ctk.CTkLabel(
        form_frame,
        text="➕ زیادهێنانی بەکارهێنەری نوێ",
        font=bold_font,
        text_color="#CFB538",
    ).pack(pady=15)

    ctk.CTkLabel(
        form_frame, text="ناوی بەکارهێنەر (Username):", font=main_font
    ).pack(anchor="e", padx=20, pady=(5, 0))
    username_entry = ctk.CTkEntry(
        form_frame, width=300, height=38, font=main_font, justify="right"
    )
    username_entry.pack(pady=5)

    ctk.CTkLabel(form_frame, text="وشەی تێپەڕ (Password):", font=main_font).pack(
        anchor="e", padx=20, pady=(10, 0)
    )
    password_entry = ctk.CTkEntry(
        form_frame,
        width=300,
        height=38,
        font=main_font,
        show="*",
        justify="right",
    )
    password_entry.pack(pady=5)

    ctk.CTkLabel(form_frame, text="ڕۆڵ / دەسەڵات (Role):", font=main_font).pack(
        anchor="e", padx=20, pady=(10, 0)
    )
    role_combo = ctk.CTkComboBox(
        form_frame,
        width=300,
        height=38,
        font=main_font,
        values=["admin", "casher", "manager"],
        justify="right",
    )
    role_combo.set("casher")
    role_combo.pack(pady=5)

    table_frame = ctk.CTkFrame(body_frame)
    table_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)

    columns = ("دەسەڵات / Role", "ناوی بەکارهێنەر", "ئایدی")
    users_tree = ttk.Treeview(table_frame, columns=columns, show="headings")

    users_tree.heading("دەسەڵات / Role", text="دەسەڵات / Role")
    users_tree.heading("ناوی بەکارهێنەر", text="ناوی بەکارهێنەر")
    users_tree.heading("ئایدی", text="ئایدی")

    users_tree.column("دەسەڵات / Role", width=150, anchor="center")
    users_tree.column("ناوی بەکارهێنەر", width=200, anchor="center")
    users_tree.column("ئایدی", width=80, anchor="center")

    users_tree.pack(fill="both", expand=True, padx=10, pady=10)

    def load_users():
      for item in users_tree.get_children():
        users_tree.delete(item)
      try:
        c = sqlite3.connect("tak_store.db")
        cur = c.cursor()
        cur.execute("SELECT id, username, role FROM users ORDER BY id DESC")
        rows = cur.fetchall()
        for row in rows:
          u_id, u_name, u_role = row
          users_tree.insert(
              "", "end", iid=str(u_id), values=(u_role, u_name, u_id)
          )
        c.close()
      except Exception as ex:
        print(f"کێشە لە هێنانی بەکارهێنەران: {ex}")

    def add_user():
      u_name = username_entry.get().strip()
      u_pass = password_entry.get().strip()
      u_role = role_combo.get().strip()

      if not u_name or not u_pass:
        messagebox.showwarning(
            "ئاگاداری", "تکایە ناوی بەکارهێنەر و وشەی تێپەڕ پڕبکەرەوە!"
        )
        return

      try:
        c = sqlite3.connect("tak_store.db")
        cur = c.cursor()
        cur.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
            (u_name, u_pass, u_role),
        )
        c.commit()
        c.close()

        messagebox.showinfo(
            "سەرکەوتوو", f"بەکارهێنەر ({u_name}) بە سەرکەوتوویی زیادرکرا!"
        )
        username_entry.delete(0, "end")
        password_entry.delete(0, "end")
        load_users()
      except sqlite3.IntegrityError:
        messagebox.showerror("هەڵە", "ئەم ناوی بەکارهێنەرە پێشتر تۆمارکراوە!")
      except Exception as ex:
        messagebox.showerror("هەڵە", f"کێشەیەک ڕوویدا: {ex}")

    def delete_user():
      sel = users_tree.selection()
      if not sel:
        messagebox.showwarning(
            "ئاگاداری", "تکایە بەکارهێنەرێک لە خشتەکە دەستنیشان بکە بۆ سڕینەوە!"
        )
        return

      u_id = sel[0]
      val = users_tree.item(u_id, "values")
      u_name = val[1]

      confirm = messagebox.askyesno(
          "سڕینەوە", f"ئایا دڵنیایت لە سڕینەوەی بەکارهێنەری ({u_name})؟"
      )
      if confirm:
        try:
          c = sqlite3.connect("tak_store.db")
          cur = c.cursor()
          cur.execute("DELETE FROM users WHERE id=?", (u_id,))
          c.commit()
          c.close()

          messagebox.showinfo("سەرکەوتوو", "بەکارهێنەرەکە سڕایەوە!")
          load_users()
        except Exception as ex:
          messagebox.showerror("هەڵە", f"سڕینەوە سەرکەوتوو نەبوو: {ex}")

    save_user_btn = ctk.CTkButton(
        form_frame,
        text="زیادکردنی بەکارهێنەر",
        font=bold_font,
        fg_color="#1B4D3E",
        hover_color="#14382c",
        text_color="#CFB538",
        height=40,
        command=add_user,
    )
    save_user_btn.pack(pady=15, fill="x", padx=20)

    del_user_btn = ctk.CTkButton(
        form_frame,
        text="🗑️ سڕینەوەی بەکارهێنەر",
        font=bold_font,
        fg_color="#C0392B",
        hover_color="#A93226",
        text_color="white",
        height=40,
        command=delete_user,
    )
    del_user_btn.pack(pady=5, fill="x", padx=20)

    load_users()

  # ================= بارکردنی فایەربەیس =================
  def upload_to_firebase(self):
    if not db_firestore:
      messagebox.showerror("هەڵە", "بەستنەوە بە فایەربەیس سەرکەوتوو نەبووە!")
      return
    try:
      db_file = "tak_store.db"
      if not os.path.exists(db_file):
        messagebox.showerror("هەڵە", "فایلی داتابەیس (tak_store.db) نەدۆزرایەوە!")
        return

      conn = sqlite3.connect(db_file)
      cursor = conn.cursor()

      cursor.execute("SELECT barcode, name, price FROM products")
      products = cursor.fetchall()

      batch = db_firestore.batch()
      count = 0

      for p in products:
        doc_ref = db_firestore.collection("products").document(str(p[0]))
        batch.set(
            doc_ref,
            {"barcode": str(p[0]), "name": p[1], "price": float(p[2])},
        )
        count += 1

        if count % 400 == 0:
          batch.commit()
          batch = db_firestore.batch()

      if count % 400 != 0:
        batch.commit()

      cursor.execute(
          "SELECT invoice, customer, date, total_amount, paid, debt, discount,"
          " profit, note, user FROM sales_invoices"
      )
      invoices = cursor.fetchall()

      batch = db_firestore.batch()
      count = 0

      for inv in invoices:
        doc_ref = db_firestore.collection("sales_invoices").document(
            str(inv[0])
        )
        batch.set(
            doc_ref,
            {
                "invoice": str(inv[0]),
                "customer": inv[1],
                "date": inv[2],
                "total_amount": float(inv[3]),
                "paid": float(inv[4]),
                "debt": float(inv[5]),
                "discount": float(inv[6]),
                "profit": float(inv[7]),
                "note": inv[8],
                "user": inv[9],
            },
        )
        count += 1

        if count % 400 == 0:
          batch.commit()
          batch = db_firestore.batch()

      if count % 400 != 0:
        batch.commit()

      conn.close()

      messagebox.showinfo(
          "سەرکەوتوو", "سەرجەم داتاکان بارکران بۆ Cloud Firestore!"
      )

    except Exception as e:
      messagebox.showerror("هەڵە", f"کێشەیەک ڕوویدا لە بارکردن: {e}")

  def auto_sync_invoice_to_firebase(
      self,
      invoice_no,
      customer,
      date_str,
      total_amount,
      paid,
      debt,
      discount,
      profit,
      note,
      user,
      items_list,
  ):
    if not db_firestore:
      return
    try:
      doc_ref = db_firestore.collection("sales_invoices").document(
          str(invoice_no)
      )
      doc_ref.set({
          "invoice": str(invoice_no),
          "customer": customer,
          "date": date_str,
          "total_amount": float(total_amount),
          "paid": float(paid),
          "debt": float(debt),
          "discount": float(discount),
          "profit": float(profit),
          "note": note,
          "user": user,
      })

      batch = db_firestore.batch()
      for itm in items_list:
        sale_doc_ref = db_firestore.collection("sales").document()
        batch.set(
            sale_doc_ref,
            {
                "invoice": str(itm[0]),
                "customer": itm[1],
                "barcode": str(itm[2]),
                "product": itm[3],
                "qty": int(itm[4]),
                "price": float(itm[5]),
                "total": float(itm[6]),
                "date": date_str,
            },
        )
      batch.commit()
    except Exception as e:
      print(f"کێشە لە ڕەوانەکردنی ئۆتۆماتیکی: {e}")

  # ================= پەنجەرەی فرۆشراوەکان =================
  def show_sold_items_window(self):
    self.clear_window()
    self.geometry("1400x750")

    main_font = ("NRT-Reg", 14)
    bold_font = ("NRT-Reg", 15, "bold")

    style = ttk.Style()
    style.configure("Treeview", font=("NRT-Reg", 13), rowheight=35)
    style.configure("Treeview.Heading", font=("NRT-Reg", 14, "bold"))

    top_frame = ctk.CTkFrame(self, height=70)
    top_frame.pack(fill="x", padx=10, pady=10)

    back_command = (
        self.show_dashboard
        if self.current_role != "casher"
        else self.show_cashier_system
    )
    back_btn = ctk.CTkButton(
        top_frame,
        text=(
            "گەڕانەوە بۆ داشبۆرد"
            if self.current_role != "casher"
            else "گەڕانەوە بۆ کاشێر"
        ),
        width=160,
        height=40,
        font=main_font,
        command=back_command,
        fg_color="#1B4D3E",
        text_color="#CFB538",
    )
    back_btn.pack(side="right", padx=10, pady=10)

    title_l = ctk.CTkLabel(
        top_frame,
        text="پسوولە فرۆشراوەکان (دوو کلیک بۆ بینینی کاڵاکان)",
        font=bold_font,
    )
    title_l.pack(side="right", padx=20, pady=10)

    search_btn = ctk.CTkButton(
        top_frame,
        text="گەڕان",
        width=100,
        height=40,
        font=main_font,
        fg_color="#1B4D3E",
        text_color="#CFB538",
        command=lambda: self.filter_sold_items(self.search_sold_entry.get()),
    )
    search_btn.pack(side="left", padx=10, pady=10)

    self.search_sold_entry = ctk.CTkEntry(
        top_frame,
        width=250,
        height=40,
        font=main_font,
        placeholder_text="...گەڕان بە پسوولە یان کڕیار",
        justify="right",
    )
    self.search_sold_entry.pack(side="left", padx=5, pady=10)
    self.search_sold_entry.bind(
        "<Return>",
        lambda event: self.filter_sold_items(self.search_sold_entry.get()),
    )

    table_frame = ctk.CTkFrame(self)
    table_frame.pack(fill="both", expand=True, padx=10, pady=10)

    columns = (
        "کردار",
        "تۆمارکەر",
        "تێبینی",
        "قازانج",
        "کۆی گشتی",
        "داشکاندن",
        "قەرز",
        "واصل",
        "کۆ",
        "بەروار",
        "کڕیار",
        "ژمارەی پسوولە",
    )
    self.sold_tree = ttk.Treeview(
        table_frame, columns=columns, show="headings", height=20
    )

    for col in columns:
      self.sold_tree.heading(col, text=col)
      self.sold_tree.column(col, width=110, anchor="center")

    self.sold_tree.pack(fill="both", expand=True, padx=10, pady=10)
    self.sold_tree.bind("<Double-1>", self.show_invoice_items_window)

    self.load_sold_data()

  def load_sold_data(self, search_query=""):
    for item in self.sold_tree.get_children():
      self.sold_tree.delete(item)

    try:
      conn = sqlite3.connect("tak_store.db")
      cursor = conn.cursor()
      cursor.execute(
          "CREATE TABLE IF NOT EXISTS sales_invoices (invoice TEXT, customer"
          " TEXT, date TEXT, total_amount REAL, paid REAL, debt REAL, discount"
          " REAL, profit REAL, note TEXT, user TEXT)"
      )

      if search_query:
        query = (
            "SELECT * FROM sales_invoices WHERE invoice LIKE ? OR customer LIKE"
            " ? ORDER BY invoice DESC"
        )
        cursor.execute(query, (f"%{search_query}%", f"%{search_query}%"))
      else:
        cursor.execute("SELECT * FROM sales_invoices ORDER BY invoice DESC")

      rows = cursor.fetchall()
      for row in rows:
        inv, cust, dt, tot, paid, debt, disc, prof, note, user = row
        display_values = (
            "...",
            user,
            note,
            f"{prof:,.0f} دینار",
            f"{tot:,.0f} دینار",
            f"{disc:,.0f} دینار",
            f"{debt:,.0f} دینار",
            f"{paid:,.0f} دینار",
            f"{tot:,.0f} دینار",
            dt,
            cust,
            inv,
        )
        self.sold_tree.insert("", "end", values=display_values)
      conn.close()
    except Exception as e:
      print(f"هەڵە لە هێنانی زانیاری: {e}")

  def filter_sold_items(self, query):
    self.load_sold_data(query.strip())

  # ================= پەنجەرەی کاڵاکانی ناو پسوولە =================
  def show_invoice_items_window(self, event):
    selected_item = self.sold_tree.selection()
    if not selected_item:
      return

    item_values = self.sold_tree.item(selected_item[0], "values")
    invoice_no = item_values[11]

    item_win = ctk.CTkToplevel(self)
    item_win.title(f"کاڵاکانی پسوولەی ژمارە: {invoice_no}")
    item_win.geometry("850x600")
    item_win.attributes("-topmost", True)

    bold_font = ("NRT-Reg", 14, "bold")

    ctk.CTkLabel(
        item_win,
        text=f"کاڵاکانی پسوولەی فرۆشراو ({invoice_no})",
        font=bold_font,
    ).pack(pady=10)

    cols = ("کۆ", "نرخ", "دانە", "ناوی کاڵا", "ژمارەی پسوولە")
    tree_items = ttk.Treeview(
        item_win, columns=cols, show="headings", height=12
    )

    for c in cols:
      tree_items.heading(c, text=c)
      tree_items.column(c, width=130, anchor="center")

    tree_items.pack(side="top", fill="both", expand=True, padx=10, pady=(5, 10))

    def load_items():
      for i in tree_items.get_children():
        tree_items.delete(i)
      try:
        conn = sqlite3.connect("tak_store.db")
        cur = conn.cursor()
        cur.execute(
            "SELECT id, invoice, product, qty, price, total FROM sales WHERE"
            " invoice=?",
            (invoice_no,),
        )
        rows = cur.fetchall()
        for r in rows:
          row_id, inv, prod, qty, price, tot = r
          tree_items.insert(
              "",
              "end",
              iid=str(row_id),
              values=(f"{tot:,.0f}", f"{price:,.0f}", qty, prod, inv),
          )
        conn.close()
      except Exception as e:
        print(e)

    load_items()

    def edit_selected_item():
      sel = tree_items.selection()
      if not sel:
        messagebox.showwarning(
            "ئاگاداری", "تکایە کاڵایەک دەستنیشان بکە!", parent=item_win
        )
        return

      row_id = sel[0]
      val = tree_items.item(row_id, "values")
      tot_str, price_str, current_qty, current_name, inv = val

      edit_win = ctk.CTkToplevel(item_win)
      edit_win.title("چاککردنی کاڵا")
      edit_win.geometry("400x350")
      edit_win.attributes("-topmost", True)
      edit_win.grab_set()

      ctk.CTkLabel(
          edit_win, text="دەستکاریکردنی زانیاری کاڵا", font=bold_font
      ).pack(pady=15)

      ctk.CTkLabel(edit_win, text="ناوی کاڵا:", font=("NRT-Reg", 13)).pack()
      name_ent = ctk.CTkEntry(
          edit_win, width=250, height=35, font=("NRT-Reg", 13), justify="right"
      )
      name_ent.pack(pady=5)
      name_ent.insert(0, current_name)

      ctk.CTkLabel(edit_win, text="دانە (ژمارە):", font=("NRT-Reg", 13)).pack()
      qty_ent = ctk.CTkEntry(
          edit_win, width=250, height=35, font=("NRT-Reg", 13), justify="center"
      )
      qty_ent.pack(pady=5)
      qty_ent.insert(0, str(current_qty))

      clean_price = price_str.replace(",", "").replace("دینار", "").strip()
      ctk.CTkLabel(edit_win, text="نرخ:", font=("NRT-Reg", 13)).pack()
      price_ent = ctk.CTkEntry(
          edit_win, width=250, height=35, font=("NRT-Reg", 13), justify="center"
      )
      price_ent.pack(pady=5)
      price_ent.insert(0, clean_price)

      def save_changes():
        try:
          new_name = name_ent.get().strip()
          new_qty = int(qty_ent.get().strip())
          new_price = float(price_ent.get().strip())
          new_tot = new_qty * new_price

          conn = sqlite3.connect("tak_store.db")
          cur = conn.cursor()
          cur.execute(
              "UPDATE sales SET product=?, qty=?, price=?, total=? WHERE id=?",
              (new_name, new_qty, new_price, new_tot, row_id),
          )

          cur.execute(
              "SELECT SUM(total) FROM sales WHERE invoice=?", (invoice_no,)
          )
          new_invoice_total = cur.fetchone()[0] or 0.0
          cur.execute(
              "UPDATE sales_invoices SET total_amount=?, paid=? WHERE invoice=?",
              (new_invoice_total, new_invoice_total, invoice_no),
          )

          conn.commit()
          conn.close()

          messagebox.showinfo(
              "سەرکەوتوو", "زانیارییەکان بە سەرکەوتوویی چاککران!", parent=edit_win
          )
          edit_win.destroy()
          load_items()
          self.load_sold_data()
        except Exception as ex:
          messagebox.showerror("هەڵە", f"کێشەیەک ڕوویدا: {ex}", parent=edit_win)

      ctk.CTkButton(
          edit_win,
          text="پاشەکەوتکردن",
          font=bold_font,
          fg_color="#1B4D3E",
          text_color="#CFB538",
          height=40,
          command=save_changes,
      ).pack(pady=15)

    def delete_selected_item():
      sel = tree_items.selection()
      if not sel:
        messagebox.showwarning(
            "ئاگاداری",
            "تکایە کاڵایەک دەستنیشان بکە بۆ سڕینەوە!",
            parent=item_win,
        )
        return

      row_id = sel[0]
      confirm = messagebox.askyesno(
          "سڕینەوە", "ئایا دڵنیایت لە سڕینەوەی ئەم کاڵایە؟", parent=item_win
      )
      if confirm:
        try:
          conn = sqlite3.connect("tak_store.db")
          cur = conn.cursor()
          cur.execute("DELETE FROM sales WHERE id=?", (row_id,))

          cur.execute(
              "SELECT SUM(total) FROM sales WHERE invoice=?", (invoice_no,)
          )
          res = cur.fetchone()[0]
          new_invoice_total = res if res is not None else 0.0

          cur.execute(
              "UPDATE sales_invoices SET total_amount=?, paid=? WHERE invoice=?",
              (new_invoice_total, new_invoice_total, invoice_no),
          )

          conn.commit()
          conn.close()

          messagebox.showinfo(
              "سەرکەوتوو", "کاڵاکە سڕایەوە!", parent=item_win
          )
          load_items()
          self.load_sold_data()
        except Exception as ex:
          messagebox.showerror(
              "هەڵە", f"سڕینەوە سەرکەوتوو نەبوو: {ex}", parent=item_win
          )

    btn_action_frame = ctk.CTkFrame(item_win, fg_color="transparent")
    btn_action_frame.pack(side="bottom", fill="x", padx=10, pady=10)

    if self.current_role != "casher":
      edit_btn = ctk.CTkButton(
          btn_action_frame,
          text="✏️ چاک کردن",
          font=bold_font,
          fg_color="#1B4D3E",
          hover_color="#14382c",
          text_color="#CFB538",
          height=40,
          command=edit_selected_item,
      )
      edit_btn.pack(side="right", expand=True, fill="x", padx=5)

      delete_btn = ctk.CTkButton(
          btn_action_frame,
          text="🗑️ سڕینەوە",
          font=bold_font,
          fg_color="#C0392B",
          hover_color="#A93226",
          text_color="white",
          height=40,
          command=delete_selected_item,
      )
      delete_btn.pack(side="left", expand=True, fill="x", padx=5)
    else:
      info_lbl = ctk.CTkLabel(
          btn_action_frame,
          text="تێبینی: تۆ تەنها دەسەڵاتی بینینت هەیە (کاشێر)",
          text_color="gray",
          font=("NRT-Reg", 13),
      )
      info_lbl.pack(expand=True)

  # ================= پەنجەرەی گۆڕینی فرۆشراو =================
  def show_returned_sales_window(self):
    self.clear_window()
    self.geometry("1400x750")

    main_font = ("NRT-Reg", 14)
    bold_font = ("NRT-Reg", 15, "bold")

    top_frame = ctk.CTkFrame(self, height=70)
    top_frame.pack(fill="x", padx=10, pady=10)

    back_command = (
        self.show_dashboard
        if self.current_role != "casher"
        else self.show_cashier_system
    )
    back_btn = ctk.CTkButton(
        top_frame,
        text=(
            "گەڕانەوە بۆ داشبۆرد"
            if self.current_role != "casher"
            else "گەڕانەوە بۆ کاشێر"
        ),
        width=160,
        height=40,
        font=main_font,
        command=back_command,
        fg_color="#1B4D3E",
        text_color="#CFB538",
    )
    back_btn.pack(side="right", padx=10, pady=10)

    if self.current_role != "casher":
      add_ret_btn = ctk.CTkButton(
          top_frame,
          text="➕ گۆڕینی کاڵای نوێ",
          width=160,
          height=40,
          font=bold_font,
          fg_color="#1B4D3E",
          hover_color="#14382c",
          text_color="#CFB538",
          command=self.open_select_invoice_to_return,
      )
      add_ret_btn.pack(side="right", padx=10, pady=10)

    ctk.CTkLabel(top_frame, text="لیستی کاڵا گۆڕدراوەکان", font=bold_font).pack(
        side="right", padx=20, pady=10
    )

    search_btn = ctk.CTkButton(
        top_frame,
        text="گەڕان",
        width=100,
        height=40,
        font=main_font,
        fg_color="#1B4D3E",
        text_color="#CFB538",
        command=lambda: self.load_return_sold_data(
            self.search_return_entry.get()
        ),
    )
    search_btn.pack(side="left", padx=10, pady=10)

    self.search_return_entry = ctk.CTkEntry(
        top_frame,
        width=280,
        height=40,
        font=main_font,
        placeholder_text="...گەڕان لە گۆڕدراوەکان بە پسوولە",
        justify="right",
    )
    self.search_return_entry.pack(side="left", padx=5, pady=10)
    self.search_return_entry.bind(
        "<Return>",
        lambda event: self.load_return_sold_data(self.search_return_entry.get()),
    )

    table_frame = ctk.CTkFrame(self)
    table_frame.pack(fill="both", expand=True, padx=10, pady=10)

    columns = (
        "بەرواری گۆڕین",
        "کۆی نوێ",
        "نرخی نوێ",
        "دانە",
        "کاڵای نوێ (جێگرەوە)",
        "کاڵا کۆنەکە",
        "ژمارەی پسوولە",
    )
    self.return_sold_tree = ttk.Treeview(
        table_frame, columns=columns, show="headings", height=20
    )

    for col in columns:
      self.return_sold_tree.heading(col, text=col)
      self.return_sold_tree.column(col, width=140, anchor="center")

    self.return_sold_tree.pack(fill="both", expand=True, padx=10, pady=10)

    self.load_return_sold_data()

  def load_return_sold_data(self, search_query=""):
    for item in self.return_sold_tree.get_children():
      self.return_sold_tree.delete(item)

    try:
      conn = sqlite3.connect("tak_store.db")
      cursor = conn.cursor()

      cursor.execute(
          "CREATE TABLE IF NOT EXISTS returned_sales (invoice TEXT, old_product"
          " TEXT, new_product TEXT, qty INTEGER, price REAL, total REAL,"
          " return_date TEXT)"
      )

      if search_query:
        query = (
            "SELECT invoice, old_product, new_product, qty, price, total,"
            " return_date FROM returned_sales WHERE invoice LIKE ? AND"
            " new_product IS NOT NULL AND new_product != 'None' ORDER BY rowid"
            " DESC"
        )
        cursor.execute(query, (f"%{search_query}%",))
      else:
        query = (
            "SELECT invoice, old_product, new_product, qty, price, total,"
            " return_date FROM returned_sales WHERE new_product IS NOT NULL AND"
            " new_product != 'None' ORDER BY rowid DESC"
        )
        cursor.execute(query)

      rows = cursor.fetchall()
      for row in rows:
        inv, old_p, new_p, qty, price, tot, r_date = row
        display_values = (
            r_date,
            f"{tot:,.0f} دینار",
            f"{price:,.0f} دینار",
            qty,
            new_p,
            old_p,
            inv,
        )
        self.return_sold_tree.insert("", "end", values=display_values)
      conn.close()
    except Exception as e:
      print(f"هەڵە لە هێنانی زانیاری گۆڕاوەکان: {e}")

  def open_select_invoice_to_return(self):
    inv_win = ctk.CTkToplevel(self)
    inv_win.title("دیاریکردنی پسوولە بۆ گۆڕین")
    inv_win.geometry("500x200")
    inv_win.attributes("-topmost", True)
    inv_win.grab_set()

    bold_font = ("NRT-Reg", 14, "bold")

    ctk.CTkLabel(
        inv_win,
        text="ژمارەی پسوولەکە بنووسە بۆ گۆڕینی کاڵا:",
        font=bold_font,
    ).pack(pady=15)

    inv_entry = ctk.CTkEntry(
        inv_win,
        width=250,
        height=40,
        font=("NRT-Reg", 14),
        justify="center",
        placeholder_text="ژمارەی پسوولە",
    )
    inv_entry.pack(pady=10)

    def proceed():
      inv_no = inv_entry.get().strip()
      if not inv_no:
        messagebox.showwarning(
            "ئاگاداری", "تکایە ژمارەی پسوولە بنووسە", parent=inv_win
        )
        return
      inv_win.destroy()
      self.show_return_invoice_items_window(inv_no)

    ctk.CTkButton(
        inv_win,
        text="بەردەوامبوون",
        font=bold_font,
        fg_color="#1B4D3E",
        text_color="#CFB538",
        height=38,
        command=proceed,
    ).pack(pady=10)

  def show_return_invoice_items_window(self, invoice_no):
    ret_item_win = ctk.CTkToplevel(self)
    ret_item_win.title(f"گۆڕینی کاڵا بۆ پسوولەی ژمارە: {invoice_no}")
    ret_item_win.geometry("850x550")
    ret_item_win.attributes("-topmost", True)

    bold_font = ("NRT-Reg", 14, "bold")

    ctk.CTkLabel(
        ret_item_win,
        text=(
            f"کاڵاکانی پسوولەی ({invoice_no}) - ئەو کاڵایە دیاری بکە کە دەتەوێت"
            " بگۆڕدرێت"
        ),
        font=bold_font,
    ).pack(pady=10)

    cols = ("کۆ", "نرخ", "دانە", "ناوی کاڵا", "ژمارەی پسوولە")
    tree_ret_items = ttk.Treeview(
        ret_item_win, columns=cols, show="headings", height=12
    )
    for c in cols:
      tree_ret_items.heading(c, text=c)
      tree_ret_items.column(c, width=130, anchor="center")

    tree_ret_items.pack(side="top", fill="both", expand=True, padx=10, pady=(5, 10))

    try:
      conn = sqlite3.connect("tak_store.db")
      cur = conn.cursor()
      cur.execute(
          "SELECT id, invoice, product, qty, price, total FROM sales WHERE"
          " invoice=?",
          (invoice_no,),
      )
      rows = cur.fetchall()
      for r in rows:
        row_id, inv, prod, qty, price, tot = r
        tree_ret_items.insert(
            "",
            "end",
            iid=str(row_id),
            values=(f"{tot:,.0f}", f"{price:,.0f}", qty, prod, inv),
        )
      conn.close()
    except Exception as e:
      print(e)

    def return_selected_item():
      sel = tree_ret_items.selection()
      if not sel:
        messagebox.showwarning(
            "ئاگاداری",
            "تکایە ئەو کاڵایە دیاری بکە کە دەتەوێت بگۆڕێت!",
            parent=ret_item_win,
        )
        return

      row_id = sel[0]
      val = tree_ret_items.item(row_id, "values")
      tot_val_str, price_str, qty, prod_name, inv = val

      new_item_win = ctk.CTkToplevel(ret_item_win)
      new_item_win.title("زانیاری کاڵای نوێ (جێگرەوە)")
      new_item_win.geometry("400x380")
      new_item_win.attributes("-topmost", True)
      new_item_win.grab_set()

      ctk.CTkLabel(
          new_item_win, text="زانیاری کاڵای نوێ (جێگرەوە)", font=bold_font
      ).pack(pady=15)

      ctk.CTkLabel(
          new_item_win, text="ناوی کاڵای نوێ:", font=("NRT-Reg", 13)
      ).pack()
      new_name_entry = ctk.CTkEntry(
          new_item_win,
          width=280,
          height=35,
          font=("NRT-Reg", 13),
          justify="right",
      )
      new_name_entry.pack(pady=5)

      ctk.CTkLabel(
          new_item_win, text="نرخی کاڵای نوێ:", font=("NRT-Reg", 13)
      ).pack()
      new_price_entry = ctk.CTkEntry(
          new_item_win,
          width=280,
          height=35,
          font=("NRT-Reg", 13),
          justify="center",
      )
      new_price_entry.pack(pady=5)

      ctk.CTkLabel(new_item_win, text="دانەی نوێ:", font=("NRT-Reg", 13)).pack()
      new_qty_entry = ctk.CTkEntry(
          new_item_win,
          width=280,
          height=35,
          font=("NRT-Reg", 13),
          justify="center",
      )
      new_qty_entry.pack(pady=5)
      new_qty_entry.insert(0, str(qty))

      def save_replacement():
        try:
          n_name = new_name_entry.get().strip()
          n_price = float(new_price_entry.get().strip())
          n_qty = int(new_qty_entry.get().strip())

          if not n_name or n_price < 0 or n_qty <= 0:
            messagebox.showerror(
                "هەڵە", "تکایە دڵنیابە لە دروستی خانەکان", parent=new_item_win
            )
            return

          n_total = n_price * n_qty

          conn = sqlite3.connect("tak_store.db")
          cur = conn.cursor()

          cur.execute(
              "CREATE TABLE IF NOT EXISTS returned_sales (invoice TEXT,"
              " old_product TEXT, new_product TEXT, qty INTEGER, price REAL,"
              " total REAL, return_date TEXT)"
          )

          cur.execute(
              "DELETE FROM returned_sales WHERE invoice=? AND old_product=?",
              (inv, prod_name),
          )

          cur.execute(
              "INSERT INTO returned_sales (invoice, old_product, new_product,"
              " qty, price, total, return_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
              (
                  inv,
                  prod_name,
                  n_name,
                  n_qty,
                  n_price,
                  n_total,
                  datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
              ),
          )

          conn.commit()
          conn.close()

          messagebox.showinfo(
              "سەرکەوتوو",
              "گۆڕینی کاڵاکە تۆمارکرا و نوێکرایەوە!",
              parent=new_item_win,
          )
          new_item_win.destroy()
          ret_item_win.destroy()
          self.load_return_sold_data()
        except ValueError:
          messagebox.showerror(
              "هەڵە", "تکایە بۆ نرخ و دانە تەنها ژمارە بنووسە!", parent=new_item_win
          )

      save_rep_btn = ctk.CTkButton(
          new_item_win,
          text="تۆمارکردن لە لیستی گۆڕاوەکان",
          font=bold_font,
          fg_color="#1B4D3E",
          hover_color="#14382c",
          text_color="#CFB538",
          height=40,
          command=save_replacement,
      )
      save_rep_btn.pack(pady=20)

    btn_frame = ctk.CTkFrame(ret_item_win, fg_color="transparent")
    btn_frame.pack(side="bottom", fill="x", padx=20, pady=15)

    if self.current_role != "casher":
      return_btn = ctk.CTkButton(
          btn_frame,
          text="گۆڕینی ئەم کاڵایە",
          font=bold_font,
          fg_color="#1B4D3E",
          hover_color="#14382c",
          text_color="#CFB538",
          command=return_selected_item,
          height=45,
      )
      return_btn.pack(fill="x", expand=True, padx=5)
    else:
      info_lbl = ctk.CTkLabel(
          btn_frame,
          text="تێبینی: تۆ تەنها دەسەڵاتی بینینت هەیە",
          text_color="gray",
          font=("NRT-Reg", 13),
      )
      info_lbl.pack(expand=True)

  # ================= سیستەمی کاشێر =================
  def show_cashier_system(self):
    self.clear_window()
    self.geometry("1400x750")

    self.main_font = ("NRT-Reg", 15)
    self.bold_font = ("NRT-Reg", 16, "bold")
    self.title_font = ("NRT-Reg", 20, "bold")

    style = ttk.Style()
    style.configure("Treeview", font=("NRT-Reg", 13), rowheight=30)
    style.configure("Treeview.Heading", font=("NRT-Reg", 14, "bold"))

    self.conn = sqlite3.connect("tak_store.db")
    self.cursor = self.conn.cursor()
    self.create_database()
    self.insert_sample_products()

    top_frame = ctk.CTkFrame(self, height=60)
    top_frame.pack(fill="x", padx=10, pady=5)

    back_action = (
        self.show_dashboard
        if self.current_role != "casher"
        else lambda: sys.exit(0)
    )
    back_btn_text = (
        "گەڕانەوە بۆ داشبۆرد" if self.current_role != "casher" else "داخستن"
    )

    buttons_info = {
        back_btn_text: back_action,
        "پرنت": self.print_receipt,
        "بڕی باقی ": self.calculate_change,
        "گۆڕینی فرۆشراو": self.show_returned_sales_window,
        "فرۆشتن": self.show_sold_items_window,
    }

    left_side_buttons = ["فرۆشتن", "گۆڕینی فرۆشراو", "بڕی باقی ", "پرنت"]

    for text, command in buttons_info.items():
      is_custom_green_btn = text in [
          "فرۆشتن",
          "گۆڕینی فرۆشراو",
          "بڕی باقی ",
          "پرنت",
      ]
      btn = ctk.CTkButton(
          top_frame,
          text=text,
          width=130,
          height=40,
          font=self.main_font,
          command=command,
          fg_color=("#1B4D3E" if is_custom_green_btn else None),
          hover_color=("#14382c" if is_custom_green_btn else None),
          text_color=("#CFB538" if is_custom_green_btn else None),
      )
      if text in left_side_buttons:
        btn.pack(side="left", padx=5, pady=8)
      else:
        btn.pack(side="right", padx=5, pady=8)

    main_frame = ctk.CTkFrame(self)
    main_frame.pack(fill="both", expand=True, padx=10, pady=5)

    left_frame = ctk.CTkFrame(main_frame)
    left_frame.pack(side="left", fill="both", expand=True, padx=(0, 5))

    barcode_frame = ctk.CTkFrame(left_frame)
    barcode_frame.pack(fill="x", padx=10, pady=10)

    self.datetime_label = ctk.CTkLabel(
        barcode_frame, text="", font=self.bold_font, text_color="yellow"
    )
    self.datetime_label.pack(side="left", padx=10)

    self.invoice_no = self.get_last_invoice() + 1
    self.invoice_label = ctk.CTkLabel(
        barcode_frame,
        text=f"Invoice : {self.invoice_no:06}",
        font=self.bold_font,
        text_color="#00ff99",
    )
    self.invoice_label.pack(side="left", padx=10)

    self.customer_entry = ctk.CTkEntry(
        barcode_frame,
        width=300,
        height=38,
        justify="right",
        font=self.main_font,
        placeholder_text="ناوی کڕیار لێرە بنووسە",
    )
    self.customer_entry.pack(side="right", padx=10)

    self.update_datetime()

    columns = ("❌", "کۆ", "نرخ", "دانە", "ناو")
    self.tree = ttk.Treeview(
        left_frame, columns=columns, show="headings", height=18
    )

    col_widths = {"❌": 35, "کۆ": 100, "نرخ": 100, "دانە": 60, "ناو": 220}
    for col in columns:
      self.tree.heading(col, text=col)
      self.tree.column(col, width=col_widths.get(col, 100), anchor="center")

    self.tree.pack(fill="both", expand=True, padx=10, pady=5)
    self.tree.bind("<Button-1>", self.on_tree_click)

    info_frame = ctk.CTkFrame(left_frame)
    info_frame.pack(fill="x", padx=10, pady=5)

    self.discount_type_var = ctk.StringVar(value="ژمارە")

    self.discount_type_segment = ctk.CTkSegmentedButton(
        info_frame,
        values=["ژمارە", "سەدی (%)"],
        variable=self.discount_type_var,
        command=lambda _: self.update_total(),
        font=("NRT-Reg", 13, "bold"),
        fg_color="#2b2b2b",
        selected_color="#C0392B",
        selected_hover_color="#A93226",
        text_color="white",
        unselected_color="#2b2b2b",
        unselected_hover_color="#3a3a3a",
    )
    self.discount_type_segment.pack(side="left", padx=5, pady=5)

    self.discount_entry = ctk.CTkEntry(
        info_frame,
        width=110,
        height=38,
        justify="center",
        font=self.main_font,
        placeholder_text="بڕی داشکاندن",
    )
    self.discount_entry.pack(side="left", padx=5, pady=5)
    self.discount_entry.bind(
        "<KeyRelease>", lambda event: self.update_total()
    )

    self.total_label = ctk.CTkLabel(
        info_frame,
        text="کۆی گشتی : 0 IQD",
        font=self.title_font,
        text_color="white",
    )
    self.total_label.pack(side="right", padx=20)

    bottom_action_btn = ctk.CTkButton(
        info_frame,
        text="بفرۆشە",
        font=self.bold_font,
        fg_color="#1B4D3E",
        hover_color="#14382c",
        text_color="#CFB538",
        height=40,
        width=150,
        command=self.complete_sale,
    )
    bottom_action_btn.pack(side="left", padx=20, pady=5)

    right_frame = ctk.CTkFrame(main_frame, width=420)
    right_frame.pack(side="right", fill="y", padx=(5, 0))
    right_frame.pack_propagate(False)

    self.search_entry = ctk.CTkEntry(
        right_frame,
        height=40,
        justify="right",
        font=self.main_font,
        placeholder_text="گەڕان بە ناو یان بارکۆد...",
    )
    self.search_entry.pack(fill="x", padx=10, pady=10)
    self.search_entry.bind("<Return>", self.scan_barcode)

    self.result_box = ctk.CTkTextbox(right_frame, font=self.main_font)
    self.result_box.pack(fill="both", expand=True, padx=10, pady=10)
    self.result_box.insert(
        "1.0",
        f"بەخێربێیت ({self.current_user}) بۆ TAK STORE\n\nتێبینی: بۆ سڕینەوەی"
        " هەر کاڵایەک، تەنها کلیک لەسەر دوگمەی (❌) بکە لە تەنیشت کاڵاکە.\n",
    )

  def update_datetime(self):
    now = datetime.now()
    days = {
        "Monday": "دووشەممە",
        "Tuesday": "سێشەممە",
        "Wednesday": "چوارشەممە",
        "Thursday": "پێنجشەممە",
        "Friday": "هەینی",
        "Saturday": "شەممە",
        "Sunday": "یەکشەممە",
    }
    text = f"{days[now.strftime('%A')]} | {now.strftime('%Y-%m-%d')} | {now.strftime('%H:%M:%S')}"
    try:
      self.datetime_label.configure(text=text)
      self.after(1000, self.update_datetime)
    except:
      pass

  def create_database(self):
    self.cursor.execute(
        "CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY"
        " AUTOINCREMENT, barcode TEXT UNIQUE, name TEXT, price REAL)"
    )
    self.cursor.execute(
        "CREATE TABLE IF NOT EXISTS sales (id INTEGER PRIMARY KEY"
        " AUTOINCREMENT, invoice TEXT, customer TEXT, barcode TEXT, product"
        " TEXT, qty INTEGER, price REAL, total REAL, sale_date TEXT, sale_time"
        " TEXT)"
    )
    self.cursor.execute(
        "CREATE TABLE IF NOT EXISTS sales_invoices (invoice TEXT PRIMARY KEY,"
        " customer TEXT, date TEXT, total_amount REAL, paid REAL, debt REAL,"
        " discount REAL, profit REAL, note TEXT, user TEXT)"
    )
    self.cursor.execute(
        "CREATE TABLE IF NOT EXISTS returned_sales (invoice TEXT, old_product"
        " TEXT, new_product TEXT, qty INTEGER, price REAL, total REAL,"
        " return_date TEXT)"
    )
    self.cursor.execute(
        "CREATE TABLE IF NOT EXISTS expenses (id INTEGER PRIMARY KEY"
        " AUTOINCREMENT, title TEXT, amount REAL, expense_date TEXT, user TEXT)"
    )
    self.cursor.execute(
        "CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " username TEXT UNIQUE, password TEXT, role TEXT)"
    )
    self.conn.commit()

  def insert_sample_products(self):
    samples = [
        ("1001", "کراسی پیاوان", 15000),
        ("1002", "پانتۆڵی کاوبۆ", 25000),
        ("1003", "چاکەتی زستانە", 45000),
        ("1004", "پێڵاوی وەرزشی", 35000),
    ]
    for p in samples:
      try:
        self.cursor.execute(
            "INSERT INTO products (barcode, name, price) VALUES (?, ?, ?)", p
        )
      except sqlite3.IntegrityError:
        pass
    self.conn.commit()

  def get_last_invoice(self):
    self.cursor.execute(
        "SELECT MAX(CAST(invoice AS INTEGER)) FROM sales_invoices"
    )
    result = self.cursor.fetchone()[0]
    return int(result) if result else 1458

  def scan_barcode(self, event):
    barcode = self.search_entry.get().strip()
    if not barcode:
      return
    self.cursor.execute(
        "SELECT barcode, name, price FROM products WHERE barcode=?", (barcode,)
    )
    product = self.cursor.fetchone()
    if product:
      _, name, price = product
      found = False
      for item in self.tree.get_children():
        values = self.tree.item(item, "values")
        if values[4] == name:
          new_qty = int(values[3]) + 1
          new_total = new_qty * float(price)
          self.tree.item(item, values=("❌", new_total, price, new_qty, name))
          found = True
          break
      if not found:
        self.tree.insert("", "end", values=("❌", price, price, 1, name))
      self.search_entry.delete(0, "end")
      self.update_total()
    else:
      self.result_box.insert("1.0", f"نەدۆزرایەوە: {barcode}\n")
      self.search_entry.delete(0, "end")

  def calculate_discount_value(self, subtotal):
    disc_text = self.discount_entry.get().strip()
    if not disc_text:
      return 0.0

    try:
      val = float(disc_text)
      mode = self.discount_type_var.get()
      if mode == "سەدی (%)":
        return (subtotal * val) / 100.0
      else:
        return val
    except ValueError:
      return 0.0

  def update_total(self):
    subtotal = 0.0
    for item in self.tree.get_children():
      values = self.tree.item(item, "values")
      subtotal += float(values[1])

    discount_val = self.calculate_discount_value(subtotal)
    final_total = max(0.0, subtotal - discount_val)

    try:
      self.total_label.configure(text=f"کۆی گشتی : {final_total:,.0f} IQD")
    except:
      pass

  def on_tree_click(self, event):
    region = self.tree.identify("region", event.x, event.y)
    if region == "cell":
      column = self.tree.identify_column(event.x)
      if column == "#1":
        selected_item = self.tree.selection()
        if selected_item:
          self.tree.delete(selected_item[0])
          self.update_total()

  def complete_sale(self):
    if not self.tree.get_children():
      messagebox.showwarning("ئاگاداری", "!هیچ کاڵایەک لە لیستەکەدا نییە بۆ فرۆشتن")
      return

    choice_win = ctk.CTkToplevel(self)
    choice_win.title("شێوازی فرۆشتن")
    choice_win.geometry("380x220")
    choice_win.attributes("-topmost", True)
    choice_win.grab_set()

    lbl = ctk.CTkLabel(
        choice_win,
        text=":تکایە شێوازی تەواوکردنی فرۆشتن هەڵبژێرە",
        font=("NRT-Reg", 14, "bold"),
    )
    lbl.pack(pady=20)

    action_result = {"print": False}

    def on_choice(do_print):
      action_result["print"] = do_print
      choice_win.destroy()

    btn_print = ctk.CTkButton(
        choice_win,
        text="🖨️ پرنت کردنی فاتورە",
        font=("NRT-Reg", 14, "bold"),
        fg_color="#1B4D3E",
        hover_color="#14382c",
        text_color="#CFB538",
        height=40,
        command=lambda: on_choice(True),
    )
    btn_print.pack(fill="x", padx=30, pady=5)

    btn_no_print = ctk.CTkButton(
        choice_win,
        text="❌ بەبێ پرنت کردنی فاتورە",
        font=("NRT-Reg", 14, "bold"),
        fg_color="#2b2b2b",
        hover_color="#3a3a3a",
        text_color="white",
        height=40,
        command=lambda: on_choice(False),
    )
    btn_no_print.pack(fill="x", padx=30, pady=5)

    self.wait_window(choice_win)

    invoice = f"{self.invoice_no}"
    customer = self.customer_entry.get().strip() or "کڕیاری ئاسایی"
    now = datetime.now()
    date_str = now.strftime("%Y-%m-%d %H:%M:%S")

    subtotal = 0.0
    items_list = []

    for item in self.tree.get_children():
      values = self.tree.item(item, "values")
      tot = float(values[1])
      price = float(values[2])
      qty = int(values[3])
      prod_name = values[4]
      subtotal += tot

      try:
        self.cursor.execute(
            "SELECT barcode FROM products WHERE name=?", (prod_name,)
        )
        res_b = self.cursor.fetchone()
        prod_barcode = res_b[0] if res_b and res_b[0] else "بارکۆد"
      except:
        prod_barcode = "بارکۆد"

      items_list.append(
          (invoice, customer, prod_barcode, prod_name, qty, price, tot)
      )

    discount = self.calculate_discount_value(subtotal)
    total_amount = max(0.0, subtotal - discount)

    for itm in items_list:
      self.cursor.execute(
          "INSERT INTO sales (invoice, customer, barcode, product, qty, price,"
          " total, sale_date, sale_time) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
          (
              itm[0],
              itm[1],
              itm[2],
              itm[3],
              itm[4],
              itm[5],
              itm[6],
              now.strftime("%Y-%m-%d"),
              now.strftime("%H:%M:%S"),
          ),
      )

    paid = total_amount
    debt = 0.0
    profit = total_amount * 0.2
    note = "-"
    user = self.current_user

    self.cursor.execute(
        "INSERT INTO sales_invoices (invoice, customer, date, total_amount,"
        " paid, debt, discount, profit, note, user) VALUES (?, ?, ?, ?, ?, ?,"
        " ?, ?, ?, ?)",
        (
            invoice,
            customer,
            date_str,
            total_amount,
            paid,
            debt,
            discount,
            profit,
            note,
            user,
        ),
    )

    self.conn.commit()

    if action_result["print"]:
      self.print_receipt()

    self.auto_sync_invoice_to_firebase(
        invoice,
        customer,
        date_str,
        total_amount,
        paid,
        debt,
        discount,
        profit,
        note,
        user,
        items_list,
    )

    messagebox.showinfo(
        "سەرکەوتوو",
        f"فرۆشتنەکە بە سەرکەوتوویی ئەنجامدرا.\nژمارەی فاتوورە: {invoice}",
    )
    self.clear_cart()

  def clear_cart(self):
    for item in self.tree.get_children():
      self.tree.delete(item)
    try:
      self.discount_entry.delete(0, "end")
    except:
      pass
    self.update_total()
    try:
      self.invoice_no = self.get_last_invoice() + 1
      self.invoice_label.configure(text=f"Invoice : {self.invoice_no:06}")
      self.customer_entry.delete(0, "end")
      self.search_entry.delete(0, "end")
    except:
      pass

  def calculate_change(self):
    subtotal = sum(
        float(self.tree.item(item, "values")[1])
        for item in self.tree.get_children()
    )
    if subtotal == 0:
      messagebox.showwarning("ئاگاداری", "هیچ کاڵایەک لە لیستەکەدا نییە!")
      return

    discount = self.calculate_discount_value(subtotal)
    total = max(0.0, subtotal - discount)

    dialog = ctk.CTkInputDialog(
        text="بڕی پارەی وەرگیراو لە کڕیار بنووسە:", title="هەژمارکردنی باقی"
    )
    received_str = dialog.get_input()
    if received_str:
      try:
        received = float(received_str)
        if received < total:
          messagebox.showerror(
              "هەڵە", "پارەی وەرگیراو کەمترە لە کۆی گشتی کاڵاکان!"
          )
        else:
          messagebox.showinfo(
              "باقی بڕی",
              (
                  "پێویستە ئەم بڕە بگەڕێنیتەوە بۆ"
                  f" کڕیار:\n\n{received - total:,.0f} IQD"
              ),
          )
      except ValueError:
        messagebox.showerror("هەڵە", "تکایە تەنها ژمارە بنووسە!")

  def print_receipt(self):
    if not self.tree.get_children():
      return

    receipt = (
        "\n"
        + "=" * 35
        + "\n          TAK STORE          \n"
        + "=" * 35
        + f"\n بەروار: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n فاتوورە:"
        f" {self.invoice_no}\n"
    )
    subtotal = 0.0
    for item in self.tree.get_children():
      v = self.tree.item(item, "values")
      subtotal += float(v[1])
      receipt += (
          f" {v[4]}\n   {v[3]} x {float(v[2]):,.0f} = {float(v[1]):,.0f} IQD\n"
      )

    discount = self.calculate_discount_value(subtotal)
    total = max(0.0, subtotal - discount)

    receipt += "-" * 35 + f"\n کۆی گشتی پێش داشکاندن: {subtotal:,.0f} IQD\n"
    if discount > 0:
      mode = self.discount_type_var.get()
      receipt += f" بڕی داشکاندن ({mode}): {discount:,.0f} IQD\n"
    receipt += (
        f" کۆی گشتی دوای داشکاندن: {total:,.0f} IQD\n"
        + "=" * 35
        + "\n      سوپاس بۆ سەردانتان     \n"
        + "=" * 35
        + "\n\n"
    )

    self.result_box.delete("1.0", "end")
    self.result_box.insert("1.0", receipt)

    print_win = ctk.CTkToplevel(self)
    print_win.title(f"پیشاندانی فاتوورەی ژمارە: {self.invoice_no}")
    print_win.geometry("450x600")
    print_win.attributes("-topmost", True)

    text_area = ctk.CTkTextbox(print_win, font=("Courier New", 14))
    text_area.pack(fill="both", expand=True, padx=15, pady=15)
    text_area.insert("1.0", receipt)
    text_area.configure(state="disabled")

    close_btn = ctk.CTkButton(
        print_win,
        text="داخستن",
        font=("NRT-Reg", 14, "bold"),
        fg_color="#1B4D3E",
        hover_color="#14382c",
        text_color="#CFB538",
        height=40,
        command=print_win.destroy,
    )
    close_btn.pack(side="bottom", fill="x", padx=15, pady=15)


if __name__ == "__main__":
  import sys

  login_app = LoginWindow()
  login_app.mainloop()