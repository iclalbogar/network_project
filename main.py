import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading 
import os 

#Functions of modules
from modules.sntp_client import get_sntp_time_and_compare
from modules.machine_info import get_machine_info
from modules.echo_test import start_server, start_client
from modules.simple_chat import open_chat_window

# Set root directory
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

# Machine info function
def machine_info():
    output.insert(tk.END, "Running Machine Info...\n")
    inf = get_machine_info()
    output.insert(tk.END, inf )
    output.insert(tk.END, "--------------------------------\n")



def open_client_input_window():#open client input window. run when "Run as Client" is pressed
    input_window = tk.Toplevel(wndw)
    input_window.title("Echo Client Details")
    input_window.geometry("400x200")
    input_window.resizable(False, False)
    
    # force main window to be inactive while this window is open
    input_window.transient(wndw)
    input_window.grab_set()

    # for gui elements (Labels and Entry boxes)
    main_frame = tk.Frame(input_window, padx=10, pady=10)
    main_frame.pack(expand=True, fill="both")

    #  entry ip
    tk.Label(main_frame, text="Server IP:").grid(row=0, column=0, sticky="w", pady=5)
    ip_entry = tk.Entry(main_frame, width=30)
    ip_entry.grid(row=0, column=1)
    ip_entry.insert(0, "127.0.0.1")  # default 

    # entry port
    tk.Label(main_frame, text="Port:").grid(row=1, column=0, sticky="w", pady=5)
    port_entry = tk.Entry(main_frame, width=30)
    port_entry.grid(row=1, column=1)
    port_entry.insert(0, "8282")  # default

    # entry message
    tk.Label(main_frame, text="Message:").grid(row=2, column=0, sticky="w", pady=5)
    message_entry = tk.Entry(main_frame, width=30)
    message_entry.grid(row=2, column=1)
    message_entry.insert(0, "default message")  # default 

    def execute_client_test(): #get info from info box and run echo client 
        host = ip_entry.get()
        port_str = port_entry.get()
        message = message_entry.get()

        # input validation
        if not host or not port_str or not message:
            messagebox.showerror("Input Error", "All fields must be filled.", parent=input_window)
            return
        try:
            port = int(port_str)
        except ValueError:
            messagebox.showerror("Input Error", "Port must be a valid number.", parent=input_window)
            return

        # run echo client and show output in main window text area
        output.insert(tk.END, f"Running Echo Client against {host}:{port}...\n")
        result = start_client(host, port, message)
        output.insert(tk.END, result + "\n--------------------------------\n")
        
        input_window.destroy()  # close input window after test

    #button to run echo client test
    send_button = tk.Button(main_frame, text="Send Echo Request", command=execute_client_test)
    send_button.grid(row=3, column=0, columnspan=2, pady=15)
    
    wndw.wait_window(input_window)


def open_echo_choice_window():#when Echo Test button is pressed. open choice window
    choice_window = tk.Toplevel(wndw)
    choice_window.title("Echo Test Role")
    choice_window.geometry("300x150")
    choice_window.resizable(False, False)
    choice_window.transient(wndw)
    choice_window.grab_set()

    label = tk.Label(choice_window, text="Choose your role for the Echo Test:", pady=10)
    label.pack()

    #function to start server
    def run_as_server(): #start server when "Start as Server" is pressed
        output.insert(tk.END, "Starting Echo Server in the background...\n")
        server_thread = threading.Thread(target=start_server, args=('0.0.0.0', 8282, output), daemon=True) #0.0.0.0 to accept connections from other computers
        #daemon=True to auto-close when main program closes
        server_thread.start()
        output.insert(tk.END, "Server is now listening on port 8282\n")
        output.insert(tk.END, "--------------------------------\n")
        choice_window.destroy()  #close

    # function to start client
    def run_as_client():
        choice_window.destroy()  # first close choice window
        open_client_input_window() #after that open input window

    #buttons in the window
    server_button = tk.Button(choice_window, text="Start as Server", command=run_as_server, width=20)
    server_button.pack(pady=5)

    client_button = tk.Button(choice_window, text="Run as Client", command=run_as_client, width=20)
    client_button.pack(pady=5)

    wndw.wait_window(choice_window)

#short function to run SNTP time test
def sntp_time(): 
    output.insert(tk.END, "Getting time from NTP server...\n")

    def worker():
        try:
            result = get_sntp_time_and_compare()
        except Exception as e:
            result = f"Error getting SNTP time: {e}"
        def update_ui():#update ui with result
            output.insert(tk.END, result + "\n")
            output.insert(tk.END, "--------------------------------\n")
        wndw.after(0, update_ui)

    threading.Thread(target=worker, daemon=True).start()

def not_imp():
    output.insert(tk.END, "Not implement yet.\n--------------------------------\n")


#GUI
wndw = tk.Tk()
wndw.title("Network Project")
wndw.geometry("800x600")

menu_cercevesi = tk.Frame(wndw, pady=10)
menu_cercevesi.pack()

output = scrolledtext.ScrolledText(wndw, wrap=tk.WORD)
output.pack(expand=True, fill='both', padx=10, pady=10)

from modules.settings_logging import open_settings_window

butonlar = {
    "Machine Info": machine_info,
    "Echo": open_echo_choice_window,
    "Time": sntp_time,
    "Chat": lambda: open_chat_window(wndw),  
    "Settings": lambda: open_settings_window(wndw), 
    "Help": not_imp,
}

for text, command in butonlar.items():
    buton = tk.Button(menu_cercevesi, text=text, command=command, width=15)
    buton.pack(side=tk.LEFT, padx=5)

wndw.mainloop()
