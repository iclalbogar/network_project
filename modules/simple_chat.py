import tkinter as tk 
from tkinter import scrolledtext, messagebox
import threading
import socket
import traceback
from datetime import datetime 

# local imports
from .settings_logging import NetworkSettings, NetworkLogger, ErrorHandler
import os

from .settings_logging import NetworkSettings, NetworkLogger, ErrorHandler

#constants
ENC = 'utf-8'

# initialize logger for global use
logger = NetworkLogger()

def open_chat_window(parent=None):
    parent = parent or tk._default_root
    win = tk.Toplevel(parent)
    win.title("Chat")
    win.geometry("700x420")
    win.minsize(600, 400)  # minimum window size
    win.resizable(True, True)
    win.transient(parent)
    win.lift()  #breing window to front

    # top frame: use grid for reliable layout
    top = tk.Frame(win, pady=6)
    top.pack(fill="x", padx=6)

    role_var = tk.StringVar(value="server") # default to server role
    rb_server = tk.Radiobutton(top, text="Server", variable=role_var, value="server")
    rb_client = tk.Radiobutton(top, text="Client", variable=role_var, value="client")
    rb_server.grid(row=0, column=0, padx=(0,6))
    rb_client.grid(row=0, column=1, padx=(0,12))

    tk.Label(top, text="Host/IP:").grid(row=0, column=2, sticky="e") # label for Host/IP 
    host_entry = tk.Entry(top, width=30)
    host_entry.grid(row=0, column=3, padx=(4,12), sticky="we")
    host_entry.insert(0, "0.0.0.0")

    tk.Label(top, text="Port:").grid(row=0, column=4, sticky="e")
    port_entry = tk.Entry(top, width=8)
    port_entry.grid(row=0, column=5, padx=(4,8))
    port_entry.insert(0, "9009")

    start_btn = tk.Button(top, text="Start / Connect") # start/Connect button
    start_btn.grid(row=0, column=6, padx=(8,4))

    status_label = tk.Label(top, text="Not connected", fg="blue") # status label
    status_label.grid(row=0, column=7, sticky="e", padx=(8,0))

    #make grid columns expand nicely
    top.grid_columnconfigure(3, weight=1)

    #chat display with message history
    chat_area = scrolledtext.ScrolledText(win, state="disabled", wrap="word", height=20)
    chat_area.pack(expand=True, fill="both", padx=8, pady=6)
    chat_area.tag_configure('sent', foreground='blue')  #sent messages is blue
    chat_area.tag_configure('received', foreground='green')  #received messages is green
    chat_area.tag_configure('system', foreground='red')  #system messages in red

    #bottom: message entry and send / disconnect buttons 
    bottom = tk.Frame(win)
    bottom.pack(fill="x", padx=6, pady=(0,6))
    bottom.grid_columnconfigure(0, weight=1)  #make message entry expand

    msg_entry = tk.Entry(bottom, width=50)  #set a reasonable minimum width
    msg_entry.grid(row=0, column=0, sticky="ew", padx=(0,6))

    send_btn = tk.Button(bottom, text="Send", width=10, state="disabled")
    send_btn.grid(row=0, column=1, padx=4)
    
    disconnect_btn = tk.Button(bottom, text="Disconnect", width=10, state="disabled")
    disconnect_btn.grid(row=0, column=2, padx=4)

    #networking state
    session = {"sock": None, "conn": None, "recv_thread": None, "running": False, "is_server": False}

    def append(text, tag=None):
        chat_area.configure(state="normal")
        timestamp = datetime.now().strftime("%H:%M:%S")
        message = f"[{timestamp}] {text}\n"
        chat_area.insert(tk.END, message, tag)
        chat_area.see(tk.END)
        chat_area.configure(state="disabled")
        
        #save to log file
        log_file = f"chat_log_{datetime.now().strftime('%Y%m%d')}.txt"
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(message)

    def set_status(text, fg="blue"):
        status_label.config(text=text, fg=fg)

    def recv_loop(sock):
        settings = NetworkSettings()
        error_handler = ErrorHandler()
        buf = b""
        try:
            while session["running"]:
                try:
                    data = sock.recv(settings.buffer_size)
                    if not data:
                        break
                    buf += data
                    while b"\n" in buf:
                        line, buf = buf.split(b"\n", 1)
                        try:
                            text = line.decode(ENC, errors="replace")
                            win.after(0, append, f"Peer: {text}", 'received')  #received messages in green
                        except Exception as e:
                            logger.error(f"Decode error: {e}")
                            win.after(0, append, "<decode error>", 'system')
                except socket.timeout:
                    continue  #vontinue on timeout
                except Exception as e:
                    if not error_handler.handle_network_error(e, "Receive"):
                        break  #break loop on critical error
        except Exception as e:
            logger.error(f"Receive thread error: {e}")
            win.after(0, append, f"Receive error: {str(e)}", 'system')  #error messages in red
        finally:
            win.after(0, on_disconnect)

    def start_server():
        settings = NetworkSettings()
        host = host_entry.get().strip() or "0.0.0.0"
        try:
            port = int(port_entry.get().strip())
            if port < 1024 or port > 65535:
                raise ValueError("Port must be between 1024 and 65535")
        except ValueError as e:
            messagebox.showerror("Port Error", str(e), parent=win)
            return
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        #configure socket with settings
        settings.configure_socket(srv)
        try:
            srv.bind((host, port))
            srv.listen(1)
        except Exception as e:
            srv.close()
            messagebox.showerror("Bind Error", f"Could not bind/listen: {e}", parent=win)
            return

        set_status(f"Listening on {host}:{port}", "green")
        append(f"[Server] Listening on {host}:{port} - waiting for a client...", 'system')
        def accept_thread():
            try:
                conn, addr = srv.accept()
                session["conn"] = conn
                session["sock"] = conn
                session["running"] = True
                session["is_server"] = True
                win.after(0, set_status, f"Connected to {addr[0]}:{addr[1]}", "green")
                win.after(0, append, f"[Server] Client connected: {addr[0]}:{addr[1]}")
                disconnect_btn.config(state="normal")
                send_btn.config(state="normal")
                session["recv_thread"] = threading.Thread(target=recv_loop, args=(conn,), daemon=True)
                session["recv_thread"].start()
            except Exception as e:
                win.after(0, append, f"[Server] Accept error: {e}")
                win.after(0, set_status, "Not connected", "red")
                try:
                    srv.close()
                except:
                    pass

        threading.Thread(target=accept_thread, daemon=True).start()
        session["server_sock"] = srv

    def start_client():
        settings = NetworkSettings()
        host = host_entry.get().strip()
        if not host:
            messagebox.showerror("Connection Error", "Please enter a valid host/IP address", parent=win)
            return
            
        try:
            port = int(port_entry.get().strip())
            if port < 1024 or port > 65535:
                raise ValueError("Port must be between 1024 and 65535")
        except ValueError as e:
            messagebox.showerror("Port Error", str(e), parent=win)
            return
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # Configure socket with settings
        settings.configure_socket(sock)
        try:
            sock.connect((host, port))
        except Exception as e:
            sock.close()
            messagebox.showerror("Connect Error", f"Could not connect to {host}:{port}\n{e}", parent=win)
            return
        session["sock"] = sock
        session["conn"] = sock
        session["running"] = True
        session["is_server"] = False
        disconnect_btn.config(state="normal")
        send_btn.config(state="normal")
        set_status(f"Connected to {host}:{port}", "green")
        append(f"[Client] Connected to {host}:{port}")
        session["recv_thread"] = threading.Thread(target=recv_loop, args=(sock,), daemon=True)
        session["recv_thread"].start()

    def on_start_connect():
        role = role_var.get()
        if role == "server":
            #listen on all interfaces by default for server
            host_entry.delete(0, tk.END)
            host_entry.insert(0, "0.0.0.0")
            start_server()
        else:
            #use localhost by default for client
            if not host_entry.get().strip():
                host_entry.delete(0, tk.END)
                host_entry.insert(0, "127.0.0.1")
            start_client()

    def send_message(*args):  # *args to handle both button click and Enter key
        text = msg_entry.get().strip()
        if not text or not session.get("conn"):
            return
        try:
            session["conn"].sendall((text + "\n").encode(ENC))
            append(f"You: {text}", 'sent')
            msg_entry.delete(0, tk.END)
            msg_entry.focus_set()  # keep focus on message entry
        except Exception as e:
            append(f"[Send error] {e}", 'system') 
            on_disconnect()

    def on_disconnect():#disconnect and clean up
        if not session["running"] and session.get("sock") is None:
            set_status("Not connected", "blue")
            disconnect_btn.config(state="disabled")
            send_btn.config(state="disabled")
            return
        session["running"] = False
        try:
            if session.get("conn"):
                session["conn"].close()
        except:
            pass
        try:
            if session.get("server_sock"):
                session["server_sock"].close()
        except:
            pass
        session["sock"] = None
        session["conn"] = None
        set_status("Not connected", "blue")
        disconnect_btn.config(state="disabled")
        send_btn.config(state="disabled")
        append("[Disconnected]")

    #configure and wire up all buttons and bindings
    start_btn.config(command=on_start_connect)
    send_btn.config(command=send_message, state="disabled")
    disconnect_btn.config(command=on_disconnect, state="disabled")
    
    #bind keyboard shortcuts
    win.bind('<Return>', send_message)  #enter key for sending messages
    msg_entry.bind('<Return>', send_message)
    
    #update role-specific defaults
    def update_defaults(*args):
        if role_var.get() == "server":
            host_entry.delete(0, tk.END)
            host_entry.insert(0, "0.0.0.0")
        else:
            if host_entry.get().strip() == "0.0.0.0":
                host_entry.delete(0, tk.END)
                host_entry.insert(0, "127.0.0.1")
    
    #track role changes
    role_var.trace_add("write", update_defaults)

    def on_close():
        on_disconnect()
        win.destroy()

    win.protocol("WM_DELETE_WINDOW", on_close)
    msg_entry.bind("<Return>", lambda e: send_message())
    msg_entry.focus_set()