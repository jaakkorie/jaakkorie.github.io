import tkinter as tk
from tkinter import ttk, messagebox
from database.db_manager import DBManager


class BaseFrame(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.db = controller.db

    def render_content(self):
        
        pass

    def clear_frame(self):
        
        for widget in self.winfo_children():
            widget.destroy()


class StudentFrame(BaseFrame):
    def render_content(self):
        self.clear_frame()
        tk.Label(self, text=f"Dashboard Mahasiswa: {self.controller.user_name}", font=("Arial", 14, "bold")).pack(pady=10)
        
        columns = ("Matkul", "Sesi", "Status")
        tree = ttk.Treeview(self, columns=columns, show="headings")
        for col in columns: tree.heading(col, text=col)
        tree.pack(fill=tk.BOTH, expand=True, padx=20)

        
        records = self.db.get_student_attendance(self.controller.user_id)
        for row in records:
            tree.insert("", tk.END, values=(row[0], row[1], row[2]))
            
        tk.Button(self, text="Logout", command=self.controller.show_login).pack(pady=10)


class LecturerFrame(BaseFrame):
    def render_content(self):
        self.clear_frame()
        tk.Label(self, text=f"Dashboard Dosen: {self.controller.user_name}", font=("Arial", 14, "bold")).pack(pady=10)
        
        
        top_frame = tk.Frame(self)
        top_frame.pack(pady=5)
        
        tk.Label(top_frame, text="Pilih Kelas:").grid(row=0, column=0)
        classes = self.db.get_lecturer_classes(self.controller.user_id)
        self.class_dict = {c[1]: c[0] for c in classes}
        
        self.class_var = tk.StringVar()
        if classes:
            self.class_var.set(classes[0][1])
            cb = ttk.Combobox(top_frame, textvariable=self.class_var, values=list(self.class_dict.keys()))
            cb.grid(row=0, column=1, padx=5)
            cb.bind("<<ComboboxSelected>>", lambda e: self.load_students())

        tk.Label(top_frame, text="Sesi:").grid(row=0, column=2)
        self.ent_session = tk.Entry(top_frame, width=5)
        self.ent_session.grid(row=0, column=3, padx=5)

        
        self.student_list_frame = tk.Frame(self)
        self.student_list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        tk.Button(self, text="Submit Absensi", command=self.submit).pack(pady=5)
        tk.Button(self, text="Logout", command=self.controller.show_login).pack(pady=5)
        
        if classes: self.load_students()

    def load_students(self):
        for w in self.student_list_frame.winfo_children(): w.destroy()
        
        class_id = self.class_dict[self.class_var.get()]
        students = self.db.get_students_in_class(class_id)
        self.attendance_vars = {}

        
        for idx, std in enumerate(students):
            tk.Label(self.student_list_frame, text=f"{std[0]} - {std[1]}").grid(row=idx, column=0, sticky="w")
            var = tk.StringVar(value="Hadir")
            self.attendance_vars[std[0]] = var
            tk.Radiobutton(self.student_list_frame, text="Hadir", variable=var, value="Hadir").grid(row=idx, column=1)
            tk.Radiobutton(self.student_list_frame, text="Izin/Tidak", variable=var, value="Tidak Hadir").grid(row=idx, column=2)

    def submit(self):
        try:
            sid = int(self.ent_session.get())
            class_id = self.class_dict[self.class_var.get()]
            data = {uid: var.get() for uid, var in self.attendance_vars.items()}
            if self.db.submit_attendance(class_id, sid, data):
                messagebox.showinfo("Sukses", "Data tersimpan")
        except:
            messagebox.showerror("Error", "Cek input sesi")


class AttendanceApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sistem Absensi OOP")
        self.geometry("700x550")
        self.db = DBManager()
        self.user_id = None
        self.user_name = None
        
        
        self.main_container = tk.Frame(self)
        self.main_container.pack(fill="both", expand=True)
        
        self.show_login()

    def show_login(self):
        
        for widget in self.main_container.winfo_children():
            widget.destroy()
            
        frame = tk.Frame(self.main_container)
        frame.pack(pady=100)
        
        tk.Label(frame, text="LOGIN SYSTEM", font=("Arial", 16, "bold")).grid(row=0, columnspan=2, pady=20)
        tk.Label(frame, text="ID:").grid(row=1, column=0)
        ent_id = tk.Entry(frame)
        ent_id.grid(row=1, column=1, pady=5)
        
        tk.Label(frame, text="Password:").grid(row=2, column=0)
        ent_pw = tk.Entry(frame, show="*")
        ent_pw.grid(row=2, column=1, pady=5)

        def do_login():
            user = self.db.login_user(ent_id.get(), ent_pw.get())
            if user:
                self.user_name, role = user[0], user[1]
                self.user_id = ent_id.get()
                self.switch_page(role)
            else:
                messagebox.showerror("Gagal", "User tidak ditemukan")

        tk.Button(frame, text="Masuk", command=do_login, width=15).grid(row=3, columnspan=2, pady=20)

    def switch_page(self, role):
        
        for widget in self.main_container.winfo_children():
            widget.destroy()
        
        
        if role == 'Mahasiswa':
            page = StudentFrame(self.main_container, self)
        else:
            page = LecturerFrame(self.main_container, self)
            
        page.pack(fill="both", expand=True)
        page.render_content() 