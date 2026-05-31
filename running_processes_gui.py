import tkinter as tk
from tkinter import ttk
import psutil

class ProcessShowerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Process GUI Shower")
        self.root.geometry("700x500")

        # --- Top Frame (Controls & Search) ---
        top_frame = ttk.Frame(root, padding=10)
        top_frame.pack(fill=tk.X)

        ttk.Label(top_frame, text="Search Process:").pack(side=tk.LEFT, padx=5)
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.populate_processes())
        self.search_entry = ttk.Entry(top_frame, textvariable=self.search_var, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)

        self.refresh_btn = ttk.Button(top_frame, text="🔄 Refresh Now", command=self.populate_processes)
        self.refresh_btn.pack(side=tk.RIGHT, padx=5)

        # --- Middle Frame (The Table / Treeview) ---
        table_frame = ttk.Frame(root, padding=10)
        table_frame.pack(fill=tk.BOTH, expand=True)

        # Columns configuration
        columns = ('pid', 'name', 'cpu', 'memory')
        self.tree = ttk.Treeview(table_frame, columns=columns, show='headings')
        
        self.tree.heading('pid', text='PID')
        self.tree.heading('name', text='Process Name')
        self.tree.heading('cpu', text='CPU (%)')
        self.tree.heading('memory', text='Memory (MB)')

        self.tree.column('pid', width=80, anchor=tk.CENTER)
        self.tree.column('name', width=250, anchor=tk.W)
        self.tree.column('cpu', width=100, anchor=tk.CENTER)
        self.tree.column('memory', width=120, anchor=tk.CENTER)

        # Scrollbar for the table
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # --- Start the application ---
        self.populate_processes()
        self.auto_refresh()

    def populate_processes(self):
        """Fetches system processes and populates the GUI table."""
        # Clear existing entries in the table
        for item in self.tree.get_children():
            self.tree.delete(item)

        search_query = self.search_var.get().lower()

        # Iterate through all running processes
        for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_info']):
            try:
                pinfo = proc.info
                pid = pinfo['pid']
                name = pinfo['name'] or "Unknown"
                
                # Filter based on search bar
                if search_query and search_query not in name.lower() and search_query not in str(pid):
                    continue
                
                # Format metrics
                cpu = f"{pinfo['cpu_percent']:.1f}%"
                memory_mb = f"{pinfo['memory_info'].rss / (1024 * 1024):.1f} MB" if pinfo['memory_info'] else "0.0 MB"

                # Insert into the GUI table
                self.tree.insert('', tk.END, values=(pid, name, cpu, memory_mb))
                
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                # Ignore processes that close or block access while fetching data
                pass

    def auto_refresh(self):
        """Automatically refreshes the process list every 3000ms (3 seconds)."""
        self.populate_processes()
        self.root.after(3000, self.auto_refresh)

if __name__ == "__main__":
    root = tk.Tk()
    app = ProcessShowerApp(root)
    root.mainloop()