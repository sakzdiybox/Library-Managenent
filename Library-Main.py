from tkinter import filedialog, messagebox
from tkinter import *
import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import re
import io
import common  # Importing functions from common.py
from PIL import Image,ImageTk
import logging
import sqlite3
import os

class UserModule:
    def __init__(self, root, text):

        self.Canvas = None
        self.root = root
        self.text = text
        self.root.title(text)

        self.loggedin=FALSE
        self.usertype=StringVar()
        self.userid=0
        self.selected_name=StringVar()
        self.selected_book=StringVar()
        self.selected_userid=0
        self.funcname=StringVar()
        self.activewindow=StringVar()
         #Bookflds
        self.aid = StringVar()
        self.aauthor = StringVar()
        self.aname = StringVar()
        self.acopies = IntVar()
        self.agenre = StringVar()
        self.aloc = StringVar()
        self.ayear = IntVar()
        self.asummary = StringVar()
        self.application_path=StringVar()
        #tablestyle
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview",background="#2d2d2d",foreground="white",fieldbackground="#2d2d2d",rowheight=25,font=("Calibri", 11))
        style.configure("Treeview.Heading",font=("Calibri", 12, "bold"),background="#00FFFF",foreground="black")
        style.configure("Vertical.TScrollbar",troughcolor="#1e1e1e",background="#6e6e6e",bordercolor="#1e1e1e",arrowcolor="white")
        style.configure("Horizontal.TScrollbar",troughcolor="#1e1e1e",background="#6e6e6e",bordercolor="#1e1e1e",arrowcolor="white")
        style.map("Treeview",background=[("selected", "#00FFFF")],foreground=[("selected", "black")])


        self.application_path = os.path.dirname(__file__)

        log_file = os.path.join(self.application_path + "\\log\\", 'my_app.log')
        logging.getLogger('matplotlib').setLevel(logging.WARNING)
        logging.getLogger("PIL").setLevel(logging.WARNING)
        logging.basicConfig(filename=log_file, level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')

        logging.info("Verifying Database")
        common.create_table()  # Ensure table is created
        logging.info("Database Verified")
        logging.info("Starting Application")

        #centering
        window_width = 450
        window_height = 100
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        x = (screen_width // 2) - (window_width // 2)
        y = (screen_height // 2) - (window_height // 2)
        root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        #validation functions
        self.vcmd_letters_num = (self.root.register(self.validate_letters_num), "%P")
        self.vcmd_letters = (self.root.register(self.validate_letters), "%P")
        self.vcmd_numbers = (self.root.register(self.validate_numbers), "%P")
        self.vcmd_email = (self.root.register(self.validate_email), "%P")

        self.create_login_window()

    #support functions
    def exit_app(self,event=None):
        self.root.destroy()

    def show_about(self):
        messagebox.showinfo("About", "SSV Library Management Software by S.Sakthicharan, Vishal Shivanath and Sarang Srinivasan")

    def validate_letters(self, text):
        #emptystring allowed
        if text == "":
            return True
        return re.match(r'^[A-Za-z ]*$', text) is not None

    def validate_letters_num(self, text):
        #empty allowed
        if text == "":
            return True
        return re.match(r'^[A-Za-z0-9_\-., ]*$', text) is not None

    def validate_numbers(self, text):
        if text.isdigit() or text == "":
            return True
        else:
            messagebox.showerror("Error", "Please enter a number.")
            return False

    def validate_email(self, text):
        pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if re.match(pattern, text) or text == "":
            return True
        else:
            return False

    def on_combobox_select(self,event):
        self.selected_name = self.username_entry.get()
        if self.selected_name in self.value_map:
            self.selected_userid = self.value_map[self.selected_name]

    def on_combobox_bselect(self, event):
        selected_name = self.return_user_id_entry.get().strip()

        if not selected_name or selected_name == "Select User":
            self.selected_userid = None
            self.display_values_bbook = ["Select Book"]
            self.return_book_id_entry['values'] = self.display_values_bbook
            self.return_book_id_entry.set("Select Book")

            if hasattr(self, 'book_id'):
                self.book_id = None
            if hasattr(self, 'image_label'):
                self.image_label.config(image='', text='No Image Loaded')
                if hasattr(self, 'book_cover_image'):
                    self.book_cover_image = None
            return

        if selected_name in self.brvalue_map:
            self.selected_userid = self.brvalue_map[selected_name]

            self.getborrowedbooklist()

            if hasattr(self, 'book_id'):
                self.book_id = None
            if hasattr(self, 'image_label'):
                self.image_label.config(image='', text='No Image Loaded')
                if hasattr(self, 'book_cover_image'):
                    self.book_cover_image = None

    def show_context_menu(self,event):
        item_id = self.treess.identify_row(event.y)
        if item_id:
            self.treess.selection_set(item_id)  # highlight row
            self.context_menu.post(event.x_root, event.y_root)  # show menu

    def stats_window(self):
        self.activewindow='stats_window'
        self.f1 = tk.Frame(self.root, bg="#0d1117",name=self.activewindow)
        self.f1.pack(fill="both", expand=True)

        try:
            conn = sqlite3.connect("Library.db")
            cur = conn.cursor()
        except Exception as e:
            tk.messagebox.showerror("DB Error", str(e))
            return

        def q(sql, params=()):
            cur.execute(sql, params)
            val = cur.fetchone()
            return val[0] if val and val[0] is not None else 0
        total_books = q("SELECT SUM(copies) FROM books_info where status=1")
        if self.usertype=='Admin':
            borrowed = q("SELECT COUNT(*) FROM transactions WHERE return_date IS NULL OR TRIM(return_date)=''")
        else:
            borrowed= q("SELECT COUNT(*) FROM transactions WHERE (return_date IS NULL OR TRIM(return_date)='') AND user_id=?", (self.userid,))

        staff = q("SELECT COUNT(*) FROM users WHERE usertype='Staff'")
        students = q("SELECT COUNT(*) FROM users WHERE usertype='Student'")

        cur.execute("SELECT genere, COUNT(*) FROM books_info where status=1 GROUP BY genere")
        genre_data = cur.fetchall()

        cur.execute("""
            SELECT b.book_title, COUNT(t.trans_id) FROM transactions t INNER JOIN books_info b ON b.book_id = t.book_id WHERE b.status = 1
            GROUP BY t.book_id ORDER BY COUNT(t.trans_id) DESC LIMIT 5 """)
        top_books = cur.fetchall()
        conn.close()
        #colours
        CARD_BG, FG, FG_SUB, BORDER, ACCENT = "#161b22", "#f0f6fc", "#8b949e", "#30363d", "#58a6ff"

        #topcards
        top_frame = tk.Frame(self.f1, bg="#0d1117");
        top_frame.pack(fill="x", padx=30, pady=(25, 15))
        if self.usertype!='Admin':
            stats = [("Total Books", total_books, "📚"), ("Books Borrowed by you", borrowed, "📖")]
        else:
            stats = [("Total Books", total_books, "📚"), ("Books Borrowed", borrowed, "📖"),
                     ("Total Students", students, "🎓"), ("Total Staff", staff, "👨‍🏫")]
        for i, (lbl, val, icon) in enumerate(stats):
            f = tk.Frame(top_frame, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
            f.pack(side="left", expand=True, fill="x", padx=(0 if i == 0 else 12, 0))
            tk.Label(f, text=val, font=("Inter", 26, "bold"), bg=CARD_BG, fg=FG).pack(anchor="w", pady=(14, 0), padx=16)
            tk.Label(f, text=f"{lbl}  {icon}", font=("Inter", 12), bg=CARD_BG, fg=FG_SUB).pack(anchor="w", padx=16,
                                                                                               pady=(6, 16))

        #middle
        mid = tk.Frame(self.f1, bg="#0d1117");
        mid.pack(fill="both", expand=True, padx=30, pady=(10, 25))

        # Left: Pie chart
        lf = tk.Frame(mid, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        lf.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(lf, text="Books by Genre", font=("Inter", 15, "bold"), bg=CARD_BG, fg=FG).pack(anchor="nw", padx=16,
                                                                                                pady=12)

        fig = Figure(figsize=(4.3, 3.6), dpi=100, facecolor=CARD_BG)
        ax = fig.add_subplot(111)
        ax.set_facecolor(CARD_BG)

        if not genre_data:
            ax.text(0.5, 0.5, "No genre data", color=FG_SUB, ha="center", va="center")
        else:
            labels = [g or "Unknown" for g, _ in genre_data]
            sizes = [c for _, c in genre_data]
            wedges, texts, autotexts = ax.pie(
                sizes, labels=labels, autopct=lambda p: f"{p:.0f}%" if p >= 5 else "",
                startangle=140, pctdistance=0.75, labeldistance=1.1,
                textprops={"color": FG, "fontsize": 8, "weight": "bold"},
                wedgeprops={'edgecolor': CARD_BG, 'linewidth': 0.7}
            )
            for w in wedges:
                w.set_linewidth(0.7)
            ax.axis("equal")

        canvas = FigureCanvasTkAgg(fig, master=lf)
        canvas.draw();
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(10, 20))

        #top5
        rf = tk.Frame(mid, bg=CARD_BG, highlightbackground=BORDER, highlightthickness=1)
        rf.pack(side="left", fill="both", expand=True, padx=(12, 0))
        tk.Label(rf, text="Top 5 Most Borrowed", font=("Inter", 15, "bold"), bg=CARD_BG, fg=FG).pack(anchor="nw",
                                                                                                     padx=16, pady=12)

        tree_frame = tk.Frame(rf, bg="#0d1117");
        tree_frame.pack(fill="both", expand=True, padx=12, pady=(4, 12))


        tree = ttk.Treeview(tree_frame, columns=("Book", "Count"), show="headings", height=6, style="Custom.Treeview")
        tree.heading("Book", text="Book Title", anchor="w")
        tree.heading("Count", text="Times Borrowed", anchor="center")
        tree.column("Book", anchor="w", width=260)
        tree.column("Count", anchor="center", width=120)
        tree.pack(side="left", fill="both", expand=True)

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")

        for b, c in top_books or [("No data", 0)]:
            tree.insert("", "end", values=(b or "Unknown Title", c))

    #all windows
    def add_book_window(self, event=None):
        try:
            self.clear_window1()
            logging.debug('Add Book Function started')

            # Variables
            self.aid = tk.StringVar()
            self.aauthor = tk.StringVar()
            self.aname = tk.StringVar()
            self.acopies = tk.IntVar()
            self.agenre = tk.StringVar()
            self.ayear = tk.IntVar()
            self.aloc = tk.StringVar()
            self.activewindow="addbook"
            self.f1 = tk.Frame(self.root, bg="#1e1e1e", name=self.activewindow)
            self.f1.pack(fill='both', expand=True)
            tk.Label(self.f1,text="Add Books to Library 📚",font=('Bahnschrift SemiBold', 24, 'bold'),
                fg="#00FFFF",bg="#1e1e1e").pack(pady=30)

            form = tk.Frame(self.f1, bg='#2d2d2d', bd=2, relief='ridge')
            form.pack(pady=20, ipadx=20, ipady=20)

            label_style = {'font': ('Calibri', 13, 'bold'), 'bg': '#2d2d2d', 'fg': '#00FFFF'}
            entry_style = {'font': ('Calibri', 12), 'bg': '#333333', 'fg': 'white', 'insertbackground': 'white',
                           'relief': 'flat', 'width': 40}
            fields = [("Book ID :", "Will be auto Generated", None),("Title :", "", self.aname),("Author :", "", self.aauthor),
                ("Genre :", "", self.agenre),("Copies :", "", self.acopies),("Location :", "", self.aloc),("Year :", "", self.ayear)]

            for i, (text, default, var) in enumerate(fields):
                tk.Label(form, text=text, **label_style).grid(row=i, column=0, padx=20, pady=8, sticky="w")
                e = tk.Entry(form, textvariable=var, **entry_style)
                e.grid(row=i, column=1, padx=10, pady=8)
                if default:
                    e.insert(0, default)
                    e.config(state='disabled', disabledforeground='gray')

            button_frame = tk.Frame(form, bg="#2d2d2d")
            button_frame.grid(row=len(fields), columnspan=2, pady=25)

            btn_style = {'font': ('Bahnschrift', 12, 'bold'), 'width': 12, 'bd': 0, 'fg': 'black'}
            tk.Button(button_frame, text='➕ Add Book', bg='#00FFFF', command=self.add_book, **btn_style).pack(
                side="left", padx=15)
            tk.Button(button_frame, text='⬅ Back', bg='#ffcc00', command=self.rm, **btn_style).pack(side="left", padx = 15)

        except Exception as e:
            logging.error(f'An error occurred: {e}')

        logging.info('Add Book Function exited')

    def update_book_window(self, event=None):
        try:

            logging.debug("Update Book Function started")
            self.clear_window1()
            self.aid = tk.StringVar()
            self.aauthor = tk.StringVar()
            self.aname = tk.StringVar()
            self.acopies = tk.IntVar()
            self.agenre = tk.StringVar()
            self.ayear = tk.StringVar()
            self.aloc = tk.StringVar()
            self.asummary = tk.StringVar()
            self.funcname = "update_book_window"
            self.activewindow='update'
            self.f1 = tk.Frame(self.root, bg="#1e1e1e",name=self.activewindow)
            self.f1.pack(fill="both", expand=True)
            tk.Label(self.f1,text="🛠 Update Book Details",font=("Bahnschrift SemiBold", 24, "bold"),
                fg="#00FFFF",bg="#1e1e1e").pack(pady=30)

            form = tk.Frame(self.f1, bg="#2d2d2d", bd=2, relief="ridge")
            form.pack(pady=20, ipadx=20, ipady=20)
            label_style = {"font": ("Calibri", 13, "bold"), "bg": "#2d2d2d", "fg": "#00FFFF"}
            entry_style = {"font": ("Calibri", 12),"bg": "#333333","fg": "white",
                "insertbackground": "white","relief": "flat","width": 40}

            tk.Label(form, text="Book Title :", **label_style).grid(row=0, column=0, padx=15, pady=10, sticky="w")

            self.display_values_book = []
            self.value_map_book = {}
            self.getbooklist()

            self.etitle = ttk.Combobox(form, values=self.display_values_book, state="normal",
                                       textvariable=self.selected_book, width=38)
            self.etitle.grid(row=0, column=1, padx=10, pady=10)
            self.etitle.bind("<<ComboboxSelected>>", self.fill_fields)
            self.etitle.bind("<KeyRelease>", self.fill_fields)

            tk.Label(form, text="Author :", **label_style).grid(row=1, column=0, padx=15, pady=10, sticky="w")
            self.eauthor = tk.Entry(form, validate="key", validatecommand=self.vcmd_letters_num, **entry_style,
                                    textvariable=self.aauthor)
            self.eauthor.grid(row=1, column=1, padx=10, pady=10)

            tk.Label(form, text="Genre :", **label_style).grid(row=2, column=0, padx=15, pady=10, sticky="w")
            self.egenre = tk.Entry(form, validate="key", validatecommand=self.vcmd_letters_num, **entry_style,
                                   textvariable=self.agenre)
            self.egenre.grid(row=2, column=1, padx=10, pady=10)

            tk.Label(form, text="Copies :", **label_style).grid(row=3, column=0, padx=15, pady=10, sticky="w")
            self.ecopies = tk.Entry(form, validate="key", validatecommand=self.vcmd_numbers, **entry_style,
                                    textvariable=self.acopies)
            self.ecopies.grid(row=3, column=1, padx=10, pady=10)

            tk.Label(form, text="Location :", **label_style).grid(row=4, column=0, padx=15, pady=10, sticky="w")
            self.elocation = tk.Entry(form, validate="key", validatecommand=self.vcmd_letters_num, **entry_style,
                                      textvariable=self.aloc)
            self.elocation.grid(row=4, column=1, padx=10, pady=10)

            tk.Label(form, text="Year :", **label_style).grid(row=5, column=0, padx=15, pady=10, sticky="w")
            self.eyear = tk.Entry(form, validate="key", validatecommand=self.vcmd_numbers, **entry_style,
                                  textvariable=self.ayear)
            self.eyear.grid(row=5, column=1, padx=10, pady=10)

            tk.Label(form, text="Summary :", **label_style).grid(row=6, column=0, padx=15, pady=10, sticky="w")
            self.eosummary = tk.Entry(form, validate="key", validatecommand=self.vcmd_letters_num, **entry_style,
                                      textvariable=self.asummary)
            self.eosummary.grid(row=6, column=1, padx=10, pady=10)

            img_frame = tk.Frame(form, bg="#2d2d2d")
            img_frame.grid(row=0, column=2, rowspan=6, padx=50, pady=30)
            self.image_label = tk.Label(img_frame, text="No Image Loaded", fg="#aaaaaa", bg="#2d2d2d",
                                        font=("Calibri", 11))
            self.image_label.pack()

            button_frame = tk.Frame(self.f1, bg="#1e1e1e")
            button_frame.pack(pady=25)

            btn_style = {"font": ("Bahnschrift", 12, "bold"), "width": 15, "bd": 0, "fg": "black", "cursor": "hand2"}

            tk.Button(button_frame, text="💾 Update Details", bg="#00FFFF",
                      command=self.update_book, **btn_style).pack(side="left", padx=20)
            tk.Button(button_frame, text="Update Cover Page", bg="#00FF88",
                      command=self.update_and_display, **btn_style).pack(side="left", padx=20)
            tk.Button(button_frame, text="⬅ Back", bg="#ffcc00",
                      command=self.rm, **btn_style).pack(side="left", padx=20)

            if self.display_values_book:
                self.etitle.current(0)
                self.fill_fields(self)

        except Exception as e:
            logging.error(f"An error occurred in update_book_window: {e}")
            messagebox.showerror("Error", f"An error occurred: {e}")

    def staff_pwd_reset_window(self):
        try:
            self.clear_window1()
            self.activewindow = 'staffpwd'
            self.resetstfpwdframe = tk.Frame(self.root, bg="#1e1e1e", name=self.activewindow)
            self.resetstfpwdframe.pack(fill="both", expand=True)
            self.f1 = self.resetstfpwdframe

            tk.Label(self.resetstfpwdframe,text="Reset Staff Password",font=("Bahnschrift SemiBold", 24, "bold"),
                fg="#00FFFF", bg="#1e1e1e").pack(pady=30)

            form = tk.Frame(self.resetstfpwdframe, bg="#2d2d2d", bd=2, relief="ridge")
            form.pack(pady=20, ipadx=20, ipady=20)

            label_style = {"font": ("Calibri", 13, "bold"), "bg": "#2d2d2d", "fg": "#00FFFF"}
            entry_style = {"font": ("Calibri", 12),"bg": "#333333","fg": "white","insertbackground": "white",
                "relief": "flat","width": 35}

            self.username_var = tk.StringVar()
            stafflist = common.getallstaffnames()
            display_values = [username for _, username in stafflist]

            tk.Label(form, text="Username:", **label_style).grid(row=0, column=0, padx=10, pady=10)
            username_box = ttk.Combobox(form, values=display_values, state="readonly", textvariable=self.username_var)
            username_box.grid(row=0, column=1, padx=10, pady=10)
            if display_values:
                username_box.current(0)

            tk.Label(form, text="New Password:", **label_style).grid(row=1, column=0, padx=10, pady=10)
            self.new_password_entry = tk.Entry(form, show="*", **entry_style)
            self.new_password_entry.grid(row=1, column=1, padx=10, pady=10)

            btn_style = {"font": ("Bahnschrift", 12, "bold"), "width": 12, "bd": 0, "fg": "black"}
            tk.Button(form, text="✅ Submit", bg="#00FFFF",
                      command=lambda: self.submit_new_password("staff"), **btn_style).grid(row=2, column=0, pady=15)
            tk.Button(form, text="⬅ Back", bg="#ffcc00", command=self.rm, **btn_style).grid(row=2, column=1, pady=15)

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {e}")

    def student_pwd_reset_window(self):
        try:
            self.clear_window1()
            self.activewindow = 'studentpwd'

            self.resetstfpwdframe = tk.Frame(self.root, bg="#1e1e1e", name=self.activewindow)
            self.resetstfpwdframe.pack(fill="both", expand=True)
            self.f1 = self.resetstfpwdframe

            tk.Label(
                self.resetstfpwdframe,
                text="Reset Student Password 🎓",
                font=("Bahnschrift SemiBold", 24, "bold"),
                fg="#00FFFF", bg="#1e1e1e"
            ).pack(pady=30)

            form = tk.Frame(self.resetstfpwdframe, bg="#2d2d2d", bd=2, relief="ridge")
            form.pack(pady=20, ipadx=20, ipady=20)

            label_style = {"font": ("Calibri", 13, "bold"), "bg": "#2d2d2d", "fg": "#00FFFF"}
            entry_style = {
                "font": ("Calibri", 12),
                "bg": "#333333",
                "fg": "white",
                "insertbackground": "white",
                "relief": "flat",
                "width": 35
            }

            self.username_var = tk.StringVar()
            students = common.getallstudentnames()
            display_values = [username for _, username in students]

            tk.Label(form, text="Username:", **label_style).grid(row=0, column=0, padx=10, pady=10)
            username_box = ttk.Combobox(form, values=display_values, state="readonly", textvariable=self.username_var)
            username_box.grid(row=0, column=1, padx=10, pady=10)
            if display_values:
                username_box.current(0)

            tk.Label(form, text="New Password:", **label_style).grid(row=1, column=0, padx=10, pady=10)
            self.new_password_entry = tk.Entry(form, show="*", **entry_style)
            self.new_password_entry.grid(row=1, column=1, padx=10, pady=10)

            btn_style = {"font": ("Bahnschrift", 12, "bold"), "width": 12, "bd": 0, "fg": "black"}
            tk.Button(form, text="✅ Submit", bg="#00FFFF",
                      command=lambda: self.submit_new_password("student"), **btn_style).grid(row=2, column=0, pady=15)
            tk.Button(form, text="⬅ Back", bg="#ffcc00", command=self.rm, **btn_style).grid(row=2, column=1, pady=15)

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {e}")

    def open_registration_window(self):
        try:
            # Switch to registration window
            self.create_registration_window()
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while opening the registration window: {e}")
    def create_registration_window(self):
        try:
            self.clear_window()
            window_width = 450
            window_height = 200
            root.geometry(f"{window_width}x{window_height}")
            root.resizable(False, False)

            self.username_label = tk.Label(self.root, text="Username")
            self.username_label.grid(row=0, column=0)

            self.username_entry = tk.Entry(self.root)
            self.username_entry.grid(row=0, column=1)

            self.email_label = tk.Label(self.root, text="Email")
            self.email_label.grid(row=1, column=0)

            self.email_entry = tk.Entry(self.root)
            self.email_entry.grid(row=1, column=1)

            self.password_label = tk.Label(self.root, text="Password")
            self.password_label.grid(row=2, column=0)

            self.password_entry = tk.Entry(self.root, show="*")
            self.password_entry.grid(row=2, column=1)

            self.usertype_label = tk.Label(self.root, text="User Type")
            self.usertype_label.grid(row=3, column=0)

            self.usertype_entry = ttk.Combobox(self.root, values=('Student', 'Staff'), state='readonly')

            #default selected value
            self.usertype_entry.current(0)  # Selects 'Option 1' as the default
            self.usertype_entry.grid(row=3, column=1)

            self.register_button = tk.Button(self.root, text="Register", command=self.userregister)
            self.register_button.grid(row=4, column=0, padx=0, pady=1)

            self.back_button = tk.Button(self.root, text="Back to Login", command=self.create_login_window)
            self.back_button.grid(row=4, column=1, padx=0, pady=1)

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while creating the registration window: {e}")
    def create_login_window(self):
        try:
            self.clear_window()
            window_width = 450
            window_height = 100
            root.geometry(f"{window_width}x{window_height}")
            root.resizable(False, False)  # (width=False, height=False)
            self.username_label = tk.Label(self.root, text="Username" )
            self.username_label.grid(row=0, column=0)

            self.username_entry = tk.Entry(self.root)
            self.username_entry.grid(row=0, column=1)
            self.username_entry.delete(0, tk.END)
            self.username_entry.insert(0, "Admin")
            self.password_label = tk.Label(self.root, text="Password")
            self.password_label.grid(row=1, column=0)
            self.password_entry = tk.Entry(self.root, show="*")
            self.password_entry.delete(0, tk.END)
            self.password_entry.insert(0, "Admin")
            self.password_entry.grid(row=1, column=1)

            self.login_button = tk.Button(self.root, text="Login", command=self.login)
            self.login_button.grid(row=2, column=0, padx=1, pady=1)

            self.register_button = tk.Button(self.root, text="Register", command=self.open_registration_window)
            self.register_button.grid(row=2, column=1, padx=1, pady=1)

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while creating the login window: {e}")

    def _create_nav_button(self, parent, text, command, side="top"):
        btn = tk.Button(parent, text=text, command=command,bg=self.COLOR_NAV_BTN,fg=self.COLOR_NAV_TEXT,font=("Arial", 12),
                        bd=0, relief="flat",anchor="w", padx=20,pady=10)
        btn.pack(fill="x", side=side, pady=2)

        btn.bind("<Enter>", lambda e: e.widget.config(bg=self.COLOR_NAV_BTN_HOVER))
        btn.bind("<Leave>", lambda e: e.widget.config(bg=self.COLOR_NAV_BTN))
        return btn

    def dashboard_window(self):
        try:
            self.loggedin = True
            self.clear_window()
            self.root.title('Library Management System')

            self.root.attributes('-fullscreen', True)

            self.COLOR_TOP_BAR = "#091138"
            self.COLOR_NAV_PANE = "#0D1B2A"
            self.COLOR_NAV_BTN = "#1B263B"
            self.COLOR_NAV_BTN_HOVER = "#415A77"
            self.COLOR_NAV_TEXT = "#E0E1DD"
            self.COLOR_MAIN_BG = "#F4F4F4"
            self.COLOR_HEADER_TEXT = "#FFFFFF"

            self.root.config(bg=self.COLOR_MAIN_BG)

            #topbar
            top_bar = tk.Frame(self.root, bg=self.COLOR_TOP_BAR, height=70)
            top_bar.pack(side="top", fill="x")
            #prevent shrink
            top_bar.pack_propagate(False)

            #logo
            try:
                image = Image.open("ssv_logo.png")
                image = image.resize((150, 70), Image.LANCZOS)
                # Store on self to prevent garbage collection
                self.logo_img = ImageTk.PhotoImage(image)
                logo_label = tk.Label(top_bar, image=self.logo_img, bg=self.COLOR_TOP_BAR)
                logo_label.pack(side="left", padx=10, pady=5)
            except Exception as e:
                # Fallback if logo fails to load
                print(f"Error loading logo: {e}")
                logo_label = tk.Label(top_bar, text="Library System",
                                      bg=self.COLOR_TOP_BAR, fg=self.COLOR_HEADER_TEXT,
                                      font=("Arial", 16, "bold"))
                logo_label.pack(side="left", padx=10)

            # accnttypetag
            title_label = tk.Label(top_bar, text=f"Account: {self.usertype}",
                                   bg=self.COLOR_TOP_BAR, fg=self.COLOR_HEADER_TEXT,
                                   font=("Arial", 14))
            title_label.pack(side="right", padx=20)

            #nvgn pane
            nav_pane = tk.Frame(self.root, bg=self.COLOR_NAV_PANE, width=220)
            nav_pane.pack(side="left", fill="y")
            nav_pane.pack_propagate(False)
            nav_header = tk.Label(nav_pane, text="Navigation",font=("Arial", 16, "bold"),
                                  bg=self.COLOR_NAV_PANE,fg=self.COLOR_HEADER_TEXT, pady=15)
            nav_header.pack()

            if self.loggedin == True and self.usertype == 'Admin':
                self._create_nav_button(nav_pane, "Add Book", self.add_book_window)
                self._create_nav_button(nav_pane, "Update Book", self.update_book_window)
                self._create_nav_button(nav_pane, "Delete Book", self.Getallbooks_window)
                self._create_nav_button(nav_pane, "Issue Book", self.search_window)
                self._create_nav_button(nav_pane, "Receive Book", self.return_book_window)

                # Visual separator
                tk.Frame(nav_pane, height=2, bg=self.COLOR_NAV_BTN_HOVER).pack(fill="x", pady=10)

                self._create_nav_button(nav_pane, "View All Staff", self.GetallStaff_window)
                self._create_nav_button(nav_pane, "View All Students", self.GetallStudent_window)
                self._create_nav_button(nav_pane, "View Books Lent", self.Lent_Books_list_window)

                # Visual separator
                tk.Frame(nav_pane, height=2, bg=self.COLOR_NAV_BTN_HOVER).pack(fill="x", pady=10)

                self._create_nav_button(nav_pane, "Reset Staff Pwd", self.staff_pwd_reset_window)
                self._create_nav_button(nav_pane, "Reset Student Pwd", self.student_pwd_reset_window)

            elif self.loggedin == True and self.usertype == 'Student':
                self._create_nav_button(nav_pane, "View All Books", self.Getallbooks_window)
                self._create_nav_button(nav_pane, "Search/Borrow", self.search_window)
                self._create_nav_button(nav_pane, "Return Book", self.return_book_window)
                self._create_nav_button(nav_pane, "About", self.show_about, side="bottom")
            elif self.loggedin == True and self.usertype == 'Staff':
                self._create_nav_button(nav_pane, "Add Book", self.add_book_window)
                self._create_nav_button(nav_pane, "Issue/Borrow", self.search_window)
                self._create_nav_button(nav_pane, "View All Books", self.Getallbooks_window)
                self._create_nav_button(nav_pane, "Receive/Return", self.return_book_window)
                self._create_nav_button(nav_pane, "About", self.show_about, side="bottom")

            #exit
            self._create_nav_button(nav_pane, "Exit", self.exit_app, side="bottom")
            #stats
            self.stats_window()

            #kb shortcuts
            if self.usertype in ['Admin', 'Staff']:
                self.root.bind("<Control-a>", lambda event: self.add_book_window())
            self.root.bind("<Control-b>", lambda event: self.search_window())
            self.root.bind("<Control-r>", lambda event: self.return_book_window())

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while opening Dashboard: {e}")

    def delete_book_view(self):
        item = self.treess.selection()
        if item:
            values = self.treess.item(item, "values")
            book_id = values[0]
            result=common.delete_book(book_id)
            if result==True:
                messagebox.showinfo("Delete Book", f"Delete Book: {book_id}")
                self.Getallbooks_window()
            else:
                messagebox.showerror("Delete Book",result)
    def display_image(self,event=None):
        fetchid=0
        if self.funcname=='update_book_window' or self.funcname=='borrow_book_window' or self.funcname=='return_book_window' or self.funcname=='dispimgfromsearch':
            fetchid=self.book_id
        else:
            item = self.treess.selection()
            if item:
                img_id = self.treess.item(item, "values")
                fetchid=img_id[0]

        img_data = common.retrieve_image(fetchid)
        if img_data:
            image = Image.open(io.BytesIO(img_data))
            image.thumbnail((250, 250))
            photo = ImageTk.PhotoImage(image)
            self.image_label.config(image=photo, text="")
            self.image_label.image = photo
        else:
            self.image_label.config(text="Image not found", image="")
            self.image_label.image = None

    def Getallbooks_window(self, event=None):
        try:
            self.clear_window1()
            self.activewindow = 'allbooks'
            self.funcname = 'getallbooks_window'
            self.book_id = None

            self.f1 = tk.Frame(self.root, bg="#1e1e1e", name=self.activewindow)
            self.f1.pack(fill="both", expand=True)

            tk.Label(self.f1,text="📚 All Books in Library",font=('Bahnschrift SemiBold', 24, 'bold'),fg="#00FFFF",bg="#1e1e1e").pack(pady=30)

            self.list3 = ("BOOK ID", "TITLE", "AUTHOR", "YEAR", "GENRE", "LOCATION", "COPIES")
            table_frame, self.treess = self.create_tree(self.f1, self.list3)
            table_frame.place(x=20, y=100, width=850, height=500)

            #image
            self.image_label = tk.Label(self.f1,text="No Image Loaded",fg="white",bg="#1e1e1e",font=('Calibri', 11))
            self.image_label.place(x=920, y=150)

            #resetting image
            self.image_label.config(image="", text="No Image Loaded")
            self.image_label.image = None
            self.current_image = None

            #loading all books
            g = common.get_all_books(self)
            if len(g) != 0:
                for row in g:
                    self.treess.insert('', 'end', values=row)
            else:
                messagebox.showinfo("Error", "No books found in the database")


            if self.usertype != 'Student':
                self.gabb2 = tk.Button(
                    self.f1, text='🗑 Delete', bg='#00FFFF', fg='black', width=12, bd=0,
                    font=('Bahnschrift', 12, 'bold'), cursor='hand2', command=self.delete_book_view
                )
                self.gabb2.place(x=940, y=450)

            self.gabb1 = tk.Button(
                self.f1, text='⬅ Back', bg='#ffcc00', fg='black', width=12, bd=0,
                font=('Bahnschrift', 12, 'bold'), cursor='hand2', command=self.rm
            )
            self.gabb1.place(x=940, y=500)

            if self.usertype!='Student':
                self.context_menu = tk.Menu(
                    self.root, tearoff=0, bg="#333333", fg="white",
                    activebackground="#00FFFF", activeforeground="black"
                )
                self.context_menu.add_command(label="Delete", command=self.delete_book_view)

                #binding
                self.treess.bind("<Button-3>", self.show_context_menu)
            self.treess.bind("<<TreeviewSelect>>", self.display_image)

        except Exception as e:
            logging.error(f"An error occurred in Getallbooks_window: {e}")

    def GetallStaff_window(self, event=None):
        try:
            self.clear_window1()
            self.activewindow='allstf'
            logging.debug("Opening Get All Staff Window")

            self.f1 = tk.Frame(self.root, bg="#1e1e1e",name=self.activewindow)
            self.f1.pack(fill="both", expand=True)

            tk.Label(self.f1, text="👨‍🏫 Staff Working in Library",font=("Bahnschrift SemiBold", 24, "bold"),fg="#00FFFF", bg="#1e1e1e").pack(pady=25)

            frame = tk.Frame(self.f1, bg="#2d2d2d", bd=2, relief="ridge")
            frame.pack(fill="both", expand=True, padx=30, pady=20)

            columns = ("Staff ID", "Staff Name", "Staff Email", "Borrow Limit", "Books Borrowed")
            table_frame, tree = self.create_tree(frame, columns)
            table_frame.pack(fill="both", expand=True, padx=10, pady=10)

            # Load Data
            data = common.Get_all_staff(self)
            if data:
                for row in data:
                    tree.insert("", "end", values=row)
            else:
                messagebox.showinfo("Error", "No staff data found")

            # Back Button
            tk.Button(self.f1, text="⬅ Back", bg="#ffcc00", fg="black",font=("Bahnschrift", 12, "bold"), width=15, bd=0,command=self.rm).pack(pady=20)

        except Exception as e:
            logging.error(f"Error in GetallStaff_window: {e}")

    def GetallStudent_window(self, event=None):
        try:
            self.clear_window1()
            self.activewindow='allstudent'
            logging.debug("Opening Get All Students Window")

            self.f1 = tk.Frame(self.root, bg="#1e1e1e",name=self.activewindow)
            self.f1.pack(fill="both", expand=True)

            tk.Label(self.f1, text="🎓 Students Registered in Library",
                     font=("Bahnschrift SemiBold", 24, "bold"),
                     fg="#00FFFF", bg="#1e1e1e").pack(pady=25)

            frame = tk.Frame(self.f1, bg="#2d2d2d", bd=2, relief="ridge")
            frame.pack(fill="both", expand=True, padx=30, pady=20)

            columns = ("Student ID", "Student Name", "Student Email", "Borrow Limit", "Books Borrowed")
            table_frame, tree = self.create_tree(frame, columns)
            table_frame.pack(fill="both", expand=True, padx=10, pady=10)

            data = common.Get_all_student(self)
            if data:
                for row in data:
                    tree.insert("", "end", values=row)
            else:
                messagebox.showinfo("Error", "No student data found")

            tk.Button(self.f1, text="⬅ Back", bg="#ffcc00", fg="black",
                      font=("Bahnschrift", 12, "bold"), width=15, bd=0,
                      command=self.rm).pack(pady=20)

        except Exception as e:
            logging.error(f"Error in GetallStudent_window: {e}")

    def Lent_Books_list_window(self, event=None):
        try:
            self.clear_window1()
            self.activewindow='lentbooks'
            logging.debug("Opening Lent Books List Window")

            self.f1 = tk.Frame(self.root, bg="#1e1e1e",name=self.activewindow)
            self.f1.pack(fill="both", expand=True)

            tk.Label(self.f1, text="📖 Books Lent by Library",
                     font=("Bahnschrift SemiBold", 24, "bold"),
                     fg="#00FFFF", bg="#1e1e1e").pack(pady=25)

            frame = tk.Frame(self.f1, bg="#2d2d2d", bd=2, relief="ridge")
            frame.pack(fill="both", expand=True, padx=30, pady=20)

            columns = ("Book ID", "Book Name", "Student Name", "Date Borrowed", "Due Date")
            table_frame, tree = self.create_tree(frame, columns)
            table_frame.pack(fill="both", expand=True, padx=10, pady=10)
            tk.Button(self.f1, text="⬅ Back", bg="#ffcc00", fg="black",
                      font=("Bahnschrift", 12, "bold"), width=15, bd=0,
                      command=self.rm).pack(pady=20)
            data = common.Get_Books_Lent(self)
            if data:
                for row in data:
                    tree.insert("", "end", values=row)
            else:
                self.rm()
                messagebox.showinfo("Lend a book", "No lent books found")
        except Exception as e:
            logging.error(f"Error in Lent_Books_list_window: {e}")

    def borrow_book_window(self, event=None):
        try:
            if not hasattr(self, 'selected_book') or not isinstance(self.selected_book, tk.StringVar):
                self.selected_book = tk.StringVar()
            self.clear_window1()
            self.activewindow = 'borrowbooks'
            self.funcname = 'borrow_book_window'

            if self.usertype == 'Admin':
                title_text = "📘 Issue Book"
            elif self.usertype == 'Student':
                title_text = "📗 Borrow Book"
            elif self.usertype == 'Staff':
                title_text = "📙 Issue Book"
            else:
                title_text = "📚 Borrow Book"

            self.borrow_frame = tk.Frame(self.root, bg="#1e1e1e", name=self.activewindow)
            self.borrow_frame.pack(fill="both", expand=True)
            self.f1 = self.borrow_frame

            tk.Label(self.borrow_frame,text=title_text,font=('Bahnschrift SemiBold', 24, 'bold'),fg="#00FFFF",bg="#1e1e1e").pack(pady=30)

            form = tk.Frame(self.borrow_frame, bg="#2d2d2d", bd=2, relief='ridge')
            form.pack(pady=30, ipadx=20, ipady=20)

            label_style = {'font': ('Calibri', 13, 'bold'), 'bg': '#2d2d2d', 'fg': '#00FFFF'}
            combo_style = {'font': ('Calibri', 12), 'width': 38, 'state': 'readonly'}

            tk.Label(form, text="User ID :", **label_style).grid(row=0, column=0, padx=20, pady=10, sticky="w")

            if self.usertype == 'Student':
                self.user_id_entry = tk.Entry(form, state="disabled", bg='#333333', fg='white',
                                              insertbackground='white', relief='flat', width=40)
                self.user_id_entry.grid(row=0, column=1, padx=10, pady=10)
                self.user_id_entry.config(state="normal")
                self.user_id_entry.insert(0, self.user_id)
                self.user_id_entry.config(state="disabled")

            else:
                self.display_values = ['Select User']
                self.value_map = {}
                self.selected_name = tk.StringVar()

                stafflist = common.getallusers()
                for user_id, username in stafflist:
                    self.display_values.append(username)
                    self.value_map[username] = user_id

                self.selected_name.set(self.display_values[0])

                self.username_entry = ttk.Combobox(form, values=self.display_values, textvariable=self.selected_name,
                                                   **combo_style)
                self.username_entry.grid(row=0, column=1, padx=10, pady=10)
                self.username_entry.bind("<<ComboboxSelected>>", self.on_combobox_select)
                self.username_entry.current(0)

            tk.Label(form, text="Book ID :", **label_style).grid(row=1, column=0, padx=20, pady=10, sticky="w")

            self.display_values_book = []
            self.value_map_book = {}
            self.getactivebooklist()
            combobox_values = ['Select Book'] + self.display_values_book
            self.selected_book.set('Select Book')
            self.book_id_entry = ttk.Combobox(form,values=combobox_values,textvariable=self.selected_book,**combo_style)
            self.book_id_entry.grid(row=1, column=1, padx=10, pady=10)
            self.book_id_entry.bind("<<ComboboxSelected>>", self.On_Combo_select_Book)
            self.book_id_entry.bind("<KeyRelease>", self.On_Combo_select_Book)

            if combobox_values:
                self.book_id_entry.current(0)

            img_frame = tk.Frame(form, bg="#2d2d2d", width=300, height=300)
            img_frame.grid(row=0, column=2, rowspan=6, padx=50, pady=30)
            img_frame.grid_propagate(False)

            self.image_label = tk.Label(
                img_frame,
                text="No Image Loaded",
                fg="#aaaaaa",
                bg="#2d2d2d",
                font=("Calibri", 11)
            )
            self.image_label.pack(padx=10, pady=10)

            button_frame = tk.Frame(form, bg="#2d2d2d")
            button_frame.grid(row=2, columnspan=2, pady=25)

            btn_style = {'font': ('Bahnschrift', 12, 'bold'), 'width': 12, 'bd': 0, 'fg': 'black', 'cursor': 'hand2'}
            tk.Button(button_frame, text='📘 Borrow', bg='#00FFFF', command=self.save_borrow, **btn_style).pack(
                side="left", padx=15)
            tk.Button(button_frame, text='⬅ Back', bg='#ffcc00', command=self.rm, **btn_style).pack(side="left",
                                                                                                    padx=15)

        except Exception as e:
            logging.error(f"Error in borrow_book_window: {e}")

    def return_book_window(self, event=None):
        self.funcname = 'return_book_window'
        try:
            self.clear_window1()
            self.activewindow = 'returnbook'

            self.selected_userid = None
            self.book_id = None

            if self.usertype == 'Admin':
                title_text = "📗 Receive Book"
            elif self.usertype == 'Student':
                title_text = "📘 Return Book"
            elif self.usertype == 'Staff':
                title_text = "📙 Receive/Return Book"
            else:
                title_text = "📚 Return Book"

            self.f1 = tk.Frame(self.root, bg="#1e1e1e", name=self.activewindow)
            self.f1.pack(fill="both", expand=True)

            tk.Label(self.f1,text=title_text,font=('Bahnschrift SemiBold', 24, 'bold'),fg="#00FFFF",bg="#1e1e1e").pack(pady=30)

            form = tk.Frame(self.f1, bg="#2d2d2d", bd=2, relief='ridge')
            form.pack(pady=30, ipadx=20, ipady=20)

            label_style = {'font': ('Calibri', 13, 'bold'), 'bg': '#2d2d2d', 'fg': '#00FFFF'}
            combo_style = {'font': ('Calibri', 12), 'width': 38, 'state': 'readonly'}
            entry_style = {'font': ('Calibri', 12), 'width': 41}
            tk.Label(form, text="User ID :", **label_style).grid(row=0, column=0, padx=20, pady=10, sticky="w")
            self.selected_name = tk.StringVar()
            self.brvalue_map = {}
            self.display_values_bbook = []
            self.value_map_bbook = {}
            self.selected_book = tk.StringVar()

            if self.usertype == 'Student':
                try:
                    all = common.getallusers()
                    for i, j in all:
                        if i == self.userid:
                            self.username = j
                            break
                    student_name = self.username
                    student_id = self.userid
                except AttributeError:
                    messagebox.showerror("Error", "Student user data not found. Please log in again.")
                    self.clear_window1()
                    return

                self.selected_name.set(student_name)
                self.brvalue_map[student_name] = student_id
                self.selected_userid = student_id

                self.return_user_id_entry = ttk.Entry(
                    form,
                    textvariable=self.selected_name,
                    font=('Calibri', 12),
                    width=38,
                    state='readonly'
                )
                self.return_user_id_entry.grid(row=0, column=1, padx=10, pady=10)

                self.getborrowedbooklist()

                if not self.display_values_bbook:
                    self.rm()
                    messagebox.showinfo("No Books", "No books to be returned.")
                    return

            else:
                self.display_brvalues = ['Select User']
                userlist = common.getallBusers()

                if userlist:
                    for user_id, username in userlist:
                        self.display_brvalues.append(username)
                        self.brvalue_map[username] = user_id
                    self.selected_name.set(self.display_brvalues[0])
                else:
                    self.rm()
                    messagebox.showerror("Error", "No Books to be received.")
                    return

                self.return_user_id_entry = ttk.Combobox(
                    form, values=self.display_brvalues, textvariable=self.selected_name, **combo_style
                )
                self.return_user_id_entry.grid(row=0, column=1, padx=10, pady=10)
                self.return_user_id_entry.bind("<<ComboboxSelected>>", self.on_combobox_bselect)
                self.return_user_id_entry.current(0)

            tk.Label(form, text="Book ID :", **label_style).grid(row=1, column=0, padx=20, pady=10, sticky="w")

            self.return_book_id_entry = ttk.Combobox(
                form, values=self.display_values_bbook, textvariable=self.selected_book, **combo_style
            )
            self.return_book_id_entry.grid(row=1, column=1, padx=10, pady=10)
            self.return_book_id_entry.bind("<<ComboboxSelected>>", self.On_Combo_select_BBook)

            img_frame = tk.Frame(form, bg="#2d2d2d", width=300, height=300)
            img_frame.grid(row=0, column=2, rowspan=6, padx=50, pady=30)
            img_frame.grid_propagate(False)

            self.image_label = tk.Label(
                img_frame,
                text="No Image Loaded",
                fg="#aaaaaa",
                bg="#2d2d2d",
                font=("Calibri", 11)
            )
            self.image_label.pack(padx=10, pady=10)

            button_frame = tk.Frame(form, bg="#2d2d2d")
            button_frame.grid(row=2, columnspan=2, pady=25)

            btn_style = {'font': ('Bahnschrift', 12, 'bold'), 'width': 12, 'bd': 0, 'fg': 'black', 'cursor': 'hand2'}
            if self.usertype=='Student':
                tk.Button(button_frame, text='🔁 Return', bg='#00FFFF', command=self.save_return, **btn_style).pack(side="left", padx=15)
            elif self.usertype == 'Admin':
                tk.Button(button_frame, text='🔁 Receive', bg='#00FFFF', command=self.save_return, **btn_style).pack(side="left", padx=15)
            elif self.usertype == 'Staff':
                tk.Button(button_frame, text='Return/Receive', bg='#00FFFF', command=self.save_return, **btn_style).pack(
                    side="left", padx=15)
            tk.Button(button_frame, text='⬅ Back', bg='#ffcc00', command=self.rm, **btn_style).pack(side="left",
                                                                                                    padx=15)

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during window setup: {e}")

    def search_window(self, event=None):
        try:
            self.clear_window1()
            self.activewindow = 'search'

            self.f1 = tk.Frame(self.root, bg="#1e1e1e", name=self.activewindow)
            self.f1.pack(fill="both", expand=True)

            # === Heading ===
            tk.Label(self.f1, text="🔍 Search for a Book",font=("Bahnschrift SemiBold", 24, "bold"),fg="#00FFFF", bg="#1e1e1e").pack(pady=30)

            form = tk.Frame(self.f1, bg="#2d2d2d", bd=2, relief="ridge")
            form.pack(pady=10, ipadx=20, ipady=20)

            label_style = {"font": ("Calibri", 13, "bold"), "bg": "#2d2d2d", "fg": "#00FFFF"}
            entry_style = {"font": ("Calibri", 12), "bg": "#333333", "fg": "white",
                           "insertbackground": "white", "relief": "flat", "width": 35}
            combo_style = {'font': ('Calibri', 12), 'width': 38, 'state': 'readonly'}

            tk.Label(form, text="Book Title or Keyword:", **label_style).grid(row=0, column=0, padx=10, pady=10)
            self.search_query = tk.StringVar()
            tk.Entry(form, textvariable=self.search_query, **entry_style).grid(row=0, column=1, padx=10, pady=10)

            user_selection_row = 1

            if self.usertype == 'Student':
                #freezinguserid for sudent
                self.selected_userid = self.userid
                tk.Label(form, text=f"Borrower user id: {self.userid}", **label_style).grid(row=user_selection_row, column=0,padx=10, pady=5, sticky='w',columnspan=2)
                butname='Borrow'
                button_row = 2

            else:
                butname = 'Issue'
                tk.Label(form, text="Select Borrower :", **label_style).grid(row=user_selection_row, column=0, padx=10,
                                                                             pady=5, sticky="w")

                self.display_values = ['Select User']
                self.value_map = {}
                self.selected_name = tk.StringVar()

                stafflist = common.getallusers()
                for user_id, username in stafflist:
                    self.display_values.append(username)
                    self.value_map[username] = user_id

                self.selected_name.set(self.display_values[0])
                self.selected_userid = None  # Initialize selected_userid to None

                self.username_entry = ttk.Combobox(form, values=self.display_values,
                                                   textvariable=self.selected_name, **combo_style)
                self.username_entry.grid(row=user_selection_row, column=1, padx=10, pady=5)
                self.username_entry.current(0)

                #binding
                self.username_entry.bind("<<ComboboxSelected>>", self.on_search_user_select)
                button_row = 2

            btn_style = {'font': ("Bahnschrift", 12, "bold"), 'width': 12, 'bd': 0, 'fg': 'black', 'cursor': 'hand2'}
            tk.Button(form, text="🔎 Search", bg="#00FFFF", command=self.perform_search, **btn_style).grid(
                row=button_row,column=0,pady=15)
            tk.Button(form, text="⬅ Back", bg="#ffcc00", command=self.rm, **btn_style).grid(row=button_row, column=1,pady=15)

            content_frame = tk.Frame(self.f1, bg="#1e1e1e")
            content_frame.pack(fill="both", expand=True, padx=40, pady=20)

            left_frame = tk.Frame(content_frame, bg="#2d2d2d", bd=2, relief="ridge")
            left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

            self.list_cols = ("BOOK ID", "TITLE", "AUTHOR", "YEAR", "GENRE", "LOCATION")
            table_frame, self.tree = self.create_tree(left_frame, self.list_cols)
            table_frame.pack(fill="both", expand=True, padx=10, pady=10)

            right_frame = tk.Frame(content_frame, bg="#2d2d2d", bd=2, relief="ridge", width=250, height=400)
            right_frame.pack(side="right", fill="y", padx=(10, 0))

            tk.Label(right_frame, text="📘 Book Cover", fg="#00FFFF", bg="#2d2d2d",
                     font=("Bahnschrift", 14, "bold")).pack(pady=10)

            self.image_label = tk.Label(right_frame, text="No Image Loaded", fg="white", bg="#2d2d2d",
                                        font=("Calibri", 11))
            self.image_label.pack(padx=10, pady=10)

            def borrow_selected_book():
                selected = self.tree.selection()
                if not selected:
                    if self.usertype == "Student":
                        messagebox.showwarning("No Selection", "Please select a book to borrow.")
                        return
                    else:
                        messagebox.showwarning("No Selection", "Please select a book to issue.")
                        return

                if self.usertype != 'Student' and (
                        self.selected_userid is None or self.selected_userid == 'Select User'):
                    messagebox.showwarning("Borrower Required", "Please select a borrower from the dropdown.")
                    return

                item = self.tree.item(selected[0])
                self.book_id = item['values'][0]
                self.save_borrow()

            brw = tk.Button(self.f1, text=butname, bg="#00FFFF", fg="black",font=("Bahnschrift", 12, "bold"), width=15, bd=0,
                            command=borrow_selected_book, cursor="hand2")
            brw.place(x=960, y=220)
            #bind
            self.tree.bind("<<TreeviewSelect>>", self.display_image_from_search)

        except Exception as e:
            logging.error(f"Error in search_window: {e}")

    def on_search_user_select(self, event):
        selected_name_str = self.selected_name.get()

        if selected_name_str in self.value_map:
            self.selected_userid = self.value_map[selected_name_str]
        elif selected_name_str == 'Select User':
            self.selected_userid = None
        else:
            self.selected_userid = None
    def perform_search(self):
        try:
            query = self.search_query.get().strip()
            if not query:
                messagebox.showwarning("Input Error", "Please enter a search term.")
                return

            results = common.search_books(self, query)
            for i in self.tree.get_children():
                self.tree.delete(i)

            if results:
                for row in results:
                    self.tree.insert('', 'end', values=row)
            else:
                messagebox.showinfo("No Results", "No books found for your search.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during search: {e}")

    def display_image_from_search(self, event=None):
        try:
            self.funcname='dispimgfromsearch'
            selected = self.tree.selection()
            if not selected:
                return

            item = self.tree.item(selected[0])
            self.book_id = item['values'][0]
            self.display_image()

        except Exception as e:
            logging.error(f"Error displaying search image: {e}")

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()
    def clear_window1(self):
        if self.loggedin:
            for widget in self.root.winfo_children():
                if self.activewindow != "":
                    if (widget.winfo_name() == self.activewindow):
                        widget.destroy()

    def userregister(self):
        try:
            username = self.username_entry.get()
            email = self.email_entry.get()
            password = self.password_entry.get()
            user_type = self.usertype_entry.get()

            if not username or not email or not password:
                messagebox.showwarning("Input Error", "Please fill in all fields.")
                return
            if not self.validate_email(email):
                messagebox.showwarning("Input Error", "Please enter a valid email address.")
                return
            result = common.register_user(username, email, password,user_type)
            messagebox.showinfo("Registration", result)
            if result == "Registration successful":
                self.clear_window()
                self.create_login_window()
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during registration: {e}")

    def rm(self):
        self.f1.destroy()
        self.stats_window()

    def add_book(self):
        bookname=self.aname.get()
        bookauthor=self.aauthor.get()
        bookgenere=self.agenre.get()
        bookcopies=self.acopies.get()
        booklocation=self.aloc.get()
        bookyear=self.ayear.get()

        try:
            if (bookname and bookauthor and bookgenere and booklocation and bookyear)=="":
                messagebox.showinfo("Error","Fields cannot be empty.")
            elif bookcopies <= 0:
                messagebox.showinfo("Error","Book copies cannot be less than one.")
            else:
                result = common.add_book(bookname,bookauthor,bookgenere,bookcopies,booklocation,bookyear)
                if result==True:
                    messagebox.showinfo("Success","Book added successfully")
                    self.rm()
                else:
                    messagebox.showerror("Error", "Failed to Add book please check the log for details")
        except sqlite3.IntegrityError:
            messagebox.showinfo("Error","Book is already present.")
    def update_book(self):
        try:
            bookname=self.etitle.get()
            bookauthor=self.eauthor.get()
            bookgenere=self.egenre.get()
            bookcopies=int(self.ecopies.get())
            booklocation=self.elocation.get()
            bookyear=self.eyear.get()
            summary=self.eosummary.get()
            bookid=self.book_id

            if (bookname and bookauthor and bookgenere and booklocation and bookyear)=="" :
                messagebox.showinfo("Error","Fields cannot be empty.")
            elif bookcopies <= 0:
                messagebox.showinfo("Error","Book copies cannot be less than one.")
            else:
                result = common.update_book(bookname,bookauthor,bookgenere,bookcopies,booklocation,bookyear,summary,bookid)
                if result==True:
                    messagebox.showinfo("Success","Book Updated successfully")
                    self.etitle.set("")
                    self.getbooklist()
                    self.etitle['values']=self.display_values_book
                    self.etitle.current(0)
                    self.fill_fields(self)
                    self.rm()
                else:
                    messagebox.showerror("Error", "Failed to update book please check the log for details")
        except Exception as e:
            messagebox.showinfo("Error","Book is already present.")
    def login(self):
        try:
            username = self.username_entry.get()
            password = self.password_entry.get()

            if not username or not password:
                messagebox.showwarning("Input Error", "Please fill in both username and password.")
                return
            else:
                user=common.verify_user(username, password)
                if user:
                    self.usertype=user[0]
                    if user[0] =="Student" or user[0] =="Staff" or user[0] =="Admin" :
                        messagebox.showinfo("Login", "Login successful")
                        self.usertype=user[0]
                        self.userid=user[1]
                        self.dashboard_window()
                    else:
                        messagebox.showerror("Login", "Invalid username or password")
                else:
                    messagebox.showerror("Login", "Invalid username or password")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during login: {e}")

    def submit_new_password(self, usertype):
        try:
            username = self.username_var.get()
            new_password = self.new_password_entry.get()


            if not username or not new_password:
                messagebox.showwarning("Input Error", "Please fill in both fields.")
                return

            success = common.update_password(username, new_password)

            if success:
                messagebox.showinfo("Password Reset", f"{usertype.capitalize()} password updated successfully.")
                self.rm()
            else:
                messagebox.showerror("Password Reset", "Username not found.")

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while resetting the password: {e}")
    def submit_adm_new_password(self):
        try:
            username = self.userid
            new_password = self.new_password_entry.get()

            if not username or not new_password:
                messagebox.showwarning("Input Error", "Please fill in both fields.")
                return

            if common.update_password(username, new_password):
                messagebox.showinfo("Password Reset", "Password updated successfully.")
                self.clear_window()
                # self.create_login_window()
            else:
                messagebox.showerror("Password Reset", "Username not found.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred while resetting the password: {e}")
    def getbooklist(self):
        try:
            bookslist=common.get_activebooks_title(self)
            self.display_values_book = []
            self.value_map_book = {}
            for bookid, booktitle in bookslist:
                self.display_values_book.append(booktitle)
                self.value_map_book[booktitle] = bookid
            self.selected_book=self.display_values_book[0]
        except Exception as e:
            logging.error(e)
    def getactivebooklist(self):
        try:
            bookslist=common.get_activebooks_title(self)
            self.display_values_book = []
            self.value_map_book = {}
            for bookid, booktitle in bookslist:
                self.display_values_book.append(booktitle)
                self.value_map_book[booktitle] = bookid
            self.selected_book=self.display_values_book[0]
        except Exception as e:
            logging.error(e)

    def getborrowedbooklist(self):
        try:
            bbookslist = common.get_borrowedbooks_title(self, self.selected_userid)

            self.display_values_bbook = ["Select Book"]
            self.value_map_bbook = {}

            for bookid, booktitle in bbookslist:
                self.display_values_bbook.append(booktitle)
                self.value_map_bbook[booktitle] = bookid

            self.return_book_id_entry['values'] = self.display_values_bbook
            self.return_book_id_entry.current(0)

            self.selected_book.set("Select Book")
            self.book_id = None

        except Exception as e:
            logging.error(e)

    def update_and_display(self):
        filepath = filedialog.askopenfilename(
            title="Choose an Cover page",
            filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.gif;*.bmp")])
        if filepath:
            img_id = common.update_image(self.book_id, filepath)
            self.display_image()
    def On_Combo_select_Book(self,event=None):
        self.selected_book = self.book_id_entry.get()
        if self.selected_book in self.value_map_book:
            self.book_id = self.value_map_book[self.selected_book]
            self.display_image()

    def On_Combo_select_BBook(self, event=None):
        self.selected_book_name = self.return_book_id_entry.get()
        if self.selected_book_name in self.value_map_bbook:
            self.book_id = self.value_map_bbook[self.selected_book_name]
            self.display_image()
    def fill_fields(self,event=None):
        self.selected_book = self.etitle.get()
        if self.selected_book in self.value_map_book:
            self.book_id = self.value_map_book[self.selected_book]
        row = common.get_bookdetails(self.book_id)
        if row:
            self.aname,self.aauthor,self.ayear,self.agenre,self.aloc,self.acopies,self.asummary=row
            # Delete Oldvalues.
            self.eauthor.delete(0, tk.END)
            self.eyear.delete(0, tk.END)
            self.egenre.delete(0, tk.END)
            self.elocation.delete(0, tk.END)
            self.ecopies.delete(0, tk.END)
            self.eosummary.delete(0, tk.END)
            self.eauthor.insert(0, self.aauthor)
            self.eyear.insert(0, self.ayear)
            self.egenre.insert(0, self.agenre)
            self.elocation.insert(0, self.aloc)
            self.ecopies.insert(0, self.acopies)
            self.eosummary.insert(0, self.asummary)
            self.display_image(self)

    def create_tree(self, parent, columns):
        container = tk.Frame(parent, bg="#1e1e1e")
        container.pack(fill="both", expand=True)

        vsb = ttk.Scrollbar(container, orient="vertical", style="Vertical.TScrollbar")
        hsb = ttk.Scrollbar(container, orient="horizontal", style="Horizontal.TScrollbar")

        tree = ttk.Treeview(container,columns=columns,show="headings",
            yscrollcommand=vsb.set,xscrollcommand=hsb.set,style="Treeview")

        vsb.config(command=tree.yview)
        hsb.config(command=tree.xview)

        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=120)

        return container, tree

    def save_borrow(self):
        try:
            user_id=self.selected_userid
            book_id=self.book_id
            usertype=self.usertype
            print(user_id,book_id)
            if user_id and book_id:
                result = common.borrow_book(int(user_id), int(book_id),usertype)
                if result is True :
                    messagebox.showinfo("Success", "Book borrowed successfully!")
                else:
                    messagebox.showerror("Error", result)
            else:
                messagebox.showerror("Error", "Please fill in all fields.")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during registration: {e}")

    def save_return(self):
        try:
            user_id = self.selected_userid
            book_id = self.book_id


            if user_id and book_id:
                if common.return_book(self, int(user_id), int(book_id)):
                    messagebox.showinfo("Success", "Book returned successfully!")

                    # --- Reload the user list ---
                    self.display_brvalues = []
                    self.brvalue_map = {}
                    self.selected_name = tk.StringVar()
                    userlist = common.getallBusers()

                    if userlist:
                        for uid, uname in userlist:
                            self.display_brvalues.append(uname)
                            self.brvalue_map[uname] = uid

                        if (
                                hasattr(self, 'return_user_id_entry')
                                and self.return_user_id_entry.winfo_exists()
                                and isinstance(self.return_user_id_entry, ttk.Combobox)
                        ):
                            self.return_user_id_entry['values'] = self.display_brvalues
                            if self.display_brvalues:
                                self.return_user_id_entry.current(0)

                    else:
                        messagebox.showerror("Note", "No more books borrowed.")

                    # Safely close or refresh after all updates
                    self.rm()

                else:
                    messagebox.showerror("Error", "No active transaction found.")
                    self.rm()

            else:
                messagebox.showerror("Error", "Please fill in all fields.")


        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during registration: {e}")
            self.rm()

if __name__ == "__main__":
    try:
        root = tk.Tk()
        ico = Image.open('ssv_icon.png')
        photo = ImageTk.PhotoImage(ico)
        root.wm_iconphoto(False, photo)
        app = UserModule(root," Library management system")
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Critical Error", f"An unexpected error occurred: {e}")
