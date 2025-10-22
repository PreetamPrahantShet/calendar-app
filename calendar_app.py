import tkinter as tk
from tkinter import messagebox, simpledialog
import calendar
from datetime import datetime

class CalendarReminderApp:
    """
    A simple Calendar and Reminder application built with Python and Tkinter.
    Allows viewing monthly calendars, navigating months, and managing date-specific reminders.
    """
    def __init__(self, master):
        self.master = master
        master.title("Gemini Calendar & Reminders")

        # --- Data Storage ---
        # Reminders are stored as a dictionary: {'YYYY-MM-DD': [{'time': 'HH:MM', 'desc': 'Description'}]}
        self.reminders = {}

        # --- Date State ---
        now = datetime.now()
        self.current_year = now.year
        self.current_month = now.month
        self.selected_date = None # Stores the currently selected date object

        # --- Configuration ---
        self.day_names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        self.day_buttons = {} # Stores references to the calendar day buttons for dynamic updates

        # --- UI Setup ---
        self.master.grid_columnconfigure(0, weight=1)
        self.master.grid_rowconfigure(1, weight=1)

        self.create_header_frame()
        self.create_calendar_frame()
        self.create_reminder_frame()

        # Initial drawing of the calendar
        self.draw_calendar()

    def create_header_frame(self):
        """Creates the frame containing month navigation and display."""
        header_frame = tk.Frame(self.master, padx=10, pady=10, bg="#2c3e50") # Dark blue background
        header_frame.grid(row=0, column=0, columnspan=2, sticky="ew")

        # Previous Month Button
        prev_button = tk.Button(header_frame, text="< Prev", command=lambda: self.change_month(-1),
                                bg="#3498db", fg="white", font=('Inter', 10, 'bold'), relief=tk.FLAT, padx=10, pady=5)
        prev_button.pack(side=tk.LEFT, padx=(0, 20))

        # Month/Year Label
        self.month_label = tk.Label(header_frame, text="", bg="#2c3e50", fg="white", font=('Inter', 16, 'bold'))
        self.month_label.pack(side=tk.LEFT, expand=True)

        # Next Month Button
        next_button = tk.Button(header_frame, text="Next >", command=lambda: self.change_month(1),
                                bg="#3498db", fg="white", font=('Inter', 10, 'bold'), relief=tk.FLAT, padx=10, pady=5)
        next_button.pack(side=tk.RIGHT, padx=(20, 0))

    def create_calendar_frame(self):
        """Creates the frame for the calendar grid display."""
        self.calendar_frame = tk.Frame(self.master, padx=10, pady=10, bg="#ecf0f1") # Light gray background
        self.calendar_frame.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        self.calendar_frame.grid_columnconfigure(tuple(range(7)), weight=1)

        # Day names header
        for i, day in enumerate(self.day_names):
            day_label = tk.Label(self.calendar_frame, text=day, bg="#bdc3c7", fg="#2c3e50",
                                 font=('Inter', 10, 'bold'), pady=5)
            day_label.grid(row=0, column=i, sticky="ew")

    def create_reminder_frame(self):
        """Creates the frame for reminder management and display."""
        self.reminder_frame = tk.Frame(self.master, padx=15, pady=15, bg="#f5f5f5", relief=tk.GROOVE, bd=1)
        self.reminder_frame.grid(row=1, column=1, sticky="nsew", padx=(0, 10), pady=10)
        self.reminder_frame.grid_rowconfigure(1, weight=1)
        
        # Reminder Title
        self.reminder_title = tk.Label(self.reminder_frame, text="Select a Date", bg="#f5f5f5", fg="#2c3e50", font=('Inter', 14, 'bold'))
        self.reminder_title.grid(row=0, column=0, sticky="w", pady=(0, 10))

        # Reminder List Area
        self.reminder_list_frame = tk.Frame(self.reminder_frame, bg="#ffffff", padx=10, pady=10, relief=tk.SUNKEN, bd=1)
        self.reminder_list_frame.grid(row=1, column=0, sticky="nsew", columnspan=2)
        
        # Scrollbar for reminders
        self.reminder_scrollbar = tk.Scrollbar(self.reminder_list_frame)
        self.reminder_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.reminder_text = tk.Text(self.reminder_list_frame, height=15, width=40, wrap=tk.WORD,
                                     yscrollcommand=self.reminder_scrollbar.set, font=('Inter', 10),
                                     bd=0, padx=5, pady=5)
        self.reminder_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.reminder_scrollbar.config(command=self.reminder_text.yview)
        
        # Add Reminder Button
        self.add_reminder_button = tk.Button(self.reminder_frame, text="➕ Add Reminder", command=self.add_reminder_dialog,
                                              bg="#27ae60", fg="white", font=('Inter', 10, 'bold'), relief=tk.FLAT, padx=10, pady=5, state=tk.DISABLED)
        self.add_reminder_button.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        
    def change_month(self, delta):
        """Changes the current month and redraws the calendar."""
        new_month = self.current_month + delta
        self.current_year += (new_month - 1) // 12
        self.current_month = (new_month - 1) % 12 + 1
        
        # Clear selected date and disable add button when month changes
        self.selected_date = None
        self.add_reminder_button.config(state=tk.DISABLED)
        self.update_reminder_display()
        self.draw_calendar()

    def draw_calendar(self):
        """Clears the old calendar and draws the grid for the current month/year."""
        # Update month label
        month_name = calendar.month_name[self.current_month]
        self.month_label.config(text=f"{month_name} {self.current_year}")

        # Clear old day buttons, keeping the day names header (row 0)
        for widget in self.calendar_frame.winfo_children():
            if int(widget.grid_info()['row']) > 0:
                widget.destroy()
        self.day_buttons.clear()

        # Get the month data: list of (day number, weekday index)
        month_cal = calendar.Calendar(firstweekday=calendar.MONDAY).monthdays2calendar(
            self.current_year, self.current_month
        )

        current_row = 1
        today = datetime.now().date()
        
        for week in month_cal:
            for day_index, (day_num, weekday) in enumerate(week):
                if day_num != 0:
                    date_obj = datetime(self.current_year, self.current_month, day_num).date()
                    date_str = date_obj.strftime("%Y-%m-%d")
                    has_reminder = date_str in self.reminders and len(self.reminders[date_str]) > 0

                    bg_color = "#ffffff"  # Default background
                    fg_color = "#34495e"  # Default text color
                    
                    if date_obj == today:
                        bg_color = "#f39c12"  # Orange for today
                        fg_color = "white"
                    elif has_reminder:
                        bg_color = "#e74c3c"  # Red for reminders
                        fg_color = "white"

                    day_button = tk.Button(self.calendar_frame, text=str(day_num), 
                                           command=lambda d=date_obj: self.select_date(d),
                                           bg=bg_color, fg=fg_color, font=('Inter', 12, 'bold'),
                                           relief=tk.RAISED, borderwidth=1, padx=10, pady=10)
                    day_button.grid(row=current_row, column=day_index, sticky="nsew", padx=2, pady=2)
                    self.day_buttons[date_str] = day_button # Store button reference
                else:
                    # Empty cell for days outside the current month
                    empty_label = tk.Label(self.calendar_frame, text="", bg="#ecf0f1")
                    empty_label.grid(row=current_row, column=day_index, sticky="nsew", padx=2, pady=2)
            current_row += 1

    def select_date(self, date_obj):
        """Handles the action when a date button is clicked."""
        date_str = date_obj.strftime("%Y-%m-%d")

        # Visual feedback for previously selected date
        if self.selected_date:
            prev_str = self.selected_date.strftime("%Y-%m-%d")
            if prev_str in self.day_buttons:
                self.redraw_button(prev_str, self.selected_date)

        # Update selected state
        self.selected_date = date_obj
        
        # Visual feedback for newly selected date
        if date_str in self.day_buttons:
            self.day_buttons[date_str].config(relief=tk.SUNKEN, bg="#9b59b6") # Purple for selected
        
        # Update reminder display and enable add button
        self.update_reminder_display()
        self.add_reminder_button.config(state=tk.NORMAL)

    def redraw_button(self, date_str, date_obj):
        """Resets a button's appearance based on today/reminder status."""
        if date_str in self.day_buttons:
            has_reminder = date_str in self.reminders and len(self.reminders[date_str]) > 0
            today = datetime.now().date()
            
            bg_color = "#ffffff"
            fg_color = "#34495e"
            
            if date_obj == today:
                bg_color = "#f39c12"
                fg_color = "white"
            elif has_reminder:
                bg_color = "#e74c3c"
                fg_color = "white"
                
            self.day_buttons[date_str].config(relief=tk.RAISED, bg=bg_color, fg=fg_color)
            
    def update_reminder_display(self):
        """Updates the reminder title and list in the sidebar."""
        self.reminder_text.config(state=tk.NORMAL)
        self.reminder_text.delete(1.0, tk.END)

        if not self.selected_date:
            self.reminder_title.config(text="Select a Date")
            self.reminder_text.insert(tk.END, "Click a date on the calendar to manage its reminders.")
            self.add_reminder_button.config(state=tk.DISABLED)
            
        else:
            date_str = self.selected_date.strftime("%Y-%m-%d")
            display_date = self.selected_date.strftime("%A, %B %d, %Y")
            self.reminder_title.config(text=f"Reminders for {display_date}")
            
            reminders_list = self.reminders.get(date_str, [])
            
            if not reminders_list:
                self.reminder_text.insert(tk.END, "No reminders set for this date.")
            else:
                reminders_list.sort(key=lambda r: r['time']) # Sort by time
                for i, reminder in enumerate(reminders_list):
                    line = f"{i+1}. {reminder['time']} - {reminder['desc']}\n"
                    self.reminder_text.insert(tk.END, line)
                    
                # Add instructions for deletion
                self.reminder_text.insert(tk.END, "\n--------------------\n")
                self.reminder_text.insert(tk.END, "To delete a reminder, type its number (e.g., 'Delete 1') and press Enter in the terminal.")
                
        self.reminder_text.config(state=tk.DISABLED)

    def add_reminder_dialog(self):
        """Opens a dialog to collect new reminder details."""
        if not self.selected_date:
            return

        date_str = self.selected_date.strftime("%Y-%m-%d")
        
        # 1. Get Time
        time_input = simpledialog.askstring("Add Reminder", 
                                            "Enter time for the reminder (HH:MM format):",
                                            parent=self.master)
        if not time_input:
            return

        # Simple time validation (HH:MM pattern)
        try:
            datetime.strptime(time_input, '%H:%M')
            time_str = time_input
        except ValueError:
            messagebox.showerror("Invalid Time", "Please use the required HH:MM format (e.g., 09:30 or 14:00).")
            return

        # 2. Get Description
        desc_input = simpledialog.askstring("Add Reminder", 
                                            "Enter the reminder description:",
                                            parent=self.master)
        if not desc_input:
            return

        # 3. Save Reminder
        new_reminder = {'time': time_str, 'desc': desc_input.strip()}
        
        if date_str not in self.reminders:
            self.reminders[date_str] = []
        
        self.reminders[date_str].append(new_reminder)
        
        # Update UI
        self.update_reminder_display()
        self.redraw_button(date_str, self.selected_date)
        messagebox.showinfo("Success", f"Reminder added for {date_str} at {time_str}.")

    def delete_reminder(self, index):
        """Deletes a reminder based on its index (1-based) for the selected date."""
        if not self.selected_date:
            return

        date_str = self.selected_date.strftime("%Y-%m-%d")
        reminders_list = self.reminders.get(date_str, [])

        if 0 < index <= len(reminders_list):
            del reminders_list[index - 1]
            if not reminders_list:
                del self.reminders[date_str]
            
            # Update UI
            self.update_reminder_display()
            self.redraw_button(date_str, self.selected_date)
            messagebox.showinfo("Success", "Reminder deleted.")
        else:
            messagebox.showerror("Error", "Invalid reminder number.")

    def check_terminal_input(self):
        """
        Allows deletion command via standard console input (for simple demo purposes).
        In a real app, this would be a UI element.
        """
        try:
            command = input("Enter command ('Delete N' or 'quit'): ").strip()
            if command.lower() == 'quit':
                return
            
            if command.lower().startswith("delete "):
                try:
                    index = int(command[7:].strip())
                    self.delete_reminder(index)
                except ValueError:
                    print("Invalid format. Use 'Delete N' where N is the reminder number.")
            else:
                print("Unknown command. Use 'Delete N' or 'quit'.")
                
        except EOFError:
             # Handle EOF (Ctrl+D or closed stdin)
            return

        # Rerun in the background (or loop in a separate thread if this were a background check)
        # Note: Tkinter is single-threaded, so this simple input loop is just for demonstration.
        # self.master.after(100, self.check_terminal_input)

# --- Main Application Execution ---
if __name__ == "__main__":
    # Initialize the main window
    root = tk.Tk()
    
    # Configure Inter font settings for a modern look
    root.option_add("*Font", "Inter 10")
    
    # Set the initial size and allow resizing
    root.geometry("800x550")
    root.resizable(True, True)
    
    # Create and run the app
    app = CalendarReminderApp(root)
    
    # Note: For a persistent app, you'd integrate the check_terminal_input
    # into the main loop via threading or a non-blocking input widget.
    print("\n--- Calendar App Console Instructions ---")
    print("Click a date to view/add reminders in the GUI.")
    print("If a date has a reminder, the button will turn red.")
    print("To delete a reminder, please use the following format in this console:")
    print("Example: Delete 1 (to delete the first reminder)\n")
    
    root.mainloop()
