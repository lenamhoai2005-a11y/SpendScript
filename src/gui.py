
import customtkinter as ctk

from tkinter import filedialog, messagebox

from src.constants import DEFAULT_DB_PATH
from src.database import Database
from src.runner import run_source


# ==========================================
# Constants
# ==========================================

TAG_COLORS = {
    "output": "#a6e3a1",
    "warning": "#f9e2af",
    "error": "#f38ba8",
}

FILE_TYPES = [
    ("SpendScript files", "*.spend"),
    ("All files", "*.*"),
]


class SpendScriptGUI:

    def __init__(self, root, database):

        self.root = root
        self.database = database

        self.current_file = None

        # Window configuration
        self.root.title("SpendScript IDE")
        self.root.geometry("1100x700")
        self.root.minsize(900, 600)

        # Keyboard shortcut
        self.root.bind(
            "<F5>",
            lambda event: self.run_program()
        )

        self.create_widgets()
        self.refresh_summary()

        # Handle window close
        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.on_close
        )

    # ==========================================
    # Main Layout
    # ==========================================

    def create_widgets(self):

        self.main_frame = ctk.CTkFrame(
            self.root,
            corner_radius=0
        )

        self.main_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        self.main_frame.grid_columnconfigure(
            0,
            weight=1
        )

        self.main_frame.grid_rowconfigure(
            2,
            weight=3
        )

        self.main_frame.grid_rowconfigure(
            3,
            weight=2
        )

        self.create_header()
        self.create_toolbar()
        self.create_editor()
        self.create_bottom_panel()
        self.create_status_bar()

    # ==========================================
    # Header
    # ==========================================

    def create_header(self):

        header = ctk.CTkFrame(
            self.main_frame,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(5, 15)
        )

        title = ctk.CTkLabel(
            header,
            text="SpendScript IDE",
            font=("Segoe UI", 26, "bold")
        )

        title.pack(side="left")

        subtitle = ctk.CTkLabel(
            header,
            text="Personal Finance Programming Language",
            font=("Segoe UI", 12),
            text_color="gray"
        )

        subtitle.pack(side="right", padx=10)

    # ==========================================
    # Toolbar
    # ==========================================

    def create_toolbar(self):

        toolbar = ctk.CTkFrame(
            self.main_frame,
            corner_radius=10
        )

        toolbar.grid(
            row=1,
            column=0,
            sticky="ew",
            pady=(0, 12)
        )

        self.run_button = ctk.CTkButton(
            toolbar,
            text="▶ Run",
            width=100,
            command=self.run_program
        )

        self.run_button.pack(
            side="left",
            padx=(12, 6),
            pady=10
        )

        self.open_button = ctk.CTkButton(
            toolbar,
            text="Open",
            width=90,
            fg_color="#45475a",
            hover_color="#585b70",
            command=self.open_file
        )

        self.open_button.pack(
            side="left",
            padx=6,
            pady=10
        )

        self.save_button = ctk.CTkButton(
            toolbar,
            text="Save",
            width=90,
            fg_color="#45475a",
            hover_color="#585b70",
            command=self.save_file
        )

        self.save_button.pack(
            side="left",
            padx=6,
            pady=10
        )

        self.clear_button = ctk.CTkButton(
            toolbar,
            text="Clear Editor",
            width=110,
            fg_color="#45475a",
            hover_color="#585b70",
            command=self.clear_editor
        )

        self.clear_button.pack(
            side="left",
            padx=6,
            pady=10
        )

        self.reset_button = ctk.CTkButton(
            toolbar,
            text="Reset Data",
            width=100,
            fg_color="#c0392b",
            hover_color="#922b21",
            command=self.reset_data
        )

        self.reset_button.pack(
            side="right",
            padx=12,
            pady=10
        )

    # ==========================================
    # Code Editor
    # ==========================================

    def create_editor(self):

        editor_container = ctk.CTkFrame(
            self.main_frame,
            corner_radius=10
        )

        editor_container.grid(
            row=2,
            column=0,
            sticky="nsew",
            pady=(0, 12)
        )

        editor_container.grid_rowconfigure(
            1,
            weight=1
        )

        editor_container.grid_columnconfigure(
            0,
            weight=1
        )

        editor_label = ctk.CTkLabel(
            editor_container,
            text="Code Editor",
            font=("Segoe UI", 14, "bold")
        )

        editor_label.grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=10
        )

        self.code_editor = ctk.CTkTextbox(
            editor_container,
            wrap="none",
            font=("Consolas", 14),
            corner_radius=6,
            undo=True
        )

        self.code_editor.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=12,
            pady=(0, 12)
        )

    # ==========================================
    # Bottom Panel
    # ==========================================

    def create_bottom_panel(self):

        bottom_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color="transparent"
        )

        bottom_frame.grid(
            row=3,
            column=0,
            sticky="nsew"
        )

        bottom_frame.grid_columnconfigure(
            0,
            weight=3
        )

        bottom_frame.grid_columnconfigure(
            1,
            weight=2
        )

        bottom_frame.grid_rowconfigure(
            0,
            weight=1
        )

        self.create_output_console(bottom_frame)
        self.create_summary_panel(bottom_frame)

    # ==========================================
    # Output Console
    # ==========================================

    def create_output_console(self, parent):

        output_frame = ctk.CTkFrame(
            parent,
            corner_radius=10
        )

        output_frame.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=(0, 6)
        )

        output_frame.grid_rowconfigure(
            1,
            weight=1
        )

        output_frame.grid_columnconfigure(
            0,
            weight=1
        )

        output_label = ctk.CTkLabel(
            output_frame,
            text="Output Console",
            font=("Segoe UI", 14, "bold")
        )

        output_label.grid(
            row=0,
            column=0,
            sticky="w",
            padx=15,
            pady=10
        )

        self.output_console = ctk.CTkTextbox(
            output_frame,
            wrap="word",
            font=("Consolas", 12),
            corner_radius=6
        )

        self.output_console.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=12,
            pady=(0, 12)
        )

        # Configure output colors
        for tag, color in TAG_COLORS.items():

            self.output_console.tag_config(
                tag,
                foreground=color
            )

        self.output_console.configure(
            state="disabled"
        )

    # ==========================================
    # Financial Summary
    # ==========================================

    def create_summary_panel(self, parent):

        summary_frame = ctk.CTkFrame(
            parent,
            corner_radius=10
        )

        summary_frame.grid(
            row=0,
            column=1,
            sticky="nsew",
            padx=(6, 0)
        )

        summary_label = ctk.CTkLabel(
            summary_frame,
            text="Financial Summary",
            font=("Segoe UI", 14, "bold")
        )

        summary_label.pack(
            anchor="w",
            padx=15,
            pady=10
        )

        # Container for 4 summary cards
        cards = ctk.CTkFrame(
            summary_frame,
            fg_color="transparent"
        )

        cards.pack(
            fill="both",
            expand=True,
            padx=6,
            pady=(0, 8)
        )

        # 2 columns and 2 rows
        cards.grid_columnconfigure(
            (0, 1),
            weight=1,
            uniform="cards"
        )

        cards.grid_rowconfigure(
            (0, 1),
            weight=1
        )

        # Balance
        self.balance_label = self.create_summary_item(
            cards,
            "Balance",
            "0",
            0,
            0
        )

        # Total Income
        self.income_label = self.create_summary_item(
            cards,
            "Total Income",
            "0",
            0,
            1
        )

        # Total Expenses
        self.expenses_label = self.create_summary_item(
            cards,
            "Total Expenses",
            "0",
            1,
            0
        )

        # Transactions
        self.transactions_label = self.create_summary_item(
            cards,
            "Transactions",
            "0",
            1,
            1
        )

    def create_summary_item(
        self, parent, title, value, row, column
    ):

        item_frame = ctk.CTkFrame(
            parent,
            fg_color="#313244",
            corner_radius=8
        )

        item_frame.grid(
            row=row,
            column=column,
            sticky="nsew",
            padx=6,
            pady=5
        )

        title_label = ctk.CTkLabel(
            item_frame,
            text=title,
            font=("Segoe UI", 11),
            text_color="gray"
        )

        title_label.pack(
            anchor="w",
            padx=10,
            pady=(8, 0)
        )

        value_label = ctk.CTkLabel(
            item_frame,
            text=value,
            font=("Segoe UI", 15, "bold")
        )

        value_label.pack(
            anchor="w",
            padx=10,
            pady=(2, 8)
        )

        return value_label

    def refresh_summary(self):

        balance = self.database.get_balance()
        income = self.database.get_total_income()
        expenses = self.database.get_total_expenses()

        transactions = len(
            self.database.get_transactions()
        )

        self.balance_label.configure(
            text=f"{balance:,}"
        )

        self.income_label.configure(
            text=f"{income:,}"
        )

        self.expenses_label.configure(
            text=f"{expenses:,}"
        )

        self.transactions_label.configure(
            text=str(transactions)
        )

    # ==========================================
    # Status Bar
    # ==========================================

    def create_status_bar(self):

        self.status_label = ctk.CTkLabel(
            self.main_frame,
            text="Ready",
            font=("Segoe UI", 11),
            text_color="gray",
            anchor="w"
        )

        self.status_label.grid(
            row=4,
            column=0,
            sticky="ew",
            pady=(8, 0)
        )

    # ==========================================
    # Run Program
    # ==========================================

    def run_program(self):

        source = self.code_editor.get(
            "1.0",
            "end-1c"
        )

        if not source.strip():

            self.show_result(None)

            self.status_label.configure(
                text="No source code to execute."
            )

            return

        try:

            result = run_source(
                source,
                self.database
            )

            self.show_result(result)
            self.refresh_summary()

            if result.success:

                warning_count = sum(
                    1 for kind, text in result.items
                    if kind == "warning"
                )

                self.status_label.configure(
                    text=(
                        f"Execution completed. "
                        f"Warnings: {warning_count}"
                    )
                )

            else:

                self.status_label.configure(
                    text="Execution failed."
                )

        except Exception as error:

            self.show_result(
                None,
                str(error)
            )

            self.status_label.configure(
                text="Runtime error."
            )

    # ==========================================
    # Show Result
    # ==========================================

    def show_result(self, result, error=None):

        self.output_console.configure(
            state="normal"
        )

        self.output_console.delete(
            "1.0",
            "end"
        )

        if error is not None:

            self.output_console.insert(
                "end",
                f"Runtime Error: {error}\n",
                "error"
            )

        elif result is None:

            self.output_console.insert(
                "end",
                "No source code to execute.\n",
                "warning"
            )

        else:

            for kind, text in result.items:

                tag = (
                    kind
                    if kind in TAG_COLORS
                    else "output"
                )

                self.output_console.insert(
                    "end",
                    text + "\n",
                    tag
                )

            if result.success:

                self.output_console.insert(
                    "end",
                    "\nExecution completed successfully.\n",
                    "output"
                )

            else:

                self.output_console.insert(
                    "end",
                    "\nExecution failed.\n",
                    "error"
                )

        self.output_console.configure(
            state="disabled"
        )

    # ==========================================
    # Open File
    # ==========================================

    def open_file(self):

        file_path = filedialog.askopenfilename(
            title="Open SpendScript File",
            filetypes=FILE_TYPES
        )

        if not file_path:
            return

        try:

            with open(
                file_path,
                "r",
                encoding="utf-8"
            ) as file:

                source = file.read()

            self.code_editor.delete(
                "1.0",
                "end"
            )

            self.code_editor.insert(
                "1.0",
                source
            )

            self.current_file = file_path

            self.status_label.configure(
                text=f"Opened: {file_path}"
            )

        except (OSError, UnicodeDecodeError) as error:

            messagebox.showerror(
                "Open Error",
                str(error)
            )

    # ==========================================
    # Save File
    # ==========================================

    def save_file(self):

        file_path = self.current_file

        if file_path is None:

            file_path = filedialog.asksaveasfilename(
                title="Save SpendScript File",
                defaultextension=".spend",
                filetypes=FILE_TYPES
            )

        if not file_path:
            return

        source = self.code_editor.get(
            "1.0",
            "end-1c"
        )

        try:

            with open(
                file_path,
                "w",
                encoding="utf-8"
            ) as file:

                file.write(source)

            self.current_file = file_path

            self.status_label.configure(
                text=f"Saved: {file_path}"
            )

        except OSError as error:

            messagebox.showerror(
                "Save Error",
                str(error)
            )

    # ==========================================
    # Clear Editor
    # ==========================================

    def clear_editor(self):

        self.code_editor.delete(
            "1.0",
            "end"
        )

        self.current_file = None

        self.status_label.configure(
            text="Editor cleared."
        )

    # ==========================================
    # Reset Database
    # ==========================================

    def reset_data(self):

        confirmed = messagebox.askyesno(
            "Reset Database",
            (
                "Are you sure you want to delete "
                "all transactions and budgets?\n\n"
                "This action cannot be undone."
            )
        )

        if not confirmed:
            return

        try:

            self.database.reset()
            self.refresh_summary()

            self.status_label.configure(
                text="Database has been reset."
            )

            messagebox.showinfo(
                "Reset Successful",
                "All transactions and budgets have been deleted."
            )

        except Exception as error:

            messagebox.showerror(
                "Reset Error",
                str(error)
            )

    # ==========================================
    # Close Application
    # ==========================================

    def on_close(self):

        self.database.close()
        self.root.destroy()


# ==========================================
# Application Entry Point
# ==========================================

def main():

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    database = Database(DEFAULT_DB_PATH)

    try:

        root = ctk.CTk()

        SpendScriptGUI(
            root,
            database
        )

        root.mainloop()

    finally:

        database.close()


if __name__ == "__main__":
    main()
