import socket
import sys 
import argparse
import tkinter as tk 

def start_server(host, port, text_widget):#updated to accept text_widget parameter 
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        srv.bind((host, port))
        srv.listen(5)
        text_widget.insert(tk.END, f"Listening on port: {port}\n")
    except socket.error as msg:
        text_widget.insert(tk.END, f"Error binding to port: {msg}\n")
        return 

    # server main loop
    while True:
        try:
            connection, addr = srv.accept()
            text_widget.insert(tk.END, f"Connected by {addr[0]}:{addr[1]}\n")

            data = connection.recv(1024)
            if data:
                decoded_message = data.decode('utf-8')
                text_widget.insert(tk.END, f"Received message: '{decoded_message}'\n") #print received message to gui
                connection.sendall(data) #send back the received data
                text_widget.insert(tk.END, "Echo sent back.\n--------------------------------\n")
            
            connection.close()

        except KeyboardInterrupt:
            break
        except Exception as e:
            text_widget.insert(tk.END, f"An error occurred: {e}\n")
            break
    srv.close()


def start_client(host, port, message):
    
    # create socket 
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    except socket.error as e:
        return f"Error creating socket: {e}"

    #connect to server 
    try:
        s.connect((host, port))
        print("Connected to server: %s:%s" % (host, port))
    except socket.gaierror as e:
        return f"Address-related error: {e}"
    except socket.error as e:
        return f"Connection error: {e}"

    #send data 
    try:
        print("Sending message: '%s'" % message)
        # Instead of an HTTP GET request, we send the user's message.
        s.sendall(message.encode('utf-8'))
    except socket.error as e:
        return f"Error sending data: {e}"
       
    # receiving data 
    try:
        buf = s.recv(1024)
        received_message = buf.decode('utf-8')
        result_log = (f"Sent: '{message}'\n"
                      f"Received: '{received_message}'\n\n")
        
        if message == received_message:
            return result_log + "SUCCESS: Sent and received messages are identical."
        else:
            return result_log + "FAILURE: Messages are different."

    except socket.error as e:
        return f"Error receiving data: {e}"
        
    
    s.close()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Socket Echo Test') #setup argument parser
    parser.add_argument('role', choices=['server', 'client'], help='Run as a server or client')
    parser.add_argument('--host', action="store", dest="host", default='127.0.0.1')
    parser.add_argument('--port', action="store", dest="port", type=int, default=8282)
    parser.add_argument('--message', action="store", dest="message", default="Default test message.")
    
    given_args = parser.parse_args()
    host = given_args.host #get host from arguments
    port = given_args.port #get port from arguments
    
    if given_args.role == 'server':
        start_server(host, port)
    else:
        message = given_args.message
        start_client(host, port, message)