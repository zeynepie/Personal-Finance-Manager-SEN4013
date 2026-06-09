import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt # pie chart & bar chart
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg # grapf in tkinter
import tkinter.font as tkfont

from finance_manager import FinanceDatabase, UserValidator, TransactionValidator, CategoryValidator ,ValidationError
from language_manager import LanguageManager # language options
try:
    import ttkbootstrap as tb
except ImportError:
    tb = None

class FinanceApp: # core class

    def __init__(self, root): # constructor -- root: main tkinter
        self.root = root

        self.lang = LanguageManager()
        self.current_lang = self.lang.current_lang

        self.root.title(self.text("Personal Finance Manager"))
        self.root.geometry("1100x900")
        self.current_screen = "login"
        self.default_font_size = 12
        self.current_font_size = self.default_font_size
        self.apply_zoom()
        if tb:
            self.style = tb.Style(theme="darkly")
        else:
            self.style = ttk.Style()

      #  if tb:
      #     self.style = tb.Style("flatly")

        self.db = FinanceDatabase() # for database usage -- object created
        self.db.create_tables()

        self.current_user = None # no user at first
        self.create_menu()
        self.root.bind("<Command-equal>", self.zoom_in_handler)
        self.root.bind("<Command-minus>", self.zoom_out_handler)
        self.root.bind("<Command-0>", self.reset_zoom_handler)

        self.show_login_window() # login window appears first when the program runs

    def set_language(self, lang_code):
        self.lang.change_language(lang_code)
        self.current_lang = self.lang.current_lang

        if self.current_screen == "login":
            self.show_login_window()
        elif self.current_screen == "register":
            self.show_register_window()
        elif self.current_screen == "dashboard":
            self.show_dashboard_window()
        elif self.current_screen == "add_income":
            self.show_add_income_window()
        elif self.current_screen == "add_expense":
            self.show_add_expense_window()
        elif self.current_screen == "categories":
            self.show_category_window()
        elif self.current_screen == "reports":
            self.show_reports_window()
        else:
            self.show_login_window()


    def show_about(self):
        about_window = tk.Toplevel(self.root)
        about_window.title("About")
        about_window.geometry("350x220")
        ttk.Label(about_window,text=self.text("Personal Finance Manager"), font=("Arial",16,"bold")).pack(pady=15)
        ttk.Label(about_window,text=self.text("SEN4017 GUI Programming with Python Project")).pack(pady=5)
        ttk.Label(about_window,text=self.text("Developed by: Zeynep İrem Eker & Eylül Evci")).pack(pady=15)
        ttk.Button(about_window,text=self.text("Close"),command = about_window.destroy).pack(pady=10)

    def require_login(self, target_function):
        if self.current_user is None:
            messagebox.showerror("Error", "Please login first.")
            return

        target_function()


    def create_menu(self):

        menu_bar = tk.Menu(self.root)


        file_menu = tk.Menu(menu_bar, tearoff=False)
        file_menu.add_command(label=self.text("About"), command=self.show_about)
        file_menu.add_separator()
        file_menu.add_command(label=self.text("Zoom In"), command=self.zoom_in, accelerator="Cmd+=")
        file_menu.add_command(label=self.text("Zoom Out"), command=self.zoom_out, accelerator="Cmd+-")
        file_menu.add_command(label=self.text("Reset Zoom"), command=self.reset_zoom, accelerator="Cmd+0")
        file_menu.add_separator()
        file_menu.add_command(label=self.text("Exit"), command=self.root.quit)

        theme_menu = tk.Menu(menu_bar, tearoff=0)
        theme_menu.add_command(label=self.text("Light Theme"), command=self.flatly_handler)
        theme_menu.add_command(label=self.text("Dark Theme"), command=self.darkly_handler)
        theme_menu.add_command(label=self.text("Green Theme"), command=self.minty_handler)
        theme_menu.add_command(label=self.text("Blue Theme"), command=self.cosmo_handler)

        transaction_menu = tk.Menu(menu_bar, tearoff=False)
        transaction_menu.add_command(label=self.text("Add Income"), command=lambda: self.require_login(self.show_add_income_window))
        transaction_menu.add_command(label=self.text("Add Expense"), command=lambda: self.require_login(self.show_add_expense_window))

        category_menu = tk.Menu(menu_bar, tearoff=False)
        category_menu.add_command(label=self.text("Manage Categories"), command=lambda: self.require_login(self.show_category_window))

        # users_menu = tk.Menu(menu_bar, tearoff=False)
        # users_menu.add_command(label=self.text("Registered Users"), command=lambda: self.require_login(self.show_users_window))

        language_menu = tk.Menu(menu_bar, tearoff=False)
        language_menu.add_command(label="English", command=lambda: self.set_language("en"))
        language_menu.add_command(label="Türkçe", command=lambda: self.set_language("tr"))
        language_menu.add_command(label="Deutsch", command=lambda: self.set_language("de"))

        reports_menu = tk.Menu(menu_bar, tearoff=False)
        reports_menu.add_command(label=self.text("Reports"), command=lambda: self.require_login(self.show_reports_window))

        menu_bar.add_cascade(label=self.text("File"), menu=file_menu)
        menu_bar.add_cascade(label=self.text("Theme"), menu=theme_menu)
        menu_bar.add_cascade(label=self.text("Transaction"), menu=transaction_menu)
        menu_bar.add_cascade(label=self.text("Categories"), menu=category_menu)
        menu_bar.add_cascade(label=self.text("Language"), menu=language_menu)
        menu_bar.add_cascade(label=self.text("Reports"), menu=reports_menu)
        # menu_bar.add_cascade(label=self.text("Users"), menu=users_menu)

        self.root.config(menu=menu_bar)


    def clear_window(self):
            self.root.unbind("<Return>")
            self.root.unbind("<Motion>")

            for widget in self.root.winfo_children():
                if not isinstance(widget, tk.Menu):
                    widget.destroy()
            self.create_menu()

    def text(self, text):
        return self.lang.get_text(text)

    def apply_zoom(self):
        default_font = tkfont.nametofont("TkDefaultFont")
        default_font.configure(size=self.current_font_size)

        text_font = tkfont.nametofont("TkTextFont")
        text_font.configure(size=self.current_font_size)

        menu_font = tkfont.nametofont("TkMenuFont")
        menu_font.configure(size=self.current_font_size)

    def change_theme(self,theme_name):

        if not tb:
            return
        try:
            self.style.theme_use(theme_name)

        except tk.TclError:
            pass

        if self.current_screen == "register":
            self.show_register_window()
        elif self.current_screen == "dashboard":
            self.show_dashboard_window()
        elif self.current_screen == "login":
            self.show_login_window()
        elif self.current_screen == ("add_income"):
            self.show_add_income_window()
        elif self.current_screen == ("add_expense"):
            self.show_add_expense_window()
        elif self.current_screen == ("categories"):
            self.show_category_window()
        elif self.current_screen == ("reports"):
            self.show_reports_window()
        else:
            self.show_dashboard_window()


    def flatly_handler(self):
        self.change_theme("flatly")

    def darkly_handler(self):
        self.change_theme("darkly")

    def minty_handler(self):
        self.change_theme("minty")

    def cosmo_handler(self):
        self.change_theme("cosmo")

    def zoom_in(self):
        self.current_font_size +=1
        self.apply_zoom()
    def zoom_out(self):
        if self.current_font_size > 8:
            self.current_font_size -= 1
            self.apply_zoom()

    def reset_zoom(self):
        self.current_font_size = self.default_font_size
        self.apply_zoom()

    def zoom_in_handler(self, event):
        self.zoom_in()

    def zoom_out_handler(self, event):
        self.zoom_out()

    def reset_zoom_handler(self, event):
        self.reset_zoom()


    def show_login_window(self):
        # created the login window
        # parent = self.root
        self.current_screen="login"
        self.clear_window()
        title_label = ttk.Label(self.root,text=self.text("Personal Finance Manager"),font=("Arial", 20, "bold"))
        title_label.pack(pady=25)

        language_frame = ttk.Frame(self.root) # language selection
        language_frame.pack(pady=5)

        ttk.Label(language_frame,text=self.text("Language")).grid(row=0, column=0, padx=5)

        language_combo = ttk.Combobox(language_frame,values=["en", "tr", "de"],state="readonly",width=10)
        language_combo.set(self.current_lang)
        language_combo.grid(row=0, column=1, padx=5)


        def change_language(event):
            selected_lang = language_combo.get()
            self.set_language(selected_lang)

        language_combo.bind("<<ComboboxSelected>>", change_language)

        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=30)

        ttk.Label(form_frame,text=self.text("Username")).grid(row=0, column=0, padx=10, pady=10)

        username_var = tk.StringVar()
        password_var = tk.StringVar()
        username_entry = ttk.Entry(form_frame, width=30, textvariable=username_var)
        username_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(form_frame,text=self.text("Password")).grid(row=1, column=0, padx=10, pady=10)

        password_entry = ttk.Entry(form_frame, width=30, show="*",textvariable=password_var)
        password_entry.grid(row=1, column=1, padx=10, pady=10)

        status_var = tk.StringVar(value="")

        def trace_input(*args):
            if username_var.get() and password_var.get():
                status_var.set(self.text("Ready to Login"))
            else:
                status_var.set(self.text("Please enter username and password"))

        username_var.trace_add("write", trace_input)
        password_var.trace_add("write", trace_input)
        ttk.Label(self.root,textvariable=status_var).pack(pady=5)


        self.root.bind("<Return>", lambda event: login())


        def login():
            try:
                username, password = UserValidator.validate_login(
                    username_entry.get(),
                    password_entry.get()
                )

                user = self.db.get_user(username, password)

                if user is None:
                    messagebox.showerror(self.text("Error"), self.text("Invalid username or password."))
                    return

                self.current_user = user
                messagebox.showinfo(self.text("Success"), self.text("Login successful."))
                self.show_dashboard_window()

            except ValidationError as e:
                messagebox.showerror(self.text("Validation Error"), self.text(str(e)))

        self.root.bind("<Return>", lambda event: login())
        ttk.Button(self.root,text=self.text("Login"),command=login).pack(pady=10)
        ttk.Button(self.root,text=self.text("Register"),command=self.show_register_window).pack(pady=5)



    def show_register_window(self):
        self.current_screen = "register"
        self.clear_window()
        title_label = ttk.Label(self.root,text=self.text("Register"),font=("Arial", 20, "bold"))
        title_label.pack(pady=25)

        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=20)

        ttk.Label(form_frame,text=self.text("Username")).grid(row=0, column=0, padx=10, pady=10)

        username_entry = ttk.Entry(form_frame, width=30)
        username_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(form_frame,text=self.text("Password")).grid(row=1, column=0, padx=10, pady=10)


        password_entry = ttk.Entry(form_frame,width=30,show="*")
        password_entry.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(form_frame,text=self.text("Confirm Password")).grid(row=2, column=0, padx=10, pady=10)

        confirm_entry = ttk.Entry(form_frame,width=30,show="*")
        confirm_entry.grid(row=2, column=1, padx=10, pady=10)

        def register():
            try:
                username, password = UserValidator.validate_register(
                    username_entry.get(),
                    password_entry.get(),
                    confirm_entry.get()
                )
                if self.db.username_exists(username):
                    messagebox.showerror(self.text("Error"),"Username already exists.")
                    return

                self.db.save_user(username, password)
                user = self.db.get_user(username, password)
                uid = user[0]
                self.db.create_default_categories(uid)
                messagebox.showinfo(self.text("Success"),self.text("Registration successful."))
                self.show_login_window()
            except ValidationError as e:
                messagebox.showerror(self.text("Validation Error"), self.text(str(e)))

        def register_handler(event):
            register()

        self.root.bind("<Return>",register_handler)

        ttk.Button(self.root,text=self.text("Register"),command=register).pack(pady=10)
        ttk.Button(self.root,text=self.text("Cancel"),command = self.show_login_window).pack(pady=5)


    def show_dashboard_window(self):
        self.current_screen = "dashboard"
        self.clear_window()
        uid = self.current_user[0]
        username = self.current_user[1]

        title_label = ttk.Label(self.root,text=f"{self.text('Dashboard')}-{username}",font=("Arial", 20, "bold"))
        title_label.pack(pady=25)

        total_income = self.db.get_total_income(uid)
        total_expense = self.db.get_total_expenses(uid)
        balance = self.db.get_balance(uid)

        summary_frame = ttk.LabelFrame(
            self.root,
            text=self.text("Summary")
        )
        summary_frame.pack(pady=20, padx=30, fill="x")

        income_label = ttk.Label(summary_frame,text=f"{self.text('Total Income')}: {total_income:.2f}")
        income_label.pack(pady=8)

        expense_label = ttk.Label(summary_frame, text=f"{self.text('Total Expense')}: {total_expense:.2f}")
        expense_label.pack(pady=8)

        balance_label = ttk.Label(summary_frame, text=f"{self.text('Balance')}: {balance:.2f}")
        balance_label.pack(pady=8)

        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=30)

        ttk.Button(button_frame, text=self.text("Add Income"), command=self.show_add_income_window).grid(row=0, column=0,padx=10,pady=10)
        ttk.Button(button_frame, text=self.text("Add Expense"), command=self.show_add_expense_window).grid(row=0, column=1, padx=10,pady=10)
        ttk.Button(button_frame, text=self.text("Categories"), command=self.show_category_window).grid(row=1, column=0,padx=10, pady=10)
        ttk.Button(button_frame, text=self.text("Logout"), command=self.show_login_window).grid(row=1, column=1, padx=10, pady=10)

        records_frame = ttk.LabelFrame(self.root, text=self.text("Recent Transactions"))
        records_frame.pack(pady=10, padx=30, fill="x")

        income_records = self.db.get_income(uid)
        expense_records = self.db.get_expenses(uid)

        ttk.Label(records_frame, text=self.text("Income Records"), font=("Arial", 12, "bold")).pack(pady=5)

        if income_records:
            for income in income_records[-5:]:
                iid, category, amount, date, description = income
                ttk.Label(
                    records_frame,
                    text=f"{self.text(category)} | {amount:.2f} | {date} | {description}"
                ).pack(pady=2)
        else:
            ttk.Label(records_frame, text=self.text("No income records.")).pack(pady=2)

        ttk.Label(records_frame, text=self.text("Expense Records"), font=("Arial", 12, "bold")).pack(pady=5)

        if expense_records:
            for expense in expense_records [-5:]:
                eid, category, amount, date, description = expense
                ttk.Label(
                    records_frame,
                    text=f"{self.text(category)} | {amount:.2f} | {date} | {description}"
                ).pack(pady=2)
        else:
            ttk.Label(records_frame, text=self.text("No expense records.")).pack(pady=2)



    def show_add_income_window(self):
        self.current_screen = "add_income"
        self.clear_window()
        uid = self.current_user[0]

        title_label = ttk.Label(self.root,text=self.text("Add Income"),font=("Arial", 20, "bold"))
        title_label.pack(pady=25)

        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=20)

        ttk.Label(form_frame,text=self.text("Amount")).grid(row=0, column=0, padx=10, pady=10)
        amount_entry = ttk.Entry(form_frame, width=30)
        amount_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(form_frame,text=self.text("Category")).grid(row=1, column=0, padx=10, pady=10)
        categories = self.db.get_categories(uid,"income")
        category_names = [category[2] for category in categories]
        category_combo = ttk.Combobox(form_frame,values = category_names,state="readonly", width = 27)
        category_combo.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(form_frame,text=self.text("Date")).grid(row=2, column=0, padx=10, pady=10)
        date_entry = ttk.Entry(form_frame, width=30)
        date_entry.insert(0,"YYYY-MM-DD")
        date_entry.grid(row=2, column=1, padx=10, pady=10)

        ttk.Label(form_frame, text=self.text("Description")).grid(row=3, column=0, padx=10, pady=10)
        description_entry = ttk.Entry(form_frame, width=30)
        description_entry.grid(row=3, column=1, padx=10, pady=10)

        def save_income():
            try:
                selected_name = category_combo.get()
                selected_category = None
                for category in categories:
                    if category[2] == selected_name:
                        selected_category = category
                        break
                if selected_category is None:
                    raise ValidationError("Category must be selected.")
                cid = selected_category[0]

                amount, category_id, date, description = TransactionValidator.validate(amount_entry.get(), cid, date_entry.get(),description_entry.get())
                self.db.save_income(uid,category_id,amount,date,description)
                messagebox.showinfo(self.text("Success"),self.text("Income saved."))
                self.show_dashboard_window()

            except ValidationError as e:
                messagebox.showerror(self.text("Validation Error"),str(e))
        ttk.Button(self.root,text=self.text("Save"),command=save_income).pack(pady=10)
        ttk.Button(self.root,text=self.text("Cancel"),command = self.show_dashboard_window).pack(pady=5)

    def show_add_expense_window(self):
        self.current_screen = "add_expense"
        self.clear_window()

        uid = self.current_user[0]

        title_label = ttk.Label(self.root,text=self.text("Add Expense"),font=("Arial", 20, "bold"))
        title_label.pack(pady=25)

        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=20)

        ttk.Label(form_frame,text=self.text("Amount")).grid(row=0, column=0, padx=10, pady=10)
        amount_entry = ttk.Entry(form_frame, width=30)
        amount_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(form_frame,text=self.text("Category")).grid(row=1, column=0, padx=10, pady=10)
        categories = self.db.get_categories(uid,"expense")
        category_names = [category[2]for category in categories]

        category_combo = ttk.Combobox(form_frame, values = category_names, state="readonly", width = 27)
        category_combo.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(form_frame,text=self.text("Date")).grid(row=2, column=0, padx=10, pady=10)
        date_entry = ttk.Entry(form_frame, width=30)
        date_entry.insert(0,"YYYY-MM-DD")
        date_entry.grid(row=2, column=1, padx=10, pady=10)

        ttk.Label(form_frame,text=self.text("Description")).grid(row=3, column=0, padx=10, pady=10)
        description_entry = ttk.Entry(form_frame, width=30)
        description_entry.grid(row=3, column=1, padx=10, pady=10)

        def save_expense():
            try:
                selected_name = category_combo.get()
                selected_category = None
                for category in categories:
                    if category[2] == selected_name:
                        selected_category = category
                        break
                if selected_category is None:
                    raise ValidationError("Category must be selected.")
                cid = selected_category[0]

                amount, category_id, date, description = TransactionValidator.validate(amount_entry.get(), cid, date_entry.get(),description_entry.get())
                self.db.save_expense(uid,category_id,amount,date,description)
                messagebox.showinfo(self.text("Success"),self.text("Expense saved."))
                self.show_dashboard_window()
            except ValidationError as e:
                messagebox.showerror(self.text("Validation Error"),str(e))

        ttk.Button(self.root,text=self.text("Save"),command=save_expense).pack(pady=10)
        ttk.Button(self.root,text=self.text("Cancel"),command = self.show_dashboard_window).pack(pady=5)

    def show_category_window(self):
        self.current_screen = "categories"
        self.clear_window()

        uid = self.current_user[0]

        title_label = ttk.Label(self.root,text=self.text("Categories"),font=("Arial", 20, "bold"))
        title_label.pack(pady=20)

        ttk.Label(self.root,text=self.text("New Category"),font=("Arial", 12, "bold")).pack(pady=(10, 5))

        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=10)


        ttk.Label(form_frame,text=self.text("Category")).grid(row=0, column=0, padx=10, pady=10)

        category_name_entry = ttk.Entry(form_frame, width=30)
        category_name_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(form_frame,text=self.text("Type")).grid(row=1, column=0, padx=10, pady=10)
        type_combo = ttk.Combobox(form_frame, values = ["income","expense"], state="readonly", width = 27)
        type_combo.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(self.root, text=self.text("Existing Categories"), font=("Arial", 12, "bold")).pack(pady=(15, 5))

        list_frame = ttk.Frame(self.root)
        list_frame.pack(pady=15)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical")
        category_listbox = tk.Listbox(list_frame,width=50,height=8,yscrollcommand=scrollbar.set)
        scrollbar.config(command=category_listbox.yview)
        category_listbox.pack(side="left", fill="y")
        scrollbar.pack(side="right", fill="y")

        categories_data = []

        def load_categories():
            nonlocal categories_data

            category_listbox.delete(0, tk.END)
            categories_data = self.db.get_categories(uid)
            for category in categories_data:
                cid = category[0]
                name = category[2]
                category_type = category[3]

                category_listbox.insert(tk.END,f"{self.text(name)} ({self.text(category_type)})" )

        def add_category():
            try:
                name, category_type = CategoryValidator.validate(category_name_entry.get(), type_combo.get())
                if self.db.category_exists(uid,name,category_type):
                    messagebox.showerror(self.text("Error"),"Category already exists.")
                    return
                self.db.save_category(uid,name,category_type)
                messagebox.showinfo(self.text("Success"),self.text("Category saved."))

                category_name_entry.delete(0, tk.END)
                type_combo.set("")
                load_categories()
            except ValidationError as e:
                messagebox.showerror(self.text("Validation Error"),str(e))

        def delete_selected_category():
            selected_index = category_listbox.curselection() #????
            if not selected_index:
                messagebox.showerror(self.text("Error"),"Please select a category to delete.")
                return

            selected_category = categories_data[selected_index[0]]
            cid = selected_category[0]

            def confirm_delete_window():
                popup = tk.Toplevel(self.root)
                popup.title("Confirm Delete")
                popup.geometry("320x160")
                popup.transient(self.root)
                popup.grab_set()

                ttk.Label(popup, text=self.text("Confirm Delete"), font=("Arial", 12, "bold")).pack(pady=20)
                button_frame = ttk.Frame(popup)
                button_frame.pack(pady=10)

                def confirm_yes():
                    self.db.delete_category(cid)

                    messagebox.showinfo(self.text("Success"),self.text("Category deleted."))
                    popup.destroy()
                    load_categories()

                def confirm_no():
                    popup.destroy()

                ttk.Button(button_frame, text="Yes", command=confirm_yes).grid(row=0, column=0, padx=10)
                ttk.Button(button_frame, text="No", command=confirm_no).grid(row=0, column=1, padx=10)
                popup.wait_window()

            confirm_delete_window()

        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=10)

        ttk.Button(button_frame,text=self.text("Save"),command=add_category).grid(row=0, column=0, padx=10)
        ttk.Button(button_frame, text=self.text("Delete"),command = delete_selected_category).grid(row=0, column=1, padx=10)
        ttk.Button(button_frame, text=self.text("Cancel"), command=self.show_dashboard_window).grid(row=0, column=2, padx=10)

        load_categories()

        context_menu = tk.Menu(self.root, tearoff=0)
        context_menu.add_command(label="Delete Category", command=delete_selected_category)

        def show_context_menu(event):
            context_menu.tk_popup(event.x_root, event.y_root)

        category_listbox.bind("<<Button-2>>", show_context_menu)
        category_listbox.bind("<<Button-3>>", show_context_menu)

    def show_users_window(self):
        self.clear_window()

        title_label = ttk.Label(self.root, text=self.text("Registered Users"), font=("Arial", 20, "bold"))
        title_label.pack(pady=20)

        info_label = ttk.Label(
            self.root, 
            text=self.text("Right-click on a user to delete."))
        info_label.pack(pady=5)

        list_frame = ttk.Frame(self.root)
        list_frame.pack(pady=15)

        scrollbar = ttk.Scrollbar(list_frame, orient="vertical")

        users_listbox = tk.Listbox(list_frame, width=45, height=10, yscrollcommand=scrollbar.set)
        scrollbar.config(command=users_listbox.yview)
        users_listbox.pack(side="left", fill="both")
        scrollbar.pack(side="right", fill="y")

        users_data = []

        def load_users():
            nonlocal users_data

            users_listbox.delete(0, tk.END)
            users_data = self.db.get_all_users()

            for user in users_data:
                uid = user[0]
                username = user[1]
                users_listbox.insert(tk.END, username)

        def delete_selected_user():
            selected_index = users_listbox.curselection()

            if not selected_index:
                messagebox.showerror(
                    self.text("Error"),
                    self.text("Please select a user to delete.")
            )
                return

            selected_user = users_data[selected_index[0]]
            uid = selected_user[0]

            confirm_window = tk.Toplevel(self.root)
            confirm_window.title(self.text("Confirm Delete"))
            confirm_window.geometry("350x180")
            confirm_window.transient(self.root)
            confirm_window.grab_set()

            ttk.Label(
                confirm_window,
                text=self.text("Delete User"),
                font=("Arial", 14, "bold")
            ).pack(pady=15)

            ttk.Label(
                confirm_window,
                text=self.text("Are you sure you want to delete?")
            ).pack(pady=10)

            button_frame = ttk.Frame(confirm_window)
            button_frame.pack(pady=15)

            def confirm_yes():
                self.db.delete_user(uid)

                messagebox.showinfo(
                    self.text("Success"),
                    self.text(self.text("User deleted."))
                )

                confirm_window.destroy()

                if self.current_user and self.current_user[0] == uid:
                    self.current_user = None
                    self.show_login_window()
                else:
                    load_users()

            def confirm_no():
                confirm_window.destroy()

            ttk.Button(button_frame, text=self.text("Yes"), command=confirm_yes).grid(row=0, column=0, padx=10)
            ttk.Button(button_frame, text=self.text("No"), command=confirm_no).grid(row=0, column=1, padx=10)

        context_menu = tk.Menu(self.root, tearoff=False)
        context_menu.add_command(label=self.text("Delete User"), command=delete_selected_user)

        def show_context_menu(event):
            clicked_index = users_listbox.nearest(event.y)

            if clicked_index >= 0:
                users_listbox.selection_clear(0, tk.END)
                users_listbox.selection_set(clicked_index)
                users_listbox.activate(clicked_index)

                context_menu.tk_popup(event.x_root, event.y_root)

        users_listbox.bind("<Button-2>", show_context_menu)
        users_listbox.bind("<Button-3>", show_context_menu)

        ttk.Button(
            self.root,
            text=self.text("Cancel"),
            command=self.show_dashboard_window
        ).pack(pady=10)

        load_users()

    def show_reports_window(self):

        self.current_screen = "reports"
        self.clear_window()

        uid = self.current_user[0]

        title_label = ttk.Label(
            self.root,
            text=self.text("Reports"),
            font=("Arial", 20, "bold")
        )
        title_label.pack(pady=10)

        expense_data = self.db.get_expense_by_category(uid)
        income_data, monthly_expense_data = self.db.get_monthly_income_expense(uid)

        if not expense_data and not income_data and not monthly_expense_data:
            ttk.Label(
                self.root,
                text=self.text("No report data available.")
            ).pack(pady=20)

            ttk.Button(
                self.root,
                text=self.text("Back"),
                command=self.show_dashboard_window
            ).pack(pady=10)

            return

        # First chart: Expense by Category
        if expense_data:
            categories = [self.text(row[0]) for row in expense_data]
            amounts = [row[1] for row in expense_data]

            fig1, ax1 = plt.subplots(figsize=(4.5, 3.5))
            ax1.pie(
                amounts,
                labels=categories,
                autopct="%1.1f%%"
            )
            ax1.set_title(self.text("Expenses by Category"))

            canvas1 = FigureCanvasTkAgg(fig1, master=self.root)
            canvas1.draw()
            canvas1.get_tk_widget().pack(pady=5)

        # Second chart: Monthly Income and Expense
        all_months = sorted(
            set([row[0] for row in income_data] + [row[0] for row in monthly_expense_data])
        )

        income_dict = {row[0]: row[1] for row in income_data}
        expense_dict = {row[0]: row[1] for row in monthly_expense_data}

        income_values = [income_dict.get(month, 0) for month in all_months]
        expense_values = [expense_dict.get(month, 0) for month in all_months]

        if all_months:
            x_positions = range(len(all_months))

            fig2, ax2 = plt.subplots(figsize=(5.5, 3.5))

            ax2.bar(
                [x - 0.2 for x in x_positions],
                income_values,
                width=0.4,
                label=self.text("Income")
            )

            ax2.bar(
                [x + 0.2 for x in x_positions],
                expense_values,
                width=0.4,
                label=self.text("Expense")
            )

            ax2.set_xticks(list(x_positions))
            ax2.set_xticklabels(all_months)
            ax2.set_title(self.text("Monthly Income and Expense"))
            ax2.legend()

            canvas2 = FigureCanvasTkAgg(fig2, master=self.root)
            canvas2.draw()
            canvas2.get_tk_widget().pack(pady=5)

        ttk.Button(
            self.root,
            text=self.text("Back"),
            command=self.show_dashboard_window
        ).pack(pady=10)


if __name__ == "__main__":
    root = tk.Tk()
    app = FinanceApp(root)
    root.mainloop()




