# -*- coding: utf-8 -*-
"""
AL-Meqdad ADVERTISING - نظام المقداد المحاسبي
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
        CREATE TABLE IF NOT EXISTS invoices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            inv_no TEXT,
            date_str TEXT,
            customer TEXT,
            phone TEXT,
            ptype TEXT,
            width REAL DEFAULT 0,
            height REAL DEFAULT 0,
            area REAL DEFAULT 0,
            qty REAL DEFAULT 1,
            price REAL DEFAULT 0,
            total REAL DEFAULT 0,
            paid REAL DEFAULT 0,
            remaining REAL DEFAULT 0,
            notes TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date_str TEXT,
            category TEXT,
            title TEXT,
            amount REAL DEFAULT 0,
            notes TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            phone TEXT,
            address TEXT,
            balance REAL DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()


def fmt(val):
    try:
        return f"{float(val):,.2f}"
    except Exception:
        return "0.00"


def auto_backup():
    try:
        if os.path.exists(DB_PATH):
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            dst = os.path.join(BACKUP_DIR, f"backup_{ts}.db")
            shutil.copy2(DB_PATH, dst)
    except Exception:
        pass


class AlMeqdadApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("نظام المقداد المحاسبي | AL-Meqdad ADVERTISING")
        self.geometry("1180x720")
        self.minsize(980, 620)
        self.configure(bg=BG_LIGHT)

        init_db()
        auto_backup()

        self.build_layout()
        self.show_dashboard()

    def build_layout(self):
        header = tk.Frame(self, bg=BG_DARK, height=64)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="AL-Meqdad ADVERTISING  |  نظام المقداد المحاسبي",
            font=("Tahoma", 15, "bold"),
            fg=GOLD,
            bg=BG_DARK,
        ).pack(side="right", padx=20)

        tk.Label(
            header,
            text="صنعاء - شارع الزراعة - أمام الكلية الوطنية للعلوم الصحية",
            font=("Tahoma", 9),
            fg=TEXT_WHITE,
            bg=BG_DARK,
        ).pack(side="left", padx=20)

        body = tk.Frame(self, bg=BG_LIGHT)
        body.pack(fill="both", expand=True)

        sidebar = tk.Frame(body, bg=BG_PANEL, width=210)
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)

        nav_items = [
            ("لوحة التحكم", self.show_dashboard),
            ("فواتير وديون العملاء", self.show_invoices),
            ("المصروفات والسحبيات", self.show_expenses),
            ("العملاء والأرصدة", self.show_customers),
            ("نسخ احتياطي واستعادة", self.show_backup),
        ]

        for text, cmd in nav_items:
            btn = tk.Button(
                sidebar,
                text=text,
                command=cmd,
                font=("Tahoma", 11, "bold"),
                fg=TEXT_WHITE,
                bg=BG_PANEL,
                activebackground=TEAL,
                activeforeground=TEXT_WHITE,
                relief="flat",
                anchor="e",
                padx=18,
                pady=12,
                cursor="hand2",
            )
            btn.pack(fill="x", pady=2)

        tk.Label(
            sidebar,
            text="تواصل:\n774255220\n773540010\n01298347",
            font=("Tahoma", 9),
            fg=GOLD,
            bg=BG_PANEL,
            justify="center",
        ).pack(side="bottom", pady=16)

        self.content = tk.Frame(body, bg=BG_LIGHT, padx=18, pady=16)
        self.content.pack(side="left", fill="both", expand=True)

    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def show_dashboard(self):
        self.clear_content()
        tk.Label(
            self.content,
            text="ملخص اليوم والنظام",
            font=("Tahoma", 16, "bold"),
            fg=TEXT_DARK,
            bg=BG_LIGHT,
        ).pack(anchor="e", pady=(0, 12))

        today = date.today().isoformat()
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()

        cur.execute("SELECT COALESCE(SUM(total), 0), COALESCE(SUM(paid), 0), COALESCE(SUM(remaining), 0) FROM invoices")
        inv_total, inv_paid, inv_rem = cur.fetchone()

        cur.execute("SELECT COALESCE(SUM(total), 0) FROM invoices WHERE date_str = ?", (today,))
        d_sales = cur.fetchone()[0]

        cur.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses")
        d_exp = cur.fetchone()[0]

        conn.close()

        cards_frame = tk.Frame(self.content, bg=BG_LIGHT)
        cards_frame.pack(fill="x", pady=6)

        kpis = [
            ("مبيعات اليوم (فواتير)", fmt(d_sales), TEAL),
            ("إجمالي المبيعات (فواتير)", fmt(inv_total), BG_DARK),
            ("إجمالي المصروفات والسحبيات", fmt(d_exp), RED),
            ("ديون العملاء (المتبقي)", fmt(inv_rem), GOLD),
        ]

        for lbl, val, clr in kpis:
            box = tk.Frame(cards_frame, bg="white", bd=1, relief="solid", padx=14, pady=16)
            box.pack(side="right", expand=True, fill="x", padx=6)
            tk.Label(box, text=lbl, font=("Tahoma", 10, "bold"), fg=TEXT_DARK, bg="white").pack(anchor="e")
            tk.Label(box, text=val, font=("Tahoma", 16, "bold"), fg=clr, bg="white").pack(anchor="e", pady=(6, 0))

        info = tk.Frame(self.content, bg="white", bd=1, relief="solid", padx=16, pady=14)
        info.pack(fill="x", pady=16)

        tk.Label(
            info,
            text="مسار قاعدة البيانات التلقائي (دائم ولا يُحذف عند التحديث):\n" + DB_PATH,
            font=("Tahoma", 10),
            fg=TEXT_DARK,
            bg="white",
            justify="right",
        ).pack(anchor="e")

        tk.Label(
            info,
            text="مجلد النسخ الاحتياطية التلقائي:\n" + BACKUP_DIR,
            font=("Tahoma", 10),
            fg=TEAL,
            bg="white",
            justify="right",
        ).pack(anchor="e", pady=(8, 0))

    def show_invoices(self):
        self.clear_content()
        tk.Label(
            self.content,
            text="فواتير وديون العملاء",
            font=("Tahoma", 16, "bold"),
            fg=TEXT_DARK,
            bg=BG_LIGHT,
        ).pack(anchor="e", pady=(0, 8))

        form = tk.Frame(self.content, bg="white", bd=1, relief="solid", padx=12, pady=10)
        form.pack(fill="x", pady=(0, 10))

        fields = {}
        labels = [
            ("cust", "اسم العميل"),
            ("phone", "رقم الهاتف"),
            ("ptype", "النوع (بنر/فلكس/ورقي)"),
            ("width", "العرض (م)"),
            ("height", "الطول (م)"),
            ("qty", "العدد"),
            ("price", "السعر"),
            ("paid", "المدفوع"),
        ]

        for i, (k, l) in enumerate(labels):
            col = i % 4
            row = (i // 4) * 2
            tk.Label(form, text=l, font=("Tahoma", 9, "bold"), bg="white", fg=TEXT_DARK).grid(
                row=row, column=3 - col, sticky="e", padx=8, pady=(4, 0)
            )
            e = tk.Entry(form, font=("Tahoma", 10), justify="right", width=18)
            if k in ("width", "height"):
                e.insert(0, "1")
            elif k == "qty":
                e.insert(0, "1")
            elif k in ("price", "paid"):
                e.insert(0, "0")
            e.grid(row=row + 1, column=3 - col, padx=8, pady=(0, 6))
            fields[k] = e

        def save_invoice():
            cust = fields["cust"].get().strip()
            if not cust:
                messagebox.showwarning("تنبيه", "الرجاء إدخال اسم العميل")
                return
            try:
                w = float(fields["width"].get() or 0)
                h = float(fields["height"].get() or 0)
                q = float(fields["qty"].get() or 1)
                p = float(fields["price"].get() or 0)
                paid = float(fields["paid"].get() or 0)
            except ValueError:
                messagebox.showerror("خطأ", "تأكد من إدخال أرقام صحيحة في العرض والطول والعدد والسعر والمدفوع")
                return

            area = w * h if (w > 0 and h > 0) else 1
            total = area * q * p
            rem = total - paid
            inv_no = "INV-" + datetime.now().strftime("%Y%m%d%H%M%S")
            today = date.today().isoformat()

            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO invoices (inv_no, date_str, customer, phone, ptype, width, height, area, qty, price, total, paid, remaining, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    inv_no,
                    today,
                    cust,
                    fields["phone"].get().strip(),
                    fields["ptype"].get().strip(),
                    w,
                    h,
                    area,
                    q,
                    p,
                    total,
                    paid,
                    rem,
                    "",
                ),
            )
            conn.commit()
            conn.close()
            messagebox.showinfo("تم", f"تم حفظ الفاتورة بنجاح\nالإجمالي: {fmt(total)}\nالمتبقي: {fmt(rem)}")
            self.show_invoices()

        tk.Button(
            form,
            text="حفظ الفاتورة",
            command=save_invoice,
            font=("Tahoma", 10, "bold"),
            bg=TEAL,
            fg=TEXT_WHITE,
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2",
        ).grid(row=4, column=0, columnspan=4, pady=(6, 2))

        cols = ("rem", "paid", "total", "qty", "ptype", "customer", "date_str", "inv_no")
        headers = {
            "rem": "المتبقي",
            "paid": "المدفوع",
            "total": "الإجمالي",
            "qty": "العدد",
            "ptype": "النوع",
            "customer": "العميل",
            "date_str": "التاريخ",
            "inv_no": "رقم الفاتورة",
        }
        tree = ttk.Treeview(self.content, columns=cols, show="headings", height=12)
        for c in cols:
            tree.heading(c, text=headers[c])
            tree.column(c, width=105, anchor="center")
        tree.pack(fill="both", expand=True)

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT remaining, paid, total, qty, ptype, customer, date_str, inv_no FROM invoices ORDER BY id DESC")
        for r in cur.fetchall():
            tree.insert("", "end", values=r)
        conn.close()

    def show_expenses(self):
        self.clear_content()
        tk.Label(
            self.content,
            text="المصروفات والسحبيات",
            font=("Tahoma", 16, "bold"),
            fg=TEXT_DARK,
            bg=BG_LIGHT,
        ).pack(anchor="e", pady=(0, 8))

        form = tk.Frame(self.content, bg="white", bd=1, relief="solid", padx=12, pady=10)
        form.pack(fill="x", pady=(0, 10))

        tk.Label(form, text="البند / الوصف", font=("Tahoma", 9, "bold"), bg="white").grid(row=0, column=2, sticky="e", padx=8)
        e_title = tk.Entry(form, font=("Tahoma", 10), justify="right", width=26)
        e_title.grid(row=1, column=2, padx=8, pady=4)

        tk.Label(form, text="التصنيف", font=("Tahoma", 9, "bold"), bg="white").grid(row=0, column=1, sticky="e", padx=8)
        e_cat = tk.Entry(form, font=("Tahoma", 10), justify="right", width=18)
        e_cat.insert(0, "مصروف عام")
        e_cat.grid(row=1, column=1, padx=8, pady=4)

        tk.Label(form, text="المبلغ", font=("Tahoma", 9, "bold"), bg="white").grid(row=0, column=0, sticky="e", padx=8)
        e_amt = tk.Entry(form, font=("Tahoma", 10), justify="right", width=16)
        e_amt.insert(0, "0")
        e_amt.grid(row=1, column=0, padx=8, pady=4)

        def save_exp():
            title = e_title.get().strip()
            if not title:
                messagebox.showwarning("تنبيه", "أدخل وصف المصروف")
                return
            try:
                amt = float(e_amt.get() or 0)
            except ValueError:
                messagebox.showerror("خطأ", "أدخل مبلغاً صحيحاً")
                return
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO expenses (date_str, category, title, amount, notes) VALUES (?, ?, ?, ?, ?)",
                (date.today().isoformat(), e_cat.get().strip(), title, amt, ""),
            )
            conn.commit()
            conn.close()
            self.show_expenses()

        tk.Button(
            form,
            text="إضافة مصروف",
            command=save_exp,
            font=("Tahoma", 10, "bold"),
            bg=RED,
            fg=TEXT_WHITE,
            relief="flat",
            padx=16,
            pady=6,
            cursor="hand2",
        ).grid(row=2, column=0, columnspan=3, pady=(6, 2))

        cols = ("amount", "title", "category", "date_str")
        headers = {"amount": "المبلغ", "title": "الوصف", "category": "التصنيف", "date_str": "التاريخ"}
        tree = ttk.Treeview(self.content, columns=cols, show="headings", height=12)
        for c in cols:
            tree.heading(c, text=headers[c])
            tree.column(c, width=160, anchor="center")
        tree.pack(fill="both", expand=True)

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT amount, title, category, date_str FROM expenses ORDER BY id DESC")
        for r in cur.fetchall():
            tree.insert("", "end", values=r)
        conn.close()

    def show_customers(self):
        self.clear_content()
        tk.Label(
            self.content,
            text="العملاء وأرصدة الديون",
            font=("Tahoma", 16, "bold"),
            fg=TEXT_DARK,
            bg=BG_LIGHT,
        ).pack(anchor="e", pady=(0, 8))

        cols = ("rem", "paid", "total", "customer")
        headers = {"rem": "إجمالي المتبقي (دين)", "paid": "إجمالي المدفوع", "total": "إجمالي الفواتير", "customer": "اسم العميل"}
        tree = ttk.Treeview(self.content, columns=cols, show="headings", height=16)
        for c in cols:
            tree.heading(c, text=headers[c])
            tree.column(c, width=180, anchor="center")
        tree.pack(fill="both", expand=True)

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute(
            """
            SELECT SUM(remaining), SUM(paid), SUM(total), customer
            FROM invoices
            GROUP BY customer
            ORDER BY SUM(remaining) DESC
            """
        )
        for r in cur.fetchall():
            tree.insert("", "end", values=(fmt(r[0]), fmt(r[1]), fmt(r[2]), r[3]))
        conn.close()

    def show_backup(self):
        self.clear_content()
        tk.Label(
            self.content,
            text="النسخ الاحتياطي واستعادة البيانات",
            font=("Tahoma", 16, "bold"),
            fg=TEXT_DARK,
            bg=BG_LIGHT,
        ).pack(anchor="e", pady=(0, 12))

        box = tk.Frame(self.content, bg="white", bd=1, relief="solid", padx=20, pady=20)
        box.pack(fill="x")

        def do_backup():
            dst = filedialog.asksaveasfilename(
                defaultextension=".db",
                filetypes=[("SQLite DB", "*.db")],
                initialfile="almeqdad_backup.db",
            )
            if dst:
                shutil.copy2(DB_PATH, dst)
                messagebox.showinfo("تم", "تم حفظ النسخة الاحتياطية بنجاح")

        def do_restore():
            src = filedialog.askopenfilename(filetypes=[("SQLite DB", "*.db")])
            if src:
                shutil.copy2(src, DB_PATH)
                messagebox.showinfo("تم", "تمت استعادة البيانات بنجاح، يُفضل إعادة تشغيل البرنامج")

        tk.Button(
            box,
            text="حفظ نسخة احتياطية الآن",
            command=do_backup,
            font=("Tahoma", 11, "bold"),
            bg=GREEN,
            fg=TEXT_WHITE,
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
        ).pack(side="right", padx=10)

        tk.Button(
            box,
            text="استعادة نسخة احتياطية",
            command=do_restore,
            font=("Tahoma", 11, "bold"),
            bg=GOLD,
            fg=BG_DARK,
            relief="flat",
            padx=20,
            pady=10,
            cursor="hand2",
        ).pack(side="right", padx=10)


if __name__ == "__main__":
    app = AlMeqdadApp()
    app.mainloop()
