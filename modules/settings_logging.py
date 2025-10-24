import os 
import json 
import logging 
from logging.handlers import RotatingFileHandler 
from datetime import datetime 
import socket 
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog 



PROJECT_ROOT = Path(__file__).parent.parent #find the project root directory


DEFAULT_SETTINGS = {
    "network": {
        "buffer_size": 4096,
        "socket_timeout": 30,  # seconds
        "default_port": 9009,
        "blocking_mode": True,
        "blocked_ips": [],  # list of blocked IPs
    },
    "logging": {
        "level": "INFO",
        "max_file_size": 5_242_880,  # 5mb
        "backup_count": 3,
        "log_to_console": True,
        "log_to_file": True,
    },
    "error_handling": {
        "max_retries": 3,
        "retry_delay": 1.0,  # seconds
        "critical_errors": [
            "ConnectionRefusedError",
            "ConnectionResetError",
            "TimeoutError"
        ]
    }
}

class NetworkSettings: #class of managing network settings
    _instance = None
    _settings_file = PROJECT_ROOT / "config" / "settings.json"
    _settings = None
    
    def __new__(cls): #singleton pattern implementation
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_settings()
        return cls._instance
    
    def _load_settings(self): #load settings from file or use defaults
        try:
            if self._settings_file.exists():
                with open(self._settings_file, 'r') as f:
                    self._settings = json.load(f)
            else:
                self._settings = DEFAULT_SETTINGS.copy()
                self._save_settings()
        except Exception as e:
            print(f"Error loading settings: {e}")
            self._settings = DEFAULT_SETTINGS.copy()
    
    def _save_settings(self): #save settings to file
        try:
            self._settings_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self._settings_file, 'w') as f:
                json.dump(self._settings, f, indent=4)
        except Exception as e:
            print(f"Error saving settings: {e}")
    
    @property
    def buffer_size(self):
        return self._settings["network"]["buffer_size"]
    
    @property
    def socket_timeout(self):
        return self._settings["network"]["socket_timeout"]
    
    @property
    def blocking_mode(self):
        return self._settings["network"]["blocking_mode"]
    
    def configure_socket(self, sock): #get socket configured according to settings
        sock.settimeout(self.socket_timeout)
        sock.setblocking(self.blocking_mode)
        return sock
    
    def is_ip_blocked(self, ip): #check if given IP is blocked
        return ip in self._settings["network"]["blocked_ips"]
    
    def block_ip(self, ip): #block given IP
        if ip not in self._settings["network"]["blocked_ips"]:
            self._settings["network"]["blocked_ips"].append(ip)
            self._save_settings()
            return True
        return False
    
    def unblock_ip(self, ip): #unblock given IP
        if ip in self._settings["network"]["blocked_ips"]:
            self._settings["network"]["blocked_ips"].remove(ip)
            self._save_settings()
            return True
        return False

class NetworkLogger: #class of managing network logging
    _instance = None
    _logger = None
    
    def __new__(cls):   #singleton pattern implementation
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._setup_logger()
        return cls._instance
    
    def _setup_logger(self):    #logger setup
        settings = NetworkSettings()
        log_config = settings._settings["logging"]
        
        # create Logger
        self._logger = logging.getLogger("NetworkProject")
        self._logger.setLevel(getattr(logging, log_config["level"]))
        
        # clear existing handlers
        for handler in self._logger.handlers[:]:
            self._logger.removeHandler(handler)
        
        # create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # console handler
        if log_config["log_to_console"]:
            console_handler = logging.StreamHandler()
            console_handler.setFormatter(formatter)
            self._logger.addHandler(console_handler)
        
        # file handler
        if log_config["log_to_file"]:
            log_dir = PROJECT_ROOT / "logs"
            log_dir.mkdir(exist_ok=True)
            log_file = log_dir / f"network_{datetime.now().strftime('%Y%m')}.log"
            
            file_handler = RotatingFileHandler(
                str(log_file),  # str() to ensure compatibility
                maxBytes=log_config["max_file_size"],
                backupCount=log_config["backup_count"]
            )
            file_handler.setFormatter(formatter)
            self._logger.addHandler(file_handler)
    
    def info(self, message):#info log method
        self._logger.info(message)
    
    def error(self, message, exc_info=True):#error log method
        self._logger.error(message, exc_info=exc_info)
    
    def critical(self, message, exc_info=True):#critical log method
        self._logger.critical(message, exc_info=exc_info)
    
    def warning(self, message):#warning log method
        self._logger.warning(message)

