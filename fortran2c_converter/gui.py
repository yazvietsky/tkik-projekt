import customtkinter as ctk
from tkinter import filedialog
import subprocess
import sys
import os

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

ctk.set_widget_scaling(1.25) 
ctk.set_window_scaling(1.25)

class FortranCompilerGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Fortran to C Converter")
        self.geometry("900x680")
        self.minsize(800, 600)
        self.resizable(True, True)

        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True, padx=30, pady=30)

        self.header = ctk.CTkLabel(
            self.main_container, 
            text="Fortran90 ➡️ C Compiler", 
            font=ctk.CTkFont(size=28, weight="bold")
        )
        self.header.pack(pady=(0, 25))

        self.files_frame = ctk.CTkFrame(self.main_container)
        self.files_frame.pack(pady=15, fill="x")
        
        self.files_frame.columnconfigure(1, weight=1)

        self.lbl_input = ctk.CTkLabel(
            self.files_frame, 
            text="Plik wejściowy (.f90):", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.lbl_input.grid(row=0, column=0, padx=20, pady=(25, 10), sticky="w")
        
        self.ent_input = ctk.CTkEntry(
            self.files_frame, 
            height=42,
            font=ctk.CTkFont(size=15),
            placeholder_text="Wybierz plik źródłowy Fortran..."
        )
        self.ent_input.grid(row=0, column=1, padx=10, pady=(25, 10), sticky="ew")
        
        self.btn_browse_in = ctk.CTkButton(
            self.files_frame, 
            text="Przeglądaj", 
            height=42,
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self.browse_input
        )
        self.btn_browse_in.grid(row=0, column=2, padx=20, pady=(25, 10))

        self.lbl_output = ctk.CTkLabel(
            self.files_frame, 
            text="Plik wyjściowy (.c):", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.lbl_output.grid(row=1, column=0, padx=20, pady=(10, 25), sticky="w")
        
        self.ent_output = ctk.CTkEntry(
            self.files_frame, 
            height=42,
            font=ctk.CTkFont(size=15),
            placeholder_text="Gdzie zapisać plik w C..."
        )
        self.ent_output.grid(row=1, column=1, padx=10, pady=(10, 25), sticky="ew")
        
        self.btn_browse_out = ctk.CTkButton(
            self.files_frame, 
            text="Przeglądaj", 
            height=42,
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self.browse_output
        )
        self.btn_browse_out.grid(row=1, column=2, padx=20, pady=(10, 25))

        self.btn_compile = ctk.CTkButton(
            self.main_container, 
            text="⚙️ URUCHOM PROCES KOMPILACJI", 
            font=ctk.CTkFont(size=18, weight="bold"), 
            height=54,
            fg_color="#2EA043", 
            hover_color="#237A33",
            command=self.run_compiler
        )
        self.btn_compile.pack(pady=20, fill="x")

        self.lbl_console = ctk.CTkLabel(
            self.main_container, 
            text="Logi i komunikaty systemowe kompilatora:", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.lbl_console.pack(anchor="w", pady=(10, 5))
        
        self.console = ctk.CTkTextbox(
            self.main_container, 
            font=ctk.CTkFont(family="Consolas", size=15),
            activate_scrollbars=True
        )
        self.console.pack(fill="both", expand=True, pady=(0, 5))
        self.console.insert("0.0", "System operacyjny kompilatora gotowy. Wybierz pliki źródłowe...\n")
        self.console.configure(state="disabled")

    def browse_input(self):
        filepath = filedialog.askopenfilename(
            title="Wybierz plik Fortran 90",
            filetypes=[("Fortran Files", "*.f90"), ("All Files", "*.*")]
        )
        if filepath:
            self.ent_input.delete(0, "end")
            self.ent_input.insert(0, filepath)
            
            if not self.ent_output.get():
                out_path = os.path.splitext(filepath)[0] + ".c"
                self.ent_output.insert(0, out_path)

    def browse_output(self):
        filepath = filedialog.asksaveasfilename(
            title="Zapisz plik C jako",
            defaultextension=".c",
            filetypes=[("C Source Files", "*.c"), ("All Files", "*.*")]
        )
        if filepath:
            self.ent_output.delete(0, "end")
            self.ent_output.insert(0, filepath)

    def write_to_console(self, text):
        self.console.configure(state="normal")
        self.console.insert("end", text + "\n")
        self.console.see("end")  
        self.console.configure(state="disabled")

    def run_compiler(self):
        input_file = self.ent_input.get()
        output_file = self.ent_output.get()

        if not input_file or not output_file:
            self.write_to_console("⚠️ Błąd: Nie wskazano wszystkich ścieżek plików!")
            return

        self.write_to_console(f"\nUruchamiam silnik translacji: {os.path.basename(input_file)} ➡️ {os.path.basename(output_file)}...")
        self.update() 

        try:
            command = [sys.executable, "compiler.py", input_file, output_file]
            result = subprocess.run(command, capture_output=True, text=True, check=False)

            if result.stdout:
                self.write_to_console(result.stdout.strip())
            
            if result.stderr:
                self.write_to_console(result.stderr.strip())

            if result.returncode == 0:
                self.write_to_console("✅ Sukces. Plik C wygenerowany bezbłędnie.")
            else:
                self.write_to_console("❌ Kompilator wykrył błędy składniowe/semantyczne i przerwał pracę.")

        except Exception as e:
            self.write_to_console(f"💥 Błąd krytyczny aplikacji: {str(e)}")

if __name__ == "__main__":
    app = FortranCompilerGUI()
    app.mainloop()