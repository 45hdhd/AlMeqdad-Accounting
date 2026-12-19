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
        # الشريط العلوي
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

        # الهيكل الرئيسي
        body = tk.Frame(self, bg=BG_LIGHT)
        body.pack(fill="both", expand=True)

        # القائمة الجانبية اليمنى
        sidebar = tk.Frame(body, bg=BG_PANEL, width=210)
        sidebar.pack(side="right", fill="y")
        sidebar.pack_
