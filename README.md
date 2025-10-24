# Network Communication Project

This is a network communication application developed using Python. The project includes basic networking functionalities such as a simple chat application, SNTP client, and network settings management.

## Features

- **Simple Chat Application**: Two-way text communication over TCP/IP
- **SNTP Client**: Time synchronization using Network Time Protocol
- **Network Settings Management**: 
  - Socket configuration (buffer size, timeout, blocking mode)
  - IP blocking system
  - Comprehensive logging
  - Error handling

## Installation

### Requirements

- Python 3.10 or higher
- pip (Python package manager)
- tkinter (for GUI)

### Step-by-Step Installation

1. Clone the project:
```bash
git clone https://github.com/iclalbogar/network_project.git
cd network_project
```

2. (Recommended) Create and activate a virtual environment:
```bash
# For Linux/MacOS
python3 -m venv venv
source venv/bin/activate

# For Windows
python -m venv venv
venv\Scripts\activate
```

3. Install required packages:
```bash
pip install -r requirements.txt
```

## Usage

### Starting the Main Application

```bash
python main.py
```

### Opening the Settings Interface

Either click the "Settings" button in the main application or directly:

```python
from modules.settings_logging import open_settings_window
import tkinter as tk

root = tk.Tk()
open_settings_window(root)
root.mainloop()
```

### Using the SNTP Client

```python
from modules.sntp_client import SNTPClient

client = SNTPClient()
current_time = client.get_time()
print(f"Server Time: {current_time}")
```

## Project Structure

```
network_project/
├── main.py                 # Main application
├── config/
│   └── settings.json      # Configuration file
├── logs/                  # Log files
└── modules/
    ├── __init__.py
    ├── echo_test.py       # Test module
    ├── machine_info.py    # Machine information
    ├── settings_logging.py # Settings and logging
    ├── simple_chat.py     # Chat application
    └── sntp_client.py     # SNTP client
```

## Settings

Settings are stored in the `config/settings.json` file and include the following categories:

### Network Settings
- Buffer Size: Data transfer size
- Socket Timeout: Connection timeout
- Default Port: Default port number
- Blocking Mode: Socket blocking mode
- Blocked IPs: List of blocked IP addresses

### Logging Settings
- Log Level: Logging level (DEBUG, INFO, etc.)
- Max File Size: Maximum log file size
- Backup Count: Number of backup log files
- Log Destinations: Console and/or file logging

### Error Handling
- Max Retries: Maximum number of retry attempts
- Retry Delay: Wait time between retries
- Critical Errors: List of critical errors

## Troubleshooting

### tkinter Error
If tkinter is not installed:

```bash
# For Debian/Ubuntu
sudo apt-get install python3-tk

# For Fedora
sudo dnf install python3-tkinter

# For macOS (Homebrew)
brew install python-tk
```

## Screenshot Outputs

![image](./screenshots/1.png)
![image](./screenshots/2.png)
![image](./screenshots/3.png)
![image](./screenshots/7.png)
![image](./screenshots/8.png)