class ErrorHandler:
    def __init__(self):
        self.settings = NetworkSettings()
        self.logger = NetworkLogger()
        self.error_config = self.settings._settings["error_handling"]
    
    def handle_network_error(self, error, context=""):#manage network errors
        error_name = error.__class__.__name__
        error_msg = str(error)
        
        if error_name in self.error_config["critical_errors"]:
            self.logger.critical(f"{context} Critical Error - {error_name}: {error_msg}")
            return False
        else:
            self.logger.error(f"{context} Error - {error_name}: {error_msg}")
            return True
    
    def is_recoverable_error(self, error):#check if error is recoverable
        return error.__class__.__name__ not in self.error_config["critical_errors"]

def open_settings_window(parent=None):#open settings window for editing settings
    # main window
    win = tk.Toplevel(parent)
    win.title("Network Settings")
    win.geometry("600x700")
    win.resizable(True, True)
    win.transient(parent)

    settings = NetworkSettings()
    
    # main frame
    main_frame = ttk.Frame(win, padding="10")
    main_frame.pack(fill='both', expand=True)
    
    # =============== NETWORK SETTINGS ===============
    network_frame = ttk.LabelFrame(main_frame, text="Network Settings", padding="10")
    network_frame.pack(fill='x', padx=5, pady=5)

    # Network settingd grid
    ttk.Label(network_frame, text="Buffer Size (bytes):").grid(row=0, column=0, sticky='e', padx=5, pady=5)
    buffer_size = ttk.Entry(network_frame, width=20)
    buffer_size.grid(row=0, column=1, sticky='w', padx=5, pady=5)
    buffer_size.insert(0, str(settings._settings["network"]["buffer_size"]))

    ttk.Label(network_frame, text="Socket Timeout (sec):").grid(row=1, column=0, sticky='e', padx=5, pady=5)
    socket_timeout = ttk.Entry(network_frame, width=20)
    socket_timeout.grid(row=1, column=1, sticky='w', padx=5, pady=5)
    socket_timeout.insert(0, str(settings._settings["network"]["socket_timeout"]))

    ttk.Label(network_frame, text="Default Port:").grid(row=2, column=0, sticky='e', padx=5, pady=5)
    default_port = ttk.Entry(network_frame, width=20)
    default_port.grid(row=2, column=1, sticky='w', padx=5, pady=5)
    default_port.insert(0, str(settings._settings["network"]["default_port"]))

    ttk.Label(network_frame, text="Socket Blocking:").grid(row=3, column=0, sticky='e', padx=5, pady=5)
    blocking_mode = tk.BooleanVar(value=settings._settings["network"]["blocking_mode"])
    ttk.Radiobutton(network_frame, text="Blocking", variable=blocking_mode, value=True).grid(row=3, column=1, sticky='w', padx=5, pady=2)
    ttk.Radiobutton(network_frame, text="Non-blocking", variable=blocking_mode, value=False).grid(row=4, column=1, sticky='w', padx=5, pady=2)

    # IP Blocking Frame
    ip_frame = ttk.LabelFrame(main_frame, text="IP Blocking", padding="10")
    ip_frame.pack(fill='x', padx=5, pady=5)

    # IP Blocking Controls 
    ip_entry_frame = ttk.Frame(ip_frame)
    ip_entry_frame.pack(fill='x', pady=5)
    ttk.Label(ip_entry_frame, text="IP Address:").pack(side='left', padx=5)
    ip_entry = ttk.Entry(ip_entry_frame, width=30)
    ip_entry.pack(side='left', padx=5)
    
    def add_ip():
        ip = ip_entry.get().strip()
        if ip:
            if settings.block_ip(ip):
                blocked_ips_text.delete('1.0', tk.END)
                blocked_ips_text.insert('1.0', '\n'.join(settings._settings["network"]["blocked_ips"]))
                ip_entry.delete(0, tk.END)
                messagebox.showinfo("Success", f"IP {ip} has been blocked", parent=win)
            else:
                messagebox.showwarning("Warning", f"IP {ip} is already blocked", parent=win)

    def remove_ip():
        selection = blocked_ips_text.tag_ranges(tk.SEL)
        if selection:
            ip = blocked_ips_text.get(selection[0], selection[1]).strip()
            if settings.unblock_ip(ip):
                blocked_ips_text.delete('1.0', tk.END)
                blocked_ips_text.insert('1.0', '\n'.join(settings._settings["network"]["blocked_ips"]))
                messagebox.showinfo("Success", f"IP {ip} has been unblocked", parent=win)
        else:
            messagebox.showwarning("Warning", "Please select an IP address to unblock", parent=win)

    ttk.Button(ip_entry_frame, text="Block IP", command=add_ip).pack(side='left', padx=5)
    
    #list of blocked IPs
    ttk.Label(ip_frame, text="Blocked IPs (select and click Unblock to remove):").pack(anchor='w', pady=5)
    blocked_ips_text = tk.Text(ip_frame, height=5, width=50)
    blocked_ips_text.pack(fill='x', pady=5)
    blocked_ips_text.insert('1.0', '\n'.join(settings._settings["network"]["blocked_ips"]))
    
    ttk.Button(ip_frame, text="Unblock Selected IP", command=remove_ip).pack(anchor='w', padx=5, pady=5)

    # =============== LOGGING SETTINGS ===============
    log_frame = ttk.LabelFrame(main_frame, text="Logging Settings", padding="10")
    log_frame.pack(fill='x', padx=5, pady=5)

    # Log Level
    ttk.Label(log_frame, text="Log Level:").grid(row=0, column=0, sticky='e', padx=5, pady=5)
    log_level = ttk.Combobox(log_frame, values=["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"], width=20)
    log_level.grid(row=0, column=1, sticky='w', padx=5, pady=5)
    log_level.set(settings._settings["logging"]["level"])

    # Max File Size
    ttk.Label(log_frame, text="Max File Size (bytes):").grid(row=1, column=0, sticky='e', padx=5, pady=5)
    max_file_size = ttk.Entry(log_frame, width=20)
    max_file_size.grid(row=1, column=1, sticky='w', padx=5, pady=5)
    max_file_size.insert(0, str(settings._settings["logging"]["max_file_size"]))

    # Backup Count
    ttk.Label(log_frame, text="Backup Count:").grid(row=2, column=0, sticky='e', padx=5, pady=5)
    backup_count = ttk.Entry(log_frame, width=20)
    backup_count.grid(row=2, column=1, sticky='w', padx=5, pady=5)
    backup_count.insert(0, str(settings._settings["logging"]["backup_count"]))

    # Log Destinations
    destinations_frame = ttk.LabelFrame(log_frame, text="Log Destinations", padding="5")
    destinations_frame.grid(row=3, column=0, columnspan=2, sticky='ew', padx=5, pady=5)

    log_console = tk.BooleanVar(value=settings._settings["logging"]["log_to_console"])
    ttk.Checkbutton(destinations_frame, text="Console", variable=log_console).pack(side='left', padx=5)

    log_file = tk.BooleanVar(value=settings._settings["logging"]["log_to_file"])
    ttk.Checkbutton(destinations_frame, text="File", variable=log_file).pack(side='left', padx=5)

    # =============== ERROR HANDLING SETTINGS ===============
    error_frame = ttk.LabelFrame(main_frame, text="Error Handling", padding="10")
    error_frame.pack(fill='x', padx=5, pady=5)

    # Max Retries
    ttk.Label(error_frame, text="Max Retries:").grid(row=0, column=0, sticky='e', padx=5, pady=5)
    max_retries = ttk.Entry(error_frame, width=20)
    max_retries.grid(row=0, column=1, sticky='w', padx=5, pady=5)
    max_retries.insert(0, str(settings._settings["error_handling"]["max_retries"]))

    # Retry Delay
    ttk.Label(error_frame, text="Retry Delay (sec):").grid(row=1, column=0, sticky='e', padx=5, pady=5)
    retry_delay = ttk.Entry(error_frame, width=20)
    retry_delay.grid(row=1, column=1, sticky='w', padx=5, pady=5)
    retry_delay.insert(0, str(settings._settings["error_handling"]["retry_delay"]))

    # Critical Errors List
    ttk.Label(error_frame, text="Critical Errors:").grid(row=2, column=0, sticky='ne', padx=5, pady=5)
    critical_errors_text = tk.Text(error_frame, height=4, width=30)
    critical_errors_text.grid(row=2, column=1, sticky='w', padx=5, pady=5)
    critical_errors_text.insert('1.0', '\n'.join(settings._settings["error_handling"]["critical_errors"]))
    

    ttk.Label(error_frame, text="(One error type per line, e.g.:\nConnectionRefusedError\nTimeoutError)", 
              foreground='gray').grid(row=3, column=1, sticky='w', padx=5) #explanation

    # =============== BUTTONS ===============
    button_frame = ttk.Frame(main_frame)
    button_frame.pack(fill='x', padx=5, pady=15)

    def save_settings():
        try:
            # Network settings
            settings._settings["network"]["buffer_size"] = int(buffer_size.get())
            settings._settings["network"]["socket_timeout"] = float(socket_timeout.get())
            settings._settings["network"]["default_port"] = int(default_port.get())
            settings._settings["network"]["blocking_mode"] = blocking_mode.get()
            
            # Logging settings
            settings._settings["logging"]["level"] = log_level.get()
            settings._settings["logging"]["max_file_size"] = int(max_file_size.get())
            settings._settings["logging"]["backup_count"] = int(backup_count.get())
            settings._settings["logging"]["log_to_console"] = log_console.get()
            settings._settings["logging"]["log_to_file"] = log_file.get()
            
            # Error handling settings
            settings._settings["error_handling"]["max_retries"] = int(max_retries.get())
            settings._settings["error_handling"]["retry_delay"] = float(retry_delay.get())
            
            # update critical errors list
            critical_errors = [error.strip() for error in critical_errors_text.get('1.0', tk.END).split('\n') 
                             if error.strip()]  # Boş satırları filtrele
            settings._settings["error_handling"]["critical_errors"] = critical_errors
            
            # save settings to file
            settings._save_settings()
            
            # reconfigure logger
            logger = NetworkLogger()
            logger._setup_logger()
            logger.info("Settings updated successfully!")
            
            messagebox.showinfo("Success", "Settings saved successfully!", parent=win)
            win.destroy()
        except ValueError as e:
            messagebox.showerror("Error", f"Invalid value entered: {str(e)}", parent=win)
        except Exception as e:
            messagebox.showerror("Error", f"Error saving settings: {str(e)}", parent=win)

    save_btn = ttk.Button(button_frame, text="Save Settings", command=save_settings, style="Accent.TButton")
    save_btn.pack(side='right', padx=5)
    
    cancel_btn = ttk.Button(button_frame, text="Cancel", command=win.destroy)
    cancel_btn.pack(side='right', padx=5)
    # this code block was removed as it's a duplicate of the main implementation




if __name__ == "__main__":
    # Test GUI
    root = tk.Tk()
    root.withdraw()  # hide main window
    open_settings_window(root)
    root.mainloop()
