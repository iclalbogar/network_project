import socket

def get_machine_info():
    #get and return the machine information of hostname and Ip address.
    
    try:
        host_name = socket.gethostname()
        ip_address = socket.gethostbyname(host_name)
        return {
            'hostname': host_name,
            'ip_address': ip_address
        }
    #returning error message 
    except Exception as e:
        return {
            'An error occurred while retrieving machine information.': str(e)
        }
    

def get_remote_machine_info():
    remote_host = 'www.python.org' # example remote host
    try:
        remote_ip = socket.gethostbyname(remote_host)
        return {
            'remote_hostname': remote_host,
            'remote_ip_address': remote_ip
        }
    except Exception as e:
        return {
            'An error occurred while retrieving remote machine information.': str(e)
        }               
    
if __name__ == "__main__":
    print("Running Machine Info Module Test...")
    
    bilgiler = get_machine_info() #get machine info

    print(bilgiler) #print machine info
    
    print("Test is complete!!")