"""
Red Pitaya connection module.
Handles TCP/IP communication with Red Pitaya using SCPI commands.
"""

import socket
import time
from typing import Optional, Tuple


class RedPitayaConnection:
    """Manages connection and communication with Red Pitaya via SCPI."""
    
    def __init__(self, ip_address: str, port: int = 5000, timeout: float = 5.0):
        """
        Initialize Red Pitaya connection.
        
        Args:
            ip_address: IP address of the Red Pitaya device
            port: Port number (default 5000 for SCPI)
            timeout: Connection timeout in seconds
        """
        self.ip_address = ip_address
        self.port = port
        self.timeout = timeout
        self.socket: Optional[socket.socket] = None
        self.connected = False
    
    def connect(self) -> bool:
        """
        Establish connection to Red Pitaya.
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(self.timeout)
            self.socket.connect((self.ip_address, self.port))
            self.connected = True
            return True
        except Exception as e:
            print(f"Connection error: {e}")
            self.connected = False
            return False
    
    def disconnect(self):
        """Close connection to Red Pitaya."""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.socket = None
        self.connected = False
    
    def send_command(self, command: str, wait_response: bool = True) -> Optional[str]:
        """
        Send SCPI command to Red Pitaya.
        
        Args:
            command: SCPI command string
            wait_response: Whether to wait for and return response
            
        Returns:
            Response string if wait_response is True, None otherwise
        """
        if not self.connected or not self.socket:
            raise ConnectionError("Not connected to Red Pitaya")
        
        try:
            # Send command
            self.socket.sendall((command + '\n').encode())
            
            if wait_response:
                # Receive response
                response = self.socket.recv(4096).decode().strip()
                return response
            return None
        except Exception as e:
            print(f"Error sending command '{command}': {e}")
            raise
    
    def query(self, command: str) -> str:
        """
        Send query command and return response.
        
        Args:
            command: SCPI query command (ending with ?)
            
        Returns:
            Response string
        """
        return self.send_command(command, wait_response=True)
    
    def reset(self):
        """Reset Red Pitaya to default state."""
        self.send_command('GEN:RST', wait_response=False)
        self.send_command('ACQ:RST', wait_response=False)
        time.sleep(0.1)
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()

