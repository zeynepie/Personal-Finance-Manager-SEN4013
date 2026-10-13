import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt # pie chart & bar chart
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg # grapf in tkinter
import tkinter.font as tkfont # zoom

from finance_manager import FinanceDatabase, UserValidator, TransactionValidator, CategoryValidator ,ValidationError
from language_manager import LanguageManager # language options

try:
    import ttkbootstrap as tb
except ImportError:
    tb = None



class FinanceApp: # core class

    def __init__(self, root): # constructor --> root: ana pencere, FinanceApp rootu yöneten class

        self.root = root
        self.lang = LanguageManager()
        self.current_lang = self.lang.current_lang # dil yönetimi

        self.root.title(self.text("Personal Finance Manager")) # pencere başlığı (seçili dil ile)
        self.root.geometry("1100x900")
        self.current_screen = "login" # hangi ekranda olduğumuzun takibini yapar
        self.default_font_size = 12
        self.current_font_size = self.default_font_size
        self.apply_zoom()

        if tb:
            self.style = tb.Style(theme="darkly")
        else:
            self.style = ttk.Style()



      #  if tb:
      #     self.style = tb.Style("flatly")

        self.db = FinanceDatabase() # database object oluşturuluyor
        self.db.create_tables() # tablolar oluşturuluyor

        self.current_user = None # başlangıçta giriş yapmış kullanıcı yok
        self.create_menu() # menu bar oluşturuluyor

        # macOS klavye shortcuts
        self.root.bind("<Command-equal>", self.zoom_in_handler)
        self.root.bind("<Command-minus>", self.zoom_out_handler)
        self.root.bind("<Command-0>", self.reset_zoom_handler)

        self.show_login_window() # program run edilince direkt login window gösterilir



    def set_language(self, lang_code):

        # dil seçimi değiştiğinde çalışır

        self.lang.change_language(lang_code)
        self.current_lang = self.lang.current_lang

        # metin direkt değişmez aynı ekran tekrar oluşturulur

        # self.root.title(self.text("Personal Finance Manager"))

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

        # popup / secondary window

        about_window = tk.Toplevel(self.root) # ana pencereye bağlı ikinci pencere
        about_window.title("About")
        about_window.geometry("350x220")

        # self.text(...) ileseçilen dilde hakkında bilgisini gösterir
        ttk.Label(about_window,text=self.text("Personal Finance Manager"), font=("Arial",16,"bold")).pack(pady=15)
        ttk.Label(about_window,text=self.text("SEN4017 GUI Programming with Python Project")).pack(pady=5)
        ttk.Label(about_window,text=self.text("Developed by: Zeynep İrem Eker & Eylül Evci")).pack(pady=15)
        ttk.Button(about_window,text=self.text("Close"),command = about_window.destroy).pack(pady=10) # close ile secondary window kapanır ana pencereye döner



    def require_login(self, target_function):

        # bazı ekranlar için giriş zorunlu

        if self.current_user is None:
            messagebox.showerror("Error", "Please login first.")
            return

        target_function() # login varsa istenilen ekranı açar



    def create_menu(self):


        # ana menü bar
        menu_bar = tk.Menu(self.root)

        # file alt menü
        file_menu = tk.Menu(menu_bar, tearoff=False)
        file_menu.add_command(label=self.text("About"), command=self.show_about)
        file_menu.add_separator() # file alt menüsü içindeki seçeneklerin arasında çizgi ekler
        file_menu.add_command(label=self.text("Zoom In"), command=self.zoom_in, accelerator="Cmd+=")
        file_menu.add_command(label=self.text("Zoom Out"), command=self.zoom_out, accelerator="Cmd+-")
        file_menu.add_command(label=self.text("Reset Zoom"), command=self.reset_zoom, accelerator="Cmd+0")
        file_menu.add_separator()
        file_menu.add_command(label=self.text("Exit"), command=self.root.quit) # programı kapatır

        # theme alt menü
        theme_menu = tk.Menu(menu_bar, tearoff=0)
        theme_menu.add_command(label=self.text("Light Theme"), command=self.flatly_handler)
        theme_menu.add_command(label=self.text("Dark Theme"), command=self.darkly_handler)
        theme_menu.add_command(label=self.text("Green Theme"), command=self.minty_handler)
        theme_menu.add_command(label=self.text("Blue Theme"), command=self.cosmo_handler)

        # transaction alt menü
        transaction_menu = tk.Menu(menu_bar, tearoff=False)
        transaction_menu.add_command(label=self.text("Add Income"), command=lambda: self.require_login(self.show_add_income_window)) # add income ekranı
        transaction_menu.add_command(label=self.text("Add Expense"), command=lambda: self.require_login(self.show_add_expense_window)) # add expense ekranı

        # category alt menü --> category management ekranına gider
        category_menu = tk.Menu(menu_bar, tearoff=False)
        category_menu.add_command(label=self.text("Manage Categories"), command=lambda: self.require_login(self.show_category_window))

        # users_menu = tk.Menu(menu_bar, tearoff=False)
        # users_menu.add_command(label=self.text("Registered Users"), command=lambda: self.require_login(self.show_users_window))

        # language alt menü
        language_menu = tk.Menu(menu_bar, tearoff=False)
        language_menu.add_command(label="English", command=lambda: self.set_language("en"))
        language_menu.add_command(label="Türkçe", command=lambda: self.set_language("tr"))
        language_menu.add_command(label="Deutsch", command=lambda: self.set_language("de"))

        # reports alt menü
        reports_menu = tk.Menu(menu_bar, tearoff=False)
        reports_menu.add_command(label=self.text("Reports"), command=lambda: self.require_login(self.show_reports_window)) # report ekranı

        # ana menüye seçenekleri ekler ve seçili dile göre isimlerini belirler
        menu_bar.add_cascade(label=self.text("File"), menu=file_menu)
        menu_bar.add_cascade(label=self.text("Theme"), menu=theme_menu)
        menu_bar.add_cascade(label=self.text("Transaction"), menu=transaction_menu)
        menu_bar.add_cascade(label=self.text("Categories"), menu=category_menu)
        menu_bar.add_cascade(label=self.text("Language"), menu=language_menu)
        menu_bar.add_cascade(label=self.text("Reports"), menu=reports_menu)
        # menu_bar.add_cascade(label=self.text("Users"), menu=users_menu)

        self.root.config(menu=menu_bar) # menüyü ana pencereye bağlama



    def clear_window(self):

        # eski ekranlardan kalanları temizliyor

            self.root.unbind("<Return>")
            self.root.unbind("<Motion>")

        # ana pencere içindeki eski widgetları silmek için:
            for widget in self.root.winfo_children():
                if not isinstance(widget, tk.Menu): # ana menüye dokunmaz
                    widget.destroy()
            self.create_menu() # dil ve theme göre güncellemek için yeniden oluşturuluyor



    def text(self, text):

        # çeviri için shortcut -- self.text() kullanını sağlıyor
        return self.lang.get_text(text)



    def apply_zoom(self):

        # tkinter default fontunu güncelliyor
        default_font = tkfont.nametofont("TkDefaultFont")
        default_font.configure(size=self.current_font_size)

        text_font = tkfont.nametofont("TkTextFont") # text için aynı şey yapılıyor
        text_font.configure(size=self.current_font_size)

        menu_font = tkfont.nametofont("TkMenuFont") # menu için aynı şey yapılıyor
        menu_font.configure(size=self.current_font_size)



    def zoom_in(self):

        # current font +1 yapıyor
        self.current_font_size +=1
        self.apply_zoom()


    def zoom_out(self):

        # current font -1 yapıyor font 8'den büyükse
        if self.current_font_size > 8:
            self.current_font_size -= 1
            self.apply_zoom()


    def reset_zoom(self):

        # current fontu default haline döndürüyor
        self.current_font_size = self.default_font_size
        self.apply_zoom()


    def zoom_in_handler(self, event):

        self.zoom_in()


    def zoom_out_handler(self, event):

        self.zoom_out()


    def reset_zoom_handler(self, event):

        self.reset_zoom()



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



    def show_login_window(self):

        # created the login window
        # parent = self.root

        self.current_screen="login" # current ekranı login yapar
        self.clear_window() # eski ekranı temizler

        title_label = ttk.Label(self.root, text=self.text("Personal Finance Manager"), font=("Arial", 20, "bold"))
        title_label.pack(pady=25)

        # language seçimi için bir frame oluşturup
        language_frame = ttk.Frame(self.root) # language selection
        language_frame.pack(pady=5)

        # içine başlık ve açılır seçim kutusu koyuyoruz
        ttk.Label(language_frame,text=self.text("Language")).grid(row=0, column=0, padx=5)
        language_combo = ttk.Combobox(language_frame, values=["en", "tr", "de","fr"], state="readonly", width=10)
        language_combo.set(self.current_lang) # comboboxta seçilen değer current_lang eşitlenir
        language_combo.grid(row=0, column=1, padx=5)

        def change_language(event):

            selected_lang = language_combo.get() # seçilmiş dil combobox seçimine eşitlenir
            self.set_language(selected_lang) # ekran dili seçilmiş dile ayarlanır

        language_combo.bind("<<ComboboxSelected>>", change_language) # combobox seçimi değişince changelanguage çağırılır

        # kullanıcı adı ve şifre için bir frame
        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=30)

        # username için label
        ttk.Label(form_frame,text=self.text("Username")).grid(row=0, column=0, padx=10, pady=10)

        # variable tracing için
        username_var = tk.StringVar()
        password_var = tk.StringVar()

        # kullanıcıdan input alacak kutular (entry) ekleniyor ve yerleştiriliyor
        username_entry = ttk.Entry(form_frame, width=30, textvariable=username_var)
        username_entry.grid(row=0, column=1, padx=10, pady=10)

        # password için label
        ttk.Label(form_frame,text=self.text("Password")).grid(row=1, column=0, padx=10, pady=10)

        password_entry = ttk.Entry(form_frame, width=30, show="*", textvariable=password_var)
        password_entry.grid(row=1, column=1, padx=10, pady=10)

        status_var = tk.StringVar(value="")


        def trace_input(*args):

            # iki entryde de bir değer giriliyse -- ready to login yazıyor
            if username_var.get() and password_var.get():
                status_var.set(self.text("Ready to Login")) # anlık mesaj veriyor
            else:
                status_var.set(self.text("Please enter username and password"))

        username_var.trace_add("write", trace_input)
        password_var.trace_add("write", trace_input)

        ttk.Label(self.root, textvariable=status_var).pack(pady=5)

        def login():
            try: # inputları kontrol eder conditionları sağlıyor mu diye
                username, password = UserValidator.validate_login(
                    username_entry.get(),
                    password_entry.get()
                )

                user = self.db.get_user(username, password)

                if user is None: # user yoksa hata mesajı verir
                    messagebox.showerror(
                        self.text("Error"),
                        self.text("Invalid username or password."),
                        parent=self.root)
                    return

                # user bulunursa o an aktif kullanıcı olarak saklanır ve succes mesajı alır
                self.current_user = user

                messagebox.showinfo(
                    "Success",
                    "Login successful.",
                    parent=self.root
                )

                self.show_dashboard_window() # dashboard ekranı açılır

            except ValidationError as e: # error message veriyor
                messagebox.showerror(self.text("Validation Error"), self.text(str(e)))

        self.root.bind("<Return>", lambda event: login()) # entera basınca login butonu gibi çalışır

        ttk.Button(self.root, text=self.text("Login"), command=login).pack(pady=10) # login işlemini gerçekleştiren buton ekler
        ttk.Button(self.root, text=self.text("Register"), command=self.show_register_window).pack(pady=5) # register ekranını açan buton ekler



    def show_register_window(self):


        self.current_screen = "register" # current screen register yapılıyor
        self.clear_window() # eski ekranı temizler

        title_label = ttk.Label(self.root, text=self.text("Register"), font=("Arial", 20, "bold"))
        title_label.pack(pady=25)

        # user inputlari için frame oluşturur
        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=20)

        ttk.Label(form_frame, text=self.text("Username")).grid(row=0, column=0, padx=10, pady=10)

        username_entry = ttk.Entry(form_frame, width=30)
        username_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(form_frame, text=self.text("Password")).grid(row=1, column=0, padx=10, pady=10)


        password_entry = ttk.Entry(form_frame, width=30, show="*")
        password_entry.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(form_frame, text=self.text("Confirm Password")).grid(row=2, column=0, padx=10, pady=10)

        confirm_entry = ttk.Entry(form_frame, width=30, show="*")
        confirm_entry.grid(row=2, column=1, padx=10, pady=10)


        def register():

            try: # inputları kontrol eder
                username, password = UserValidator.validate_register(
                    username_entry.get(),
                    password_entry.get(),
                    confirm_entry.get()
                )

                if self.db.username_exists(username):
                    messagebox.showerror(
                        self.text("Error"),
                        "Username already exists.",
                        parent=self.root
                    )
                    return



                self.db.save_user(username, password)

                user = self.db.get_user(username, password)
                uid = user[0]

                self.db.create_default_categories(uid)

                messagebox.showinfo(
                    self.text("Success"),
                    self.text("Registration successful."),
                    parent=self.root
                )

                self.show_login_window()

            except ValidationError as e:
                messagebox.showerror(
                    self.text("Validation Error"),
                    self.text(str(e)),
                    parent=self.root
                )


        def register_handler(event):
            register()

        self.root.bind("<Return>",register_handler)

        ttk.Button(self.root,text=self.text("Register"),command=register).pack(pady=10) # register işlemini yapar buton
        ttk.Button(self.root,text=self.text("Cancel"),command = self.show_login_window).pack(pady=5) # login ekranına dönen buton



    def show_dashboard_window(self):


        self.current_screen = "dashboard" # current window dashboard yapar
        self.clear_window() # eski ekranı temizler

        uid = self.current_user[0] # giriş yapan kullanıcının ID'si
        username = self.current_user[1] # giriş yapan kullanıcının username'i

        # dashboard ekranına başlık ekler
        title_label = ttk.Label(self.root, text=f"{self.text('Dashboard')} - {username}", font=("Arial", 20, "bold"))
        title_label.pack(pady=25)

        # dashboard summary buradan gelir
        # SELECT SUM(amount) FROM Income/Expense WHERE uid = ? yapar:
        total_income = self.db.get_total_income(uid) # finance manager içinden giriş yapman userın total income bilgisi
        total_expense = self.db.get_total_expenses(uid) # finance manager içinden giriş yapman userın total expense bilgisi
        balance = self.db.get_balance(uid) # finance manager içinden giriş yapman userın balance bilgisi

        # dashboard ekranına özet için frame ekler
        summary_frame = ttk.LabelFrame(self.root,text=self.text("Summary"))
        summary_frame.pack(pady=20, padx=30, fill="x")

        # summary frame içine Total Income başlığı ile kullanıcının total income bilgisini ekler
        income_label = ttk.Label(summary_frame,text=f"{self.text('Total Income')}: {total_income:.2f}")
        income_label.pack(pady=8)

        # summary frame içine Total Expense başlığı ile kullanıcının total expense bilgisini ekler
        expense_label = ttk.Label(summary_frame, text=f"{self.text('Total Expense')}: {total_expense:.2f}")
        expense_label.pack(pady=8)

        # summary frame içine Balance başlığı ile kullanıcının balance bilgisini ekler
        balance_label = ttk.Label(summary_frame, text=f"{self.text('Balance')}: {balance:.2f}")
        balance_label.pack(pady=8)

        # transaction işlemleri için buton frame ekler
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=30)

        # Add Income/Esxpense, Categories ve Logout seçenekleri için buton oluşturur ve buton frame içine ekler
        ttk.Button(button_frame, text=self.text("Add Income"), command=self.show_add_income_window).grid(row=0, column=0,padx=10,pady=10) # add income ekranını açan buton
        ttk.Button(button_frame, text=self.text("Add Expense"), command=self.show_add_expense_window).grid(row=0, column=1, padx=10,pady=10) # add expense ekranını açan buton
        ttk.Button(button_frame, text=self.text("Categories"), command=self.show_category_window).grid(row=1, column=0,padx=10, pady=10) # categories ekranını açan buton
        ttk.Button(button_frame, text=self.text("Logout"), command=self.show_login_window).grid(row=1, column=1, padx=10, pady=10) # # login ekranını açan buton / hesaptan çıkış

        # recent transactions için frame ekler
        records_frame = ttk.LabelFrame(self.root, text=self.text("Recent Transactions"))
        records_frame.pack(pady=10, padx=30, fill="x")

        # giriş yapan kullanıcının income ve expense işlemlerini databaseden çeker
        income_records = self.db.get_income(uid)
        expense_records = self.db.get_expenses(uid)

        # Income adını ekler
        ttk.Label(records_frame, text=self.text("Income Records"), font=("Arial", 12, "bold")).pack(pady=5)

        if income_records: # income işlem geçmişi boş mu diye bakıyor
            for income in income_records[-5:]: # son 5 income işlemini listeler
                iid, category, amount, date, description = income # tuple unpacking
                ttk.Label( records_frame, text=f"{self.text(category)} | {amount:.2f} | {date} | {description}").pack(pady=2) # her income için bir label
        else:
            ttk.Label(records_frame, text=self.text("No income records.")).pack(pady=2)

        ttk.Label(records_frame, text=self.text("Expense Records"), font=("Arial", 12, "bold")).pack(pady=5)


        if expense_records: # expense işlem geçmişi boş mu diye bakıyor
            for expense in expense_records [-5:]: # son 5 expense işlemini listeler
                eid, category, amount, date, description = expense
                ttk.Label(records_frame, text=f"{self.text(category)} | {amount:.2f} | {date} | {description}").pack(pady=2)
        else:
            ttk.Label(records_frame, text=self.text("No expense records.")).pack(pady=2)



    def show_add_income_window(self):

        self.current_screen = "add_income" # current ekranı add income yapar
        self.clear_window() # eski ekranı temizler

        uid = self.current_user[0] # işlem kaydı giriş yapan kullanıcıya ait yapılır

        # ekrana label ekler
        title_label = ttk.Label(self.root, text=self.text("Add Income"), font=("Arial", 20, "bold"))
        title_label.pack(pady=25)

        # kullanıcıdan alınacak inputlar için form frame ekler
        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=20)

        # form frame içine alınacak inputların labellarını ve inputu alabilme için entryleri yerleştirir
        ttk.Label(form_frame, text=self.text("Amount")).grid(row=0, column=0, padx=10, pady=10) # row 0 yani ilk amount soruyor
        amount_entry = ttk.Entry(form_frame, width=30)
        amount_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(form_frame, text=self.text("Category")).grid(row=1, column=0, padx=10, pady=10) # row 1, amount altında
        categories = self.db.get_categories(uid,"income")
        category_names = [category[2] for category in categories] # income categorylerini listeler
        category_combo = ttk.Combobox(form_frame, values = category_names, state="readonly", width = 27) # bu categoryleri combobox ile seçtirir
        category_combo.grid(row=1, column=1, padx=10, pady=10)

        # income işlemi için tarih ister
        ttk.Label(form_frame, text=self.text("Date")).grid(row=2, column=0, padx=10, pady=10)
        date_entry = ttk.Entry(form_frame, width=30)
        date_entry.insert(0,"YYYY-MM-DD")
        date_entry.grid(row=2, column=1, padx=10, pady=10)

        ttk.Label(form_frame, text=self.text("Description")).grid(row=3, column=0, padx=10, pady=10)
        description_entry = ttk.Entry(form_frame, width=30)
        description_entry.grid(row=3, column=1, padx=10, pady=10)


        def save_income(): # insert into Income (uid, cid, amount, description) işlemini yapar

            try:
                selected_name = category_combo.get() # seçilen category adı alınır
                selected_category = None
                for category in categories: # (cid, uid, name, type) -- name control
                    if category[2] == selected_name: # seçilen category adında gerçek tuple bulunur
                        selected_category = category # eşleşme olursa seçilen category içine kayır eder
                        break

                if selected_category is None: # category seçilmiş mi bakar
                    raise ValidationError("Category must be selected.")

                cid = selected_category[0] # seçilen categorynin cid saklıyoruz

                # self.db --> FinanaceDatabase nesnesi
                amount, category_id, date, description = TransactionValidator.validate(amount_entry.get(), cid, date_entry.get(),description_entry.get())
                self.db.save_income(uid,category_id,amount,date,description) # valisation geçmiş veriyi database kaydeder
                messagebox.showinfo(self.text("Success"),self.text("Income saved."), parent=self.root) # başarılı kayıt olur
                self.show_dashboard_window() # dashboard ekranına döner

            except ValidationError as e:
                messagebox.showerror(
                    self.text("Validation Error"),
                    str(e),
                    parent=self.root
                )

        ttk.Button(self.root,text=self.text("Save"),command=save_income).pack(pady=10) # save income fonksionunu çalıştıran buton
        ttk.Button(self.root,text=self.text("Cancel"),command = self.show_dashboard_window).pack(pady=5) # income ekleme işlemi cancel eden ve dashboard ekranına dönen buton



    def show_add_expense_window(self):

        self.current_screen = "add_expense" # current ekranı add expense yapar
        self.clear_window() # eski ekranı temizler

        uid = self.current_user[0] # işlem kaydı giriş yapan kullanıcıya ait yapılır

        # ekrana label ekler
        title_label = ttk.Label(self.root, text=self.text("Add Expense"), font=("Arial", 20, "bold"))
        title_label.pack(pady=25)

        # kullanıcıdan alınacak inputlar için form frame ekler
        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=20)

        ttk.Label(form_frame, text=self.text("Amount")).grid(row=0, column=0, padx=10, pady=10)
        amount_entry = ttk.Entry(form_frame, width=30)
        amount_entry.grid(row=0, column=1, padx=10, pady=10)

        ttk.Label(form_frame, text=self.text("Category")).grid(row=1, column=0, padx=10, pady=10)
        categories = self.db.get_categories(uid,"expense")
        category_names = [category[2]for category in categories]

        category_combo = ttk.Combobox(form_frame, values = category_names, state="readonly", width = 27)
        category_combo.grid(row=1, column=1, padx=10, pady=10)

        ttk.Label(form_frame, text=self.text("Date")).grid(row=2, column=0, padx=10, pady=10)
        date_entry = ttk.Entry(form_frame, width=30)
        date_entry.insert(0,"YYYY-MM-DD")
        date_entry.grid(row=2, column=1, padx=10, pady=10)

        ttk.Label(form_frame, text=self.text("Description")).grid(row=3, column=0, padx=10, pady=10)
        description_entry = ttk.Entry(form_frame, width=30)
        description_entry.grid(row=3, column=1, padx=10, pady=10)


        def save_expense(): # insert into Expense (eid, cid, amount, description) işlemini yapar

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
                messagebox.showinfo(self.text("Success"),self.text("Expense saved."), parent=self.root)
                self.show_dashboard_window()

            except ValidationError as e:
                messagebox.showerror(self.text("Validation Error"),str(e),parent=self.root)

        ttk.Button(self.root,text=self.text("Save"),command=save_expense).pack(pady=10)
        ttk.Button(self.root,text=self.text("Cancel"),command = self.show_dashboard_window).pack(pady=5)



    def show_category_window(self):

        self.current_screen = "categories" # current ekranı categories yapar
        self.clear_window() # eski ekranı temizler

        # current_user = (uid, name, password)
        uid = self.current_user[0] # giriş yapan kullanıcının ID alır

        # ekrana label ekler
        title_label = ttk.Label(self.root, text=self.text("Categories"), font=("Arial", 20, "bold"))
        title_label.pack(pady=20)

        # yeni kategori eklenecek yerin başlığı
        ttk.Label(self.root, text=self.text("New Category"), font=("Arial", 12, "bold")).pack(pady=(10, 5))

        # userdan alınacak input için form frame ekler --- layout daha düzenli
        # category entry, type combobox aynı frame içine
        form_frame = ttk.Frame(self.root)
        form_frame.pack(pady=10)

        # formdaki category yazısı
        ttk.Label(form_frame, text=self.text("Category")).grid(row=0, column=0, padx=10, pady=10)

        # yeni category için input alanı
        category_name_entry = ttk.Entry(form_frame, width=30)
        category_name_entry.grid(row=0, column=1, padx=10, pady=10)

        # category type için combobox: Income/Expense
        ttk.Label(form_frame, text=self.text("Type")).grid(row=1, column=0, padx=10, pady=10)
        type_combo = ttk.Combobox(form_frame, values = ["income","expense"], state="readonly", width = 27) # readonly sayesinde Income/Expense dışı bir şey yazılmaz
        type_combo.grid(row=1, column=1, padx=10, pady=10)

        # giriş yapmış kullanıcıya kayıtlı olan categorylerin başlığı
        ttk.Label(self.root, text=self.text("Existing Categories"), font=("Arial", 12, "bold")).pack(pady=(15, 5))

        # kayıtlı categorylerin yerleşeceği list frame
        list_frame = ttk.Frame(self.root)
        list_frame.pack(pady=15)

        # list frame içine dikey scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical")
        category_listbox = tk.Listbox(list_frame, width=50, height=8, yscrollcommand=scrollbar.set) # mevcut category listesi
        scrollbar.config(command = category_listbox.yview) # scrollbar hareket edince listbox da eder
        category_listbox.pack(side= "left", fill="y") # listbox sola yerleşir list frame içinde ve dikey alanı doldurur
        scrollbar.pack(side= "right", fill="y") # scrollbar sağa yerleşir list frame içinde ve dikey alanı doldurur

        categories_data = [] # databaseden gelen categories verilerini saklar tuple halinde


        def load_categories():

            # kategorileri databaseden çekip Listboxa doldurur

            nonlocal categories_data # yukardaki kullanabilir ama tekrar atama yapılacak

            category_listbox.delete(0, tk.END) # listbox ic1inden eski kayıtları temizler
            categories_data = self.db.get_categories(uid) # giriş yapmış kullanıcının kategorilerini çeker
            # SELECT * FROM Categories WHERE uid = ? AND type = ? çalışır

            for category in categories_data:

                # tupledan değerleri çıkarır
                cid = category[0]
                name = category[2]
                category_type = category[3]


                # kategoriyi Listbox sonuna ekler
                category_listbox.insert(tk.END,f"{self.text(name)} ({self.text(category_type)})" )


        def add_category():

            # save butonu ile çalışır

            try:

                name, category_type = CategoryValidator.validate(category_name_entry.get(), type_combo.get())

                if self.db.category_exists(uid,name,category_type): # aynı kullanıcı ayniı tyoeda aynı category daha önce var mı
                    messagebox.showerror(self.text("Error"),"Category already exists." ,parent=self.root)
                    return

                self.db.save_category(uid,name,category_type) # yoksa kaydediyor yeniyi
                messagebox.showinfo(self.text("Success"),self.text("Category saved.") ,parent=self.root) # success message

                category_name_entry.delete(0, tk.END) # entry içindeki yazıyı temizler
                type_combo.set("") # type seçimini sıfırlar
                load_categories() # listeyi yine databaseden çeker, guu4nceller

            except ValidationError as e:
                messagebox.showerror(self.text("Validation Error"),str(e),parent=self.root)


        def delete_selected_category():

            # delete butonu veya context menuye basınca açılır

            selected_index = category_listbox.curselection() # listboxta seçili olan satırın indexini alır

            if not selected_index: # category seçilmiş mi kontrol eder
                messagebox.showerror(self.text("Error"),"Please select a category to delete.",parent=self.root)
                return

            selected_category = categories_data[selected_index[0]] # seçili indexe denk gelen category tuple alır
            cid = selected_category[0] # categorynin ID tutar


            def confirm_delete_window():

                popup = tk.Toplevel(self.root) # küçük secondary ekran çıkar
                popup.title("Confirm Delete")
                popup.geometry("320x160")
                popup.transient(self.root) # ana pencereye bağlı / child
                popup.grab_set() # popup açıkken ana pencere ile etkileşime girilmez

                ttk.Label(popup, text=self.text("Confirm Delete"), font=("Arial", 12, "bold")).pack(pady=20)
                button_frame = ttk.Frame(popup)
                button_frame.pack(pady=10)


                def confirm_yes():

                    self.db.delete_category(cid)
                    # DELETE FROM Categories WHERE cid = ? ile çalışır

                    messagebox.showinfo(self.text("Success"), self.text("Category deleted."), parent=popup)
                    popup.destroy() # secondary ekran kapanır category silinir
                    load_categories() # silinmiş haliyle categpry list databaseden çekilir


                def confirm_no():

                    popup.destroy() # silme işlemi olmadan secondary ekran kapanır

                ttk.Button(button_frame, text="Yes", command=confirm_yes).grid(row=0, column=0, padx=10) # confirm yes çalıştıran buton
                ttk.Button(button_frame, text="No", command=confirm_no).grid(row=0, column=1, padx=10)  # confirm no çalıştıran buton
                popup.wait_window() # popup kapanana kadar bekler

            confirm_delete_window() # delete_selected_category içinde popup fonksiyonu çağırır

        # save, delete ve cancel butonları düzenli dursun diye frame
        button_frame = ttk.Frame(self.root)
        button_frame.pack(pady=10)

        ttk.Button(button_frame, text=self.text("Save"), command = add_category).grid(row=0, column=0, padx=10) # add category çağıran buton
        ttk.Button(button_frame, text=self.text("Delete"),command = delete_selected_category).grid(row=0, column=1, padx=10) # seçili kategoriyi silme işlemini başlatan buton
        ttk.Button(button_frame, text=self.text("Cancel"), command = self.show_dashboard_window).grid(row=0, column=2, padx=10) # dashboard ekranına dönen buton

        load_categories() # category ekranı açıldığında mevcut kategorileri databaseden listboxa doldrur

        # sağ tık menüsü
        context_menu = tk.Menu(self.root, tearoff=0)
        context_menu.add_command(label="Delete Category", command=delete_selected_category)


        def show_context_menu(event):

            # sağ tık yapılan yerde context menüyü gösterir

            context_menu.tk_popup(event.x_root, event.y_root)

        # ufak düzeltme << >> yerine <>
        category_listbox.bind("<Button-2>", show_context_menu)
        category_listbox.bind("<Button-3>", show_context_menu)



    def show_users_window(self):

        self.clear_window() # eski ekranı temizler

        title_label = ttk.Label(self.root, text=self.text("Registered Users"), font=("Arial", 20, "bold"))
        title_label.pack(pady=20)

        info_label = ttk.Label(self.root, text=self.text("Right-click on a user to delete."))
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

        ttk.Button(self.root, text=self.text("Cancel"), command = self.show_dashboard_window).pack(pady=10)

        load_users()



    def show_reports_window(self):

        self.current_screen = "reports" # current ekranı reports yapar
        self.clear_window() # eski ekranı temizler

        uid = self.current_user[0] # giriş yapan kullanıcının ID alır

        title_label = ttk.Label(self.root, text=self.text("Reports"), font=("Arial", 20, "bold"))
        title_label.pack(pady=10)

        # expense işlemleri kategori ile gruplayan fonksiyon ile datayı databaseden alır
        expense_data = self.db.get_expense_by_category(uid) # pie chart
        income_data, monthly_expense_data = self.db.get_monthly_income_expense(uid) # bar chart

        if not expense_data and not income_data and not monthly_expense_data: # veri yoksa mesaj göster

            ttk.Label(self.root, text=self.text("No report data available.")).pack(pady=20)
            ttk.Button(self.root, text=self.text("Back"),command = self.show_dashboard_window).pack(pady=10)

            return


        # First chart: Expense by Category
        if expense_data:

            categories = [self.text(row[0]) for row in expense_data] # kategori adlarini alir
            amounts = [row[1] for row in expense_data] # amount değerlerini alir

            fig1, ax1 = plt.subplots(figsize=(4.5, 3.5)) # figure ve axes oluşturur
            ax1.pie(amounts, labels=categories, autopct="%1.1f%%") # pie chart oluşturur
            ax1.set_title(self.text("Expenses by Category"))

            canvas1 = FigureCanvasTkAgg(fig1, master=self.root) # grafiği tkinter widgeta çevirir
            canvas1.draw() # grafiği çizer
            canvas1.get_tk_widget().pack(pady=5) # yerleştirir


        # Second chart: Monthly Income and Expense
        all_months = sorted(
            set([row[0] for row in income_data] + [row[0] for row in monthly_expense_data])
        ) # income/expense aylarini alir ve siralar

        income_dict = {row[0]: row[1] for row in income_data} # income verisi -- dictionary oluşturur
        expense_dict = {row[0]: row[1] for row in monthly_expense_data} # expense için aynı şey

        # her ay için income/expense değeri oluşturur
        income_values = [income_dict.get(month, 0) for month in all_months]
        expense_values = [expense_dict.get(month, 0) for month in all_months]

        if all_months:
            x_positions = range(len(all_months)) # her ay içi x ekseninde pozisyon
            fig2, ax2 = plt.subplots(figsize=(5.5, 3.5)) # yeni figure ve axes

            # barları çizer
            ax2.bar([x - 0.2 for x in x_positions],income_values,width=0.4,label=self.text("Income"))
            ax2.bar([x + 0.2 for x in x_positions],expense_values,width=0.4,label=self.text("Expense"))

            ax2.set_xticks(list(x_positions)) # tick noktalarını ayarlar x ekseninde
            ax2.set_xticklabels(all_months) # bu noktalara ay isimlerini koyar
            ax2.set_title(self.text("Monthly Income and Expense"))
            ax2.legend() # Income / Expense açıklaması görülür

            canvas2 = FigureCanvasTkAgg(fig2, master=self.root)
            canvas2.draw()
            canvas2.get_tk_widget().pack(pady=5)

        ttk.Button(self.root, text=self.text("Back"), command=self.show_dashboard_window).pack(pady=10)



if __name__ == "__main__":

    root = tk.Tk()
    app = FinanceApp(root)
    root.mainloop()




