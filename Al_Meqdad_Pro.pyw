# -*- coding: utf-8 -*-
"""
نظام المقداد المحاسبي - AL-Meqdad ADVERTISING
تطبيق سطح مكتب لويندوز (يعمل بدون إنترنت وبدون شاشة سوداء)
صنعاء - شارع الزراعة - أمام الكلية الوطنية للعلوم الصحية
تواصل: 774255220 - 773540010 - 01298347
"""
import os
import sys
import shutil
import sqlite3
from datetime import datetime, date
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# مسار البيانات الدائم (لا يُحذف عند تحديث البرنامج)
APP_DIR = os.path.join(os.getenv("APPDATA") or os.path.expanduser("~"), "AlMeqdadAccounting")
BACKUP_DIR = os.path.join(APP_DIR, "Backups")
DB_PATH = os.path.join(APP_DIR, "almeqdad_accounting.db")
os.makedirs(BACKUP_DIR, exist_ok=True)

# ألوان الهوية (أسود / ذهبي / تيل / فضي)
BG_DARK = "#121316"
BG_PANEL = "#1C1E24"
BG_LIGHT = "#F4F6F9"
GOLD = "#C5A059"
TEAL = "#0F5A5C"
TEXT_WHITE = "#FFFFFF"
TEXT_DARK = "#1F2937"
GREEN = "#15803D"
RED = "#B91C1C"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            inv_no TEXT UNIQUE,
            inv_date TEXT,
            cust_name TEXT,
            phone TEXT,
            desc TEXT,
            print_type TEXT,
            meters REAL,
            price REAL,
            total REAL,
            paid REAL,
            remaining REAL,
            status TEXT,
            notes TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS daily_accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_date TEXT,
            daily_income REAL DEFAULT 0,
            banner_meters TEXT,
            flex_meters TEXT,
            purchase_details TEXT,
            purchase_amount REAL DEFAULT 0,
            youssef_out REAL DEFAULT 0,
            abdulghani_out REAL DEFAULT 0,
            electricity REAL DEFAULT 0,
            rent REAL DEFAULT 0,
            maintenance REAL DEFAULT 0,
            net_remaining REAL DEFAULT 0,
            notes TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS treasury (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            v_date TEXT,
            v_type TEXT,
            category TEXT,
            amount REAL DEFAULT 0,
            description TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS section_ledger (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            entry_date TEXT,
            section_name TEXT,
            description TEXT,
            amount REAL DEFAULT 0,
            notes TEXT
        )
    """)
    cur.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('password', '1234')")
    cur.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('shop_name', 'المقداد للدعاية والإعلان')")
    cur.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('phones', '774255220 - 773540010 - 01298347')")
    conn.commit()
    conn.close()

def get_db():
    return sqlite3.connect(DB_PATH)

def fmt(n):
    try:
        return f"{float(n or 0):,.0f}"
    except Exception:
        return "0"

class AlMeqdadApp:
    def __init__(self, root):
        self.root = root
        self.root.title("المقداد للدعاية والإعلان - النظام المحاسبي")
        self.root.geometry("1120x680")
        self.root.configure(bg=BG_LIGHT)
        self.root.minsize(920, 600)

        try:
            base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
            icon_path = os.path.join(base, "logo.ico")
            if os.path.exists(icon_path):
                self.root.iconbitmap(icon_path)
        except Exception:
            pass

        self.show_login()

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def show_login(self):
        self.clear()
        frame = tk.Frame(self.root, bg=BG_DARK)
        frame.pack(fill="both", expand=True)

        card = tk.Frame(frame, bg=BG_PANEL, bd=2, relief="solid", highlightbackground=GOLD, highlightthickness=2, padx=40, pady=35)
        card.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(card, text="المقداد للدعاية والإعلان", font=("Tahoma", 20, "bold"), fg=TEXT_WHITE, bg=BG_PANEL).pack(pady=(0, 4))
        tk.Label(card, text="AL-Meqdad ADVERTISING", font=("Arial", 10, "bold"), fg=GOLD, bg=BG_PANEL).pack(pady=(0, 18))
        tk.Label(card, text="أدخل كلمة المرور للدخول:", font=("Tahoma", 11), fg="#D1D5DB", bg=BG_PANEL).pack(pady=(0, 8))

        self.pwd_var = tk.StringVar()
        ent = tk.Entry(card, textvariable=self.pwd_var, show="●", font=("Tahoma", 16), justify="center", width=18, bg="#111", fg=GOLD, insertbackground=GOLD)
        ent.pack(pady=(0, 14), ipady=5)
        ent.focus_set()
        ent.bind("<Return>", lambda e: self.check_login())

        self.login_msg = tk.Label(card, text="", font=("Tahoma", 10), fg="#F87171", bg=BG_PANEL)
        self.login_msg.pack()

        tk.Button(card, text="دخول إلى النظام", font=("Tahoma", 12, "bold"), bg=GOLD, fg=BG_DARK,
                  padx=24, pady=8, bd=0, cursor="hand2", command=self.check_login).pack(pady=(8, 12))
        tk.Label(card, text="كلمة السر الافتراضية: 1234", font=("Tahoma", 9), fg="#9CA3AF", bg=BG_PANEL).pack()

    def check_login(self):
        conn = get_db()
        row = conn.execute("SELECT value FROM settings WHERE key='password'").fetchone()
        conn.close()
        real_pwd = row[0] if row else "1234"
        if self.pwd_var.get().strip() == real_pwd:
            self.build_main_ui()
        else:
            self.login_msg.config(text="كلمة المرور غير صحيحة!")
            self.pwd_var.set("")

    def build_main_ui(self):
        self.clear()
        header = tk.Frame(self.root, bg=BG_DARK, height=62)
        header.pack(fill="x", side="top")
        tk.Label(header, text="المقداد للدعاية والإعلان  |  النظام المحاسبي", font=("Tahoma", 16, "bold"),
                 fg=TEXT_WHITE, bg=BG_DARK).pack(side="right", padx=18, pady=12)
        tk.Label(header, text="صنعاء - شارع الزراعة  |  774255220 - 773540010", font=("Tahoma", 10, "bold"),
                 fg=GOLD, bg=BG_DARK).pack(side="left", padx=18)

        body = tk.Frame(self.root, bg=BG_LIGHT)
        body.pack(fill="both", expand=True)

        sidebar = tk.Frame(body, bg=BG_PANEL, width=200)
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)

        self.content = tk.Frame(body, bg=BG_LIGHT, padx=14, pady=14)
        self.content.pack(side="left", fill="both", expand=True)

        nav_items = [
            ("🏠  الملخص ولوحة التحكم", self.show_dashboard),
            ("🧾  الفواتير وديون العملاء", self.show_invoices),
            ("📅  الحساب اليومي (بنر/فلكس)", self.show_daily),
            ("💰  الخزنة (قبض/صرف)", self.show_treasury),
            ("📂  سحبيات الأقسام", self.show_sections),
            ("💾  نسخ احتياطي واستعادة", self.show_backup),
        ]
        for text, cmd in nav_items:
            tk.Button(sidebar, text=text, font=("Tahoma", 11, "bold"), fg=TEXT_WHITE, bg=BG_PANEL,
                      activebackground=GOLD, activeforeground=BG_DARK, bd=0, anchor="e",
                      padx=14, pady=12, cursor="hand2", command=cmd).pack(fill="x", pady=1)

        self.show_dashboard()

    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def show_dashboard(self):
        self.clear_content()
        tk.Label(self.content, text="الملخص المالي الشامل", font=("Tahoma", 15, "bold"), bg=BG_LIGHT, fg=BG_DARK).pack(anchor="e", pady=(0, 12))

        conn = get_db()
        inv_tot = conn.execute("SELECT COALESCE(SUM(total),0) FROM invoices").fetchone()[0]
        inv_rem = conn.execute("SELECT COALESCE(SUM(remaining),0) FROM invoices").fetchone()[0]
        d_inc = conn.execute("SELECT COALESCE(SUM(daily_income),0) FROM daily_accounts").fetchone()[0]
        d_exp = conn.execute("SELECT COALESCE(SUM(purchase_amount+youssef_out+abdulghani_out+electricity+rent+maintenance),0) FROM daily_accounts").fetchone()[0]
        s_exp = conn.execute("SELECT COALESCE(SUM(amount),0) FROM section_ledger").fetchone()[0]
        c_in = conn.execute("SELECT COALESCE(SUM(amount),0) FROM treasury WHERE v_type='قبض'").fetchone()[0]
        c_out = conn.execute("SELECT COALESCE(SUM(amount),0) FROM treasury WHERE v_type='صرف'").fetchone()[0]
        conn.close()

        cards_frame = tk.Frame(self.content, bg=BG_LIGHT)
        cards_frame.pack(fill="x", pady=6)
        kpis = [
            ("رصيد الخزينة الحالي", fmt(c_in - c_out), GREEN),
            ("إجمالي المبيعات (فواتير + يومي)", fmt(inv_tot + d_inc), TEAL),
            ("إجمالي المصروفات والسحبيات", fmt(d_exp + s_exp), RED),
            ("ديون العملاء (المتبقي)", fmt(inv_rem), "#B45309"),
        ]
        for lbl, val, clr in kpis:
            box = tk.Frame(cards_frame, bg="white", bd=1, relief="solid", padx=16, pady=18)
            box.pack(side="right", expand=True, fill="x", padx=6)
            tk.Label(box, text=lbl, font=("Tahoma", 10, "bold"), fg="#4B5563", bg="white").pack()
            tk.Label(box, text=val, font=("Tahoma", 18, "bold"), fg=clr, bg="white").pack(pady=(6, 0))

        info = tk.Frame(self.content, bg="white", bd=1, relief="solid", padx=18, pady=16)
        info.pack(fill="x", pady=16)
                tk.Label(info, text="مسار قاعدة البيانات التلقائي (دائم ولا يُحذف عند التحديث):\n" + DB_PATH,
                 font=("Tahoma", 10), fg=TEXT_DARK, bg="white", justify="right").pack(anchor="e")
        tk.Label(info, text="مجلد النسخ الاحتياطية التلقائي:\n" + BACKUP_DIR,
                 font=("Tahoma", 10), fg=TEAL, bg="white", justify="right").pack(anchor="e", pady=(8, 0))

    def show_invoices(self):
        self.clear_content()
        tk.Label(self.content, text="إدارة الفواتير وديون العملاء", font=("Tahoma", 14, "bold"), bg=BG_LIGHT, fg=BG_DARK).pack(anchor="e", pady=(0, 8))

        form = tk.Frame(self.content, bg="white", bd=1, relief="solid", padx=12, pady=10)
        form.pack(fill="x", pady=(0, 10))

        fields = {}
        labels = [("cust", "اسم العميل"), ("phone", "الهاتف"), ("desc", "البيان / العمل"),
                  ("ptype", "النوع (بنر/فلكس)"), ("meters", "الأمتار"), ("price", "سعر المتر"), ("paid", "المدفوع")]
        for i, (k, l) in enumerate(labels):
            col = i % 4
            row = (i // 4) * 2
            tk.Label(form, text=l, font=("Tahoma", 9, "bold"), bg="white").grid(row=row, column=3-col, sticky="e", padx=6, pady=2)
            v = tk.StringVar(value="فلكس" if k == "ptype" else ("1" if k == "meters" else ("0" if k in ("price","paid") else "")))
            tk.Entry(form, textvariable=v, font=("Tahoma", 10), justify="right", width=20).grid(row=row+1, column=3-col, padx=6, pady=2)
            fields[k] = v

        def save_inv():
            cust = fields["cust"].get().strip()
            desc = fields["desc"].get().strip()
            if not cust or not desc:
                messagebox.showwarning("تنبيه", "الرجاء إدخال اسم العميل والبيان")
                return
            try:
                m = float(fields["meters"].get() or 0)
                p = float(fields["price"].get() or 0)
                paid = float(fields["paid"].get() or 0)
            except ValueError:
                messagebox.showerror("خطأ", "تأكد من إدخال أرقام صحيحة في الأمتار والسعر والمدفوع")
                return
            total = m * p
            rem = total - paid
            status = "خالص" if rem <= 0 else ("جزئي" if paid > 0 else "آجل")
            conn = get_db()
            cnt = conn.execute("SELECT COUNT(*) FROM invoices").fetchone()[0]
            inv_no = f"INV-{1001 + cnt}"
            d = date.today().isoformat()
            conn.execute("INSERT INTO invoices (inv_no,inv_date,cust_name,phone,desc,print_type,meters,price,total,paid,remaining,status,notes) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
                         (inv_no, d, cust, fields["phone"].get().strip(), desc, fields["ptype"].get().strip(), m, p, total, paid, rem, status, ""))
            if paid > 0:
                conn.execute("INSERT INTO treasury (v_date,v_type,category,amount,description) VALUES (?,?,?,?,?)",
                             (d, "قبض", "فاتورة", paid, f"دفعة فاتورة {inv_no} - {cust}"))
            conn.commit()
            conn.close()
            self.show_invoices()

        tk.Button(form, text="حفظ الفاتورة وترحيل الدفعة للخزنة", font=("Tahoma", 10, "bold"),
                  bg=TEAL, fg="white", bd=0, padx=16, pady=6, command=save_inv).grid(row=3, column=0, padx=6, pady=6)

        cols = ("status", "rem", "paid", "total", "desc", "cust", "date", "no")
        tree = ttk.Treeview(self.content, columns=cols, show="headings", height=12)
        heads = [("no","رقم"),("date","التاريخ"),("cust","العميل"),("desc","البيان"),("total","الإجمالي"),("paid","المدفوع"),("rem","المتبقي (دين)"),("status","الحالة")]
        for k, t in heads:
            tree.heading(k, text=t)
            tree.column(k, width=105, anchor="center")
        tree.pack(fill="both", expand=True)

        conn = get_db()
        for r in conn.execute("SELECT inv_no,inv_date,cust_name,desc,total,paid,remaining,status FROM invoices ORDER BY id DESC"):
            tree.insert("", "end", values=(r[7], fmt(r[6]), fmt(r[5]), fmt(r[4]), r[3], r[2], r[1], r[0]))
        conn.close()

    def show_daily(self):
        self.clear_content()
        tk.Label(self.content, text="الحساب اليومي (بنر / فلكس / الكهرباء / الإيجار / الصيانة)", font=("Tahoma", 14, "bold"), bg=BG_LIGHT, fg=BG_DARK).pack(anchor="e", pady=(0, 8))

        form = tk.Frame(self.content, bg="white", bd=1, relief="solid", padx=12, pady=10)
        form.pack(fill="x", pady=(0, 10))
        keys = [("inc","المدخول اليومي"),("ban","بنر"),("flx","فلكس"),("pdet","تفصيل المشتريات"),
                ("pamt","مبلغ المشتريات"),("you","مخروج يوسف"),("abd","مخروج عبد الغني"),
                ("elec","الكهرباء"),("rent","الإيجار"),("maint","الصيانة")]
        f = {}
        for i, (k, l) in enumerate(keys):
            c = i % 5
            r = (i // 5) * 2
            tk.Label(form, text=l, font=("Tahoma", 9, "bold"), bg="white").grid(row=r, column=4-c, sticky="e", padx=5)
            v = tk.StringVar(value="0" if k in ("inc","pamt","you","abd","elec","rent","maint") else "")
            tk.Entry(form, textvariable=v, font=("Tahoma", 10), justify="right", width=15).grid(row=r+1, column=4-c, padx=5, pady=2)
            f[k] = v

        def save_daily():
            try:
                inc = float(f["inc"].get() or 0)
                pamt = float(f["pamt"].get() or 0)
                you = float(f["you"].get() or 0)
                abd = float(f["abd"].get() or 0)
                elec = float(f["elec"].get() or 0)
                rent = float(f["rent"].get() or 0)
                maint = float(f["maint"].get() or 0)
            except ValueError:
                messagebox.showerror("خطأ", "أدخل أرقاماً صحيحة في خانات المبالغ")
                return
            net = inc - (pamt + you + abd + elec + rent + maint)
            conn = get_db()
            conn.execute("""INSERT INTO daily_accounts
                (entry_date,daily_income,banner_meters,flex_meters,purchase_details,purchase_amount,youssef_out,abdulghani_out,electricity,rent,maintenance,net_remaining,notes)
                VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (date.today().isoformat(), inc, f["ban"].get(), f["flx"].get(), f["pdet"].get(), pamt, you, abd, elec, rent, maint, net, ""))
            conn.commit()
            conn.close()
            self.show_daily()

        tk.Button(form, text="حفظ الحساب اليومي", font=("Tahoma", 10, "bold"), bg=TEAL, fg="white", bd=0, padx=16, pady=6, command=save_daily).grid(row=4, column=0, columnspan=5, pady=8)

        cols = ("net","maint","rent","elec","abd","you","pamt","pdet","inc","date")
        tree = ttk.Treeview(self.content, columns=cols, show="headings", height=12)
        for k, t in [("date","التاريخ"),("inc","المدخول"),("pdet","تفصيل المشتريات"),("pamt","المشتريات"),("you","يوسف"),("abd","عبد الغني"),("elec","الكهرباء"),("rent","الإيجار"),("maint","الصيانة"),("net","المتبقي")]:
            tree.heading(k, text=t)
            tree.column(k, width=82, anchor="center")
        tree.pack(fill="both", expand=True)

        conn = get_db()
        for r in conn.execute("SELECT entry_date,daily_income,purchase_details,purchase_amount,youssef_out,abdulghani_out,electricity,rent,maintenance,net_remaining FROM daily_accounts ORDER BY id DESC"):
            tree.insert("", "end", values=(fmt(r[9]),fmt(r[8]),fmt(r[7]),fmt(r[6]),fmt(r[5]),fmt(r[4]),fmt(r[3]),r[2],fmt(r[1]),r[0]))
        conn.close()

    def show_treasury(self):
        self.clear_content()
        tk.Label(self.content, text="الخزنة (سندات القبض والصرف)", font=("Tahoma", 14, "bold"), bg=BG_LIGHT, fg=BG_DARK).pack(anchor="e", pady=(0, 8))

        form = tk.Frame(self.content, bg="white", bd=1, relief="solid", padx=12, pady=10)
        form.pack(fill="x", pady=(0, 10))
        vtype = tk.StringVar(value="قبض")
        vamt = tk.StringVar(value="0")
        vdesc = tk.StringVar()
        ttk.Combobox(form, textvariable=vtype, values=["قبض", "صرف"], state="readonly", width=10).pack(side="right", padx=6)
        tk.Label(form, text="المبلغ:", bg="white", font=("Tahoma", 10, "bold")).pack(side="right", padx=4)
        tk.Entry(form, textvariable=vamt, width=14, justify="center").pack(side="right", padx=6)
        tk.Label(form, text="البيان:", bg="white", font=("Tahoma", 10, "bold")).pack(side="right", padx=4)
        tk.Entry(form, textvariable=vdesc, width=32, justify="right").pack(side="right", padx=6)

        def add_t():
            try:
                a = float(vamt.get() or 0)
            except ValueError:
                return
            if a <= 0 or not vdesc.get().strip():
                messagebox.showwarning("تنبيه", "أدخل المبلغ والبيان")
                return
            conn = get_db()
            conn.execute("INSERT INTO treasury (v_date,v_type,category,amount,description) VALUES (?,?,?,?,?)",
                         (date.today().isoformat(), vtype.get(), "يدوي", a, vdesc.get().strip()))
            conn.commit()
            conn.close()
            self.show_treasury()

        tk.Button(form, text="حفظ السند", bg=TEAL, fg="white", font=("Tahoma", 10, "bold"), bd=0, padx=14, pady=5, command=add_t).pack(side="left", padx=6)

        tree = ttk.Treeview(self.content, columns=("desc","amt","type","date"), show="headings", height=14)
        for k, t, w in [("date","التاريخ",120),("type","النوع",100),("amt","المبلغ",130),("desc","البيان",360)]:
            tree.heading(k, text=t); tree.column(k, width=w, anchor="center")
        tree.pack(fill="both", expand=True)

        conn = get_db()
        for r in conn.execute("SELECT v_date,v_type,amount,description FROM treasury ORDER BY id DESC"):
            tree.insert("", "end", values=(r[3], fmt(r[2]), r[1], r[0]))
        conn.close()

    def show_sections(self):
        self.clear_content()
        tk.Label(self.content, text="سحبيات الأقسام المنفردة (عبد الغني / يوسف / الكهرباء / الإيجار / الصيانة / المشتريات)",
                 font=("Tahoma", 13, "bold"), bg=BG_LIGHT, fg=BG_DARK).pack(anchor="e", pady=(0, 8))

        form = tk.Frame(self.content, bg="white", bd=1, relief="solid", padx=12, pady=10)
        form.pack(fill="x", pady=(0, 10))
        sec = tk.StringVar(value="الكهرباء")
        amt = tk.StringVar(value="0")
        desc = tk.StringVar()
        ttk.Combobox(form, textvariable=sec, values=["عبد الغني","يوسف","الكهرباء","الإيجار","الصيانة","المشتريات"], state="readonly", width=14).pack(side="right", padx=6)
        tk.Label(form, text="المبلغ:", bg="white", font=("Tahoma", 10, "bold")).pack(side="right", padx=4)
        tk.Entry(form, textvariable=amt, width=14, justify="center").pack(side="right", padx=6)
        tk.Label(form, text="التفصيل:", bg="white", font=("Tahoma", 10, "bold")).pack(side="right", padx=4)
        tk.Entry(form, textvariable=desc, width=30, justify="right").pack(side="right", padx=6)

        def add_s():
            try:
                a = float(amt.get() or 0)
            except ValueError:
                return
            if a <= 0 or not desc.get().strip():
                messagebox.showwarning("تنبيه", "أدخل المبلغ والتفصيل")
                return
            conn = get_db()
            conn.execute("INSERT INTO section_ledger (entry_date,section_name,description,amount,notes) VALUES (?,?,?,?,?)",
                         (date.today().isoformat(), sec.get(), desc.get().strip(), a, ""))
            conn.commit()
            conn.close()
            self.show_sections()

        tk.Button(form, text="حفظ الحركة", bg=TEAL, fg="white", font=("Tahoma", 10, "bold"), bd=0, padx=14, pady=5, command=add_s).pack(side="left", padx=6)

        tree = ttk.Treeview(self.content, columns=("desc","amt","sec","date"), show="headings", height=14)
        for k, t, w in [("date","التاريخ",120),("sec","القسم",120),("amt","المبلغ",130),("desc","التفصيل",340)]:
            tree.heading(k, text=t); tree.column(k, width=w, anchor="center")
        tree.pack(fill="both", expand=True)

        conn = get_db()
        for r in conn.execute("SELECT entry_date,section_name,amount,description FROM section_ledger ORDER BY id DESC"):
            tree.insert("", "end", values=(r[3], fmt(r[2]), r[1], r[0]))
        conn.close()

    def show_backup(self):
        self.clear_content()
        tk.Label(self.content, text="النسخ الاحتياطي والاستعادة", font=("Tahoma", 15, "bold"), bg=BG_LIGHT, fg=BG_DARK).pack(anchor="e", pady=(0, 12))

        box = tk.Frame(self.content, bg="white", bd=1, relief="solid", padx=24, pady=24)
        box.pack(fill="x")

        def make_backup():
            stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
            dest = os.path.join(BACKUP_DIR, f"AlMeqdad_Backup_{stamp}.db")
            shutil.copy2(DB_PATH, dest)
            messagebox.showinfo("تم بنجاح", f"تم حفظ النسخة الاحتياطية في:
{dest}")

        def restore_backup():
            path = filedialog.askopenfilename(title="اختر ملف نسخة احتياطية", filetypes=[("SQLite DB", "*.db")])
            if not path:
                return
            shutil.copy2(path, DB_PATH)
            messagebox.showinfo("تم بنجاح", "تمت استعادة قاعدة البيانات بنجاح. سيتم تحديث الشاشة.")
            self.show_dashboard()

        tk.Button(box, text="💾  إنشاء نسخة احتياطية الآن", font=("Tahoma", 12, "bold"), bg=TEAL, fg="white", bd=0, padx=20, pady=12, command=make_backup).pack(fill="x", pady=8)
        tk.Button(box, text="♻️  استعادة نسخة احتياطية من ملف", font=("Tahoma", 12, "bold"), bg=GOLD, fg=BG_DARK, bd=0, padx=20, pady=12, command=restore_backup).pack(fill="x", pady=8)

        tk.Label(box, text=f"مجلد النسخ الاحتياطية:
{BACKUP_DIR}", font=("Tahoma", 10), fg="#4B5563", bg="white", justify="right").pack(anchor="e", pady=(14, 0))

if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = AlMeqdadApp(root)
    root.mainloop()
