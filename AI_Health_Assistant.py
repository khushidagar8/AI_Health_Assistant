
import tkinter as tk
from tkinter import messagebox, filedialog
import sqlite3
import hashlib
import datetime
import os
import textwrap

# ==========================================
# AI HEALTH ASSISTANT 3.0
# Blue and White Healthcare Management System
# ==========================================

DB_NAME = "health_assistant.db"

db = sqlite3.connect(DB_NAME)
cur = db.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS wellness (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    date TEXT,
    water INTEGER,
    sleep REAL,
    mood TEXT,
    notes TEXT
)
""")

db.commit()

current_user = None
root = tk.Tk()
root.title("AI Health Assistant 3.0")
root.geometry("1100x720")
root.minsize(900, 600)
root.configure(bg="#eaf3ff")

BLUE = "#075985"
DARK_BLUE = "#063b61"
LIGHT_BLUE = "#eaf3ff"
WHITE = "#ffffff"
TEXT = "#243b53"


def password_hash(password):
    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


def clear_screen():
    for widget in root.winfo_children():
        widget.destroy()


def make_label(parent, text, size=12, color=TEXT,
               bold=False, bg=WHITE):
    return tk.Label(
        parent,
        text=text,
        font=("Arial", size,
              "bold" if bold else "normal"),
        fg=color,
        bg=bg
    )


# ==========================================
# LOGIN AND REGISTRATION
# ==========================================

def show_login():
    clear_screen()

    panel = tk.Frame(root, bg=WHITE, padx=45, pady=35)
    panel.place(relx=0.5, rely=0.5, anchor="center")

    make_label(
        panel, "AI HEALTH ASSISTANT",
        23, BLUE, True
    ).pack(pady=10)

    make_label(
        panel, "Your Personal Wellness Companion",
        11
    ).pack(pady=5)

    make_label(panel, "Username", 11).pack(pady=(20, 5))
    username = tk.Entry(panel, font=("Arial", 13), width=30)
    username.pack()

    make_label(panel, "Password", 11).pack(pady=(15, 5))
    password = tk.Entry(
        panel, font=("Arial", 13),
        width=30, show="*"
    )
    password.pack()

    def login():
        global current_user

        u = username.get().strip()
        p = password.get()

        if not u or not p:
            messagebox.showwarning(
                "Missing information",
                "Enter username and password."
            )
            return

        cur.execute(
            "SELECT username FROM users "
            "WHERE username=? AND password=?",
            (u, password_hash(p))
        )

        result = cur.fetchone()

        if result:
            current_user = result[0]
            show_dashboard()
        else:
            messagebox.showerror(
                "Login failed",
                "Incorrect username or password."
            )

    def register():
        u = username.get().strip()
        p = password.get()

        if len(u) < 3 or len(p) < 6:
            messagebox.showwarning(
                "Registration",
                "Username must have 3 characters "
                "and password at least 6 characters."
            )
            return

        try:
            cur.execute(
                "INSERT INTO users (username, password) "
                "VALUES (?, ?)",
                (u, password_hash(p))
            )
            db.commit()

            messagebox.showinfo(
                "Success",
                "Account created. You can now log in."
            )

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Error", "Username already exists."
            )

    tk.Button(
        panel, text="LOGIN", command=login,
        bg=BLUE, fg=WHITE, width=25,
        font=("Arial", 11, "bold"), pady=8
    ).pack(pady=(25, 8))

    tk.Button(
        panel, text="CREATE ACCOUNT",
        command=register,
        bg="#dbeafe", fg=BLUE, width=25,
        font=("Arial", 10, "bold"), pady=8
    ).pack()

    make_label(
        panel, "Educational wellness application",
        9, "#64748b"
    ).pack(pady=20)


# ==========================================
# MAIN DASHBOARD
# ==========================================

def show_dashboard():
    clear_screen()

    sidebar = tk.Frame(root, bg=DARK_BLUE, width=235)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    main = tk.Frame(root, bg=LIGHT_BLUE)
    main.pack(side="right", expand=True, fill="both")

    make_label(
        sidebar, "HEALTH AI", 23, WHITE, True, DARK_BLUE
    ).pack(pady=(30, 5))

    make_label(
        sidebar, "VERSION 3.0", 10, "#bfdbfe",
        False, DARK_BLUE
    ).pack(pady=(0, 30))

    def nav_button(name, function):
        tk.Button(
            sidebar, text=name,
            command=function,
            font=("Arial", 11, "bold"),
            bg="#0c4a6e", fg=WHITE,
            activebackground="#0369a1",
            activeforeground=WHITE,
            relief="flat", pady=13,
            cursor="hand2"
        ).pack(fill="x", padx=15, pady=5)

    def clear_main():
        for w in main.winfo_children():
            w.destroy()

    def heading(title, subtitle=""):
        make_label(
            main, title, 23, BLUE, True, LIGHT_BLUE
        ).pack(anchor="w", padx=30, pady=(25, 5))

        if subtitle:
            make_label(
                main, subtitle, 10, "#64748b",
                False, LIGHT_BLUE
            ).pack(anchor="w", padx=30, pady=(0, 15))

    # --------------------------------------
    # DASHBOARD HOME
    # --------------------------------------

    def home():
        clear_main()

        heading(
            "Welcome, " + current_user,
            "Your personal wellness overview"
        )

        today = datetime.date.today().isoformat()

        cur.execute(
            "SELECT water, sleep, mood FROM wellness "
            "WHERE username=? AND date=?",
            (current_user, today)
        )

        record = cur.fetchone()

        water = record[0] if record else 0
        sleep = record[1] if record else 0
        mood = record[2] if record else "Not recorded"

        cards = tk.Frame(main, bg=LIGHT_BLUE)
        cards.pack(fill="x", padx=20, pady=20)

        values = [
            ("Today's Water Entries", str(water)),
            ("Sleep Hours Recorded", str(sleep)),
            ("Today's Mood", str(mood))
        ]

        for title, value in values:
            card = tk.Frame(
                cards, bg=WHITE, padx=15, pady=20
            )
            card.pack(
                side="left", expand=True,
                fill="both", padx=8
            )

            make_label(
                card, title, 10, "#64748b",
                False
            ).pack()

            make_label(
                card, value, 19, BLUE, True
            ).pack(pady=10)

        panel = tk.Frame(main, bg=WHITE, padx=25, pady=20)
        panel.pack(fill="x", padx=28, pady=10)

        make_label(
            panel, "Your Wellness Dashboard",
            15, BLUE, True
        ).pack(anchor="w")

        make_label(
            panel,
            "Record your daily habits and review "
            "your wellness history.",
            11
        ).pack(anchor="w", pady=12)

        make_label(
            main,
            "Remember: This application provides "
            "general educational information only.",
            10, "#64748b", False, LIGHT_BLUE
        ).pack(pady=15)

    # --------------------------------------
    # DAILY WELLNESS TRACKER
    # --------------------------------------

    def tracker():
        clear_main()
        heading("Daily Wellness Tracker",
                "Record your daily wellness information")

        form = tk.Frame(main, bg=WHITE, padx=25, pady=20)
        form.pack(fill="x", padx=30, pady=10)

        make_label(form, "Water entries today", 11).pack(anchor="w")
        water = tk.Entry(form, font=("Arial", 12))
        water.pack(fill="x", pady=7)

        make_label(form, "Sleep hours", 11).pack(anchor="w")
        sleep = tk.Entry(form, font=("Arial", 12))
        sleep.pack(fill="x", pady=7)

        make_label(form, "How are you feeling?", 11).pack(anchor="w")
        mood = tk.StringVar(value="Good")

        ttk.Combobox(
            form, textvariable=mood,
            values=["Happy", "Good", "Okay",
                    "Tired", "Stressed"],
            state="readonly"
        ).pack(fill="x", pady=7)

        make_label(form, "Optional notes", 11).pack(anchor="w")
        notes = tk.Entry(form, font=("Arial", 12))
        notes.pack(fill="x", pady=7)

        def save():
            try:
                w = int(water.get())
                s = float(sleep.get())

                if w < 0 or w > 100 or s < 0 or s > 24:
                    raise ValueError

                today = datetime.date.today().isoformat()

                cur.execute(
                    "INSERT INTO wellness "
                    "(username, date, water, sleep, mood, notes) "
                    "VALUES (?, ?, ?, ?, ?, ?)",
                    (current_user, today, w, s,
                     mood.get(), notes.get())
                )
                db.commit()

                messagebox.showinfo(
                    "Saved", "Wellness record saved successfully."
                )
                home()

            except ValueError:
                messagebox.showerror(
                    "Invalid input",
                    "Enter valid non-negative numbers."
                )

        tk.Button(
            form, text="SAVE WELLNESS RECORD",
            command=save, bg=BLUE, fg=WHITE,
            font=("Arial", 11, "bold"), pady=10
        ).pack(fill="x", pady=15)

    # --------------------------------------
    # BMI INFORMATION
    # --------------------------------------

    def bmi_page():
        clear_main()
        heading(
            "Body Measurement Information",
            "Educational information only"
        )

        panel = tk.Frame(main, bg=WHITE, padx=25, pady=25)
        panel.pack(fill="x", padx=30, pady=15)

        make_label(
            panel,
            "BMI is a screening measurement, not a diagnosis.",
            13, BLUE, True
        ).pack(anchor="w")

        make_label(
            panel,
            "For children and teenagers, BMI must be "
            "interpreted using age- and sex-specific "
            "growth charts by a qualified healthcare "
            "professional. Adult BMI categories should "
            "not be used for teenagers.",
            11
        ).pack(anchor="w", pady=15)

        make_label(
            panel,
            "If you have concerns about growth, nutrition "
            "or health, speak with a healthcare professional.",
            11
        ).pack(anchor="w")

    # --------------------------------------
    # WELLNESS TIPS
    # --------------------------------------

    def tips_page():
        clear_main()
        heading("Wellness Tips", "Small habits for everyday well-being")

        tips = [
            "Drink water regularly throughout the day.",
            "Keep a consistent sleep routine.",
            "Eat a variety of balanced foods.",
            "Take breaks while studying or using screens.",
            "Enjoy activities that help you relax.",
            "Stay connected with friends and family.",
            "Ask a healthcare professional when you need advice."
        ]

        for tip in tips:
            box = tk.Frame(main, bg=WHITE, padx=18, pady=12)
            box.pack(fill="x", padx=30, pady=5)

            make_label(box, "• " + tip, 11).pack(anchor="w")

    # --------------------------------------
    # RULE-BASED HEALTH CHATBOT
    # --------------------------------------

    def chatbot():
        clear_main()
        heading("AI Health Assistant",
                "General health information chatbot")

        chat = tk.Text(
            main, height=15, font=("Arial", 11),
            wrap="word", bg=WHITE
        )
        chat.pack(fill="both", expand=True, padx=30, pady=10)

        chat.insert(
            tk.END,
            "Assistant: Hello! Ask me about sleep, "
            "hydration, stress or healthy habits.\n\n"
        )

        entry = tk.Entry(main, font=("Arial", 12))
        entry.pack(fill="x", padx=30, pady=8)

        def send():
            question = entry.get().strip().lower()

            if not question:
                return

            if any(word in question for word in
                   ["emergency", "can't breathe",
                    "chest pain", "unconscious"]):
                answer = (
                    "This may require urgent medical attention. "
                    "Contact local emergency services immediately "
                    "or ask someone nearby for help."
                )

            elif "sleep" in question:
                answer = (
                    "A regular sleep schedule and a relaxing "
                    "bedtime routine can support good sleep."
                )

            elif "water" in question:
                answer = (
                    "Drink water regularly. Individual needs "
                    "vary with activity, weather and health."
                )

            elif "stress" in question:
                answer = (
                    "Consider taking a break, doing a calming "
                    "activity and speaking with someone you trust."
                )

            elif "food" in question or "diet" in question:
                answer = (
                    "A variety of foods can support well-being. "
                    "Avoid restrictive diets and seek qualified "
                    "nutrition advice for personal needs."
                )

            elif "fever" in question:
                answer = (
                    "Fever has many possible causes. A healthcare "
                    "professional can advise you about symptoms "
                    "and appropriate care."
                )

            elif "headache" in question:
                answer = (
                    "Headaches can have different causes. Seek "
                    "medical advice if severe, persistent or "
                    "accompanied by concerning symptoms."
                )

            elif "hello" in question or "hi" in question:
                answer = "Hello! How can I help with general wellness information?"

            else:
                answer = (
                    "I can discuss general wellness topics such "
                    "as sleep, hydration, stress and healthy habits. "
                    "For personal medical concerns, consult a "
                    "qualified healthcare professional."
                )

            chat.insert(tk.END, "You: " + question + "\n")
            chat.insert(tk.END, "Assistant: " + answer + "\n\n")
            chat.see(tk.END)
            entry.delete(0, tk.END)

        tk.Button(
            main, text="SEND MESSAGE",
            command=send, bg=BLUE, fg=WHITE,
            font=("Arial", 10, "bold"), pady=8
        ).pack(pady=10)

        entry.bind("<Return>", lambda event: send())

    # --------------------------------------
    # ANALYTICS CHART
    # --------------------------------------

    def analytics():
        clear_main()
        heading("Wellness Analytics",
                "Your recorded sleep hours")

        cur.execute(
            "SELECT date, AVG(sleep) FROM wellness "
            "WHERE username=? GROUP BY date "
            "ORDER BY date DESC LIMIT 7",
            (current_user,)
        )

        records = list(reversed(cur.fetchall()))

        if not records:
            make_label(
                main, "No wellness records available yet.",
                12, TEXT, False, LIGHT_BLUE
            ).pack(pady=30)
            return

        canvas = tk.Canvas(
            main, bg=WHITE, height=370,
            highlightthickness=0
        )
        canvas.pack(fill="x", padx=30, pady=20)

        canvas.create_text(
            35, 25, text="Sleep hours by date",
            anchor="w", fill=BLUE,
            font=("Arial", 13, "bold")
        )

        max_sleep = max(float(r[1]) for r in records)
        scale = max(max_sleep, 1)

        width = 620
        bar_width = min(45, 400 // len(records))
        spacing = 65

        for i, (date, hours) in enumerate(records):
            x = 65 + i * spacing
            bar_height = float(hours) / scale * 220

            canvas.create_rectangle(
                x, 315 - bar_height,
                x + bar_width, 315,
                fill="#0284c7", outline=""
            )

            canvas.create_text(
                x + bar_width / 2,
                305 - bar_height,
                text=str(round(hours, 1)),
                fill=TEXT
            )

            canvas.create_text(
                x + bar_width / 2, 335,
                text=date[5:],
                fill=TEXT
            )

    # --------------------------------------
    # ACTIVITY HISTORY
    # --------------------------------------

    def history_page():
        clear_main()
        heading("Activity History",
                "Your saved wellness records")

        box = tk.Text(
            main, height=20,
            font=("Arial", 10), bg=WHITE,
            wrap="word"
        )
        box.pack(fill="both", expand=True, padx=30, pady=15)

        cur.execute(
            "SELECT date, water, sleep, mood, notes "
            "FROM wellness WHERE username=? ORDER BY id DESC",
            (current_user,)
        )

        records = cur.fetchall()

        if not records:
            box.insert(tk.END, "No records found.")
        else:
            for r in records:
                box.insert(
                    tk.END,
                    f"Date: {r[0]}\n"
                    f"Water entries: {r[1]}\n"
                    f"Sleep hours: {r[2]}\n"
                    f"Mood: {r[3]}\n"
                    f"Notes: {r[4]}\n"
                    + "-" * 40 + "\n"
                )

        box.config(state="disabled")

    # --------------------------------------
    # PDF REPORT GENERATOR
    # --------------------------------------

    def pdf_report():
        cur.execute(
            "SELECT date, water, sleep, mood, notes "
            "FROM wellness WHERE username=? ORDER BY id DESC",
            (current_user,)
        )
        records = cur.fetchall()

        if not records:
            messagebox.showwarning(
                "No data", "Save a wellness record first."
            )
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile="My_Wellness_Report.pdf"
        )

        if not path:
            return

        lines = [
            "AI HEALTH ASSISTANT",
            "PERSONAL WELLNESS REPORT",
            "Username: " + current_user,
            "Generated: " + datetime.datetime.now().strftime(
                "%Y-%m-%d %H:%M"
            ),
            "",
            "WELLNESS RECORDS",
            ""
        ]

        for r in records:
            lines.extend([
                "Date: " + str(r[0]),
                "Water entries: " + str(r[1]),
                "Sleep hours: " + str(r[2]),
                "Mood: " + str(r[3]),
                "Notes: " + str(r[4]),
                ""
            ])

        lines.extend([
            "This report is for personal educational use.",
            "It is not a medical diagnosis or treatment plan."
        ])

        def pdf_escape(value):
            return (
                str(value)
                .encode("latin-1", "replace")
                .decode("latin-1")
                .replace("\\", "\\\\")
                .replace("(", "\\(")
                .replace(")", "\\)")
            )

        wrapped = []
        for line in lines:
            wrapped.extend(textwrap.wrap(line, 82) or [""])

        pages = [
            wrapped[i:i + 48]
            for i in range(0, len(wrapped), 48)
        ]

        objects = {}

        objects[1] = (
            b"<< /Type /Catalog /Pages 2 0 R >>"
        )

        page_ids = []
        next_id = 3

        for page_lines in pages:
            page_id = next_id
            content_id = next_id + 1
            page_ids.append(page_id)

            stream = "BT\n/F1 11 Tf\n50 790 Td\n"

            for line in page_lines:
                stream += "(" + pdf_escape(line) + ") Tj\n"
                stream += "0 -15 Td\n"

            stream += "ET"

            stream_bytes = stream.encode("latin-1")

            objects[page_id] = (
                f"<< /Type /Page /Parent 2 0 R "
                f"/MediaBox [0 0 595 842] "
                f"/Resources << /Font << /F1 4 0 R >> >> "
                f"/Contents {content_id} 0 R >>"
            ).encode("ascii")

            objects[content_id] = (
                f"<< /Length {len(stream_bytes)} >>\n"
                "stream\n"
            ).encode("ascii") + stream_bytes + b"\nendstream"

            next_id += 2

        kids = " ".join(
            str(pid) + " 0 R" for pid in page_ids
        )

        objects[2] = (
            f"<< /Type /Pages /Kids [{kids}] "
            f"/Count {len(page_ids)} >>"
        ).encode("ascii")

        objects[4] = (
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
        )

        # Object 4 is reserved for the font.
        # Page objects begin at object 3; use the font object
        # after all page and content objects.
        font_id = next_id
        objects[font_id] = (
            b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
        )

        # Update each page to use the final font object.
        for pid in page_ids:
            page = objects[pid].decode("ascii")
            page = page.replace("/F1 4 0 R",
                                "/F1 " + str(font_id) + " 0 R")
            objects[pid] = page.encode("ascii")

        max_id = max(objects)
        pdf = bytearray(b"%PDF-1.4\n")
        offsets = [0] * (max_id + 1)

        for obj_id in range(1, max_id + 1):
            offsets[obj_id] = len(pdf)
            pdf.extend(
                f"{obj_id} 0 obj\n".encode("ascii")
            )
            pdf.extend(objects[obj_id])
            pdf.extend(b"\nendobj\n")

        xref = len(pdf)
        pdf.extend(
            f"xref\n0 {max_id + 1}\n".encode("ascii")
        )
        pdf.extend(b"0000000000 65535 f \n")

        for obj_id in range(1, max_id + 1):
            pdf.extend(
                f"{offsets[obj_id]:010d} 00000 n \n".encode("ascii")
            )

        pdf.extend(
            f"trailer\n<< /Size {max_id + 1} /Root 1 0 R >>\n"
            f"startxref\n{xref}\n%%EOF".encode("ascii")
        )

        with open(path, "wb") as file:
            file.write(pdf)

        messagebox.showinfo(
            "Report generated",
            "Your PDF report has been saved successfully."
        )

    # --------------------------------------
    # SIDEBAR MENU
    # --------------------------------------

    nav_button("Dashboard", home)
    nav_button("Wellness Tracker", tracker)
    nav_button("BMI Information", bmi_page)
    nav_button("AI Chatbot", chatbot)
    nav_button("Wellness Tips", tips_page)
    nav_button("Analytics", analytics)
    nav_button("Activity History", history_page)
    nav_button("Export PDF Report", pdf_report)

    def logout():
        global current_user
        current_user = None
        show_login()

    nav_button("Logout", logout)

    home()


# START APPLICATION

show_login()

root.mainloop()

db.close()
