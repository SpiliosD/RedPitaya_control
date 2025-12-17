"""
Oscilloscope module for Red Pitaya.
Handles configuration and data acquisition from input channels.
"""

import time
import numpy as np
from typing import Tuple, Optional
from .redpitaya_connection import RedPitayaConnection
from .config import RedPitayaConfig


class Oscilloscope:
    """Controls Red Pitaya oscilloscope functionality."""
    
    def __init__(self, connection: RedPitayaConnection, config: RedPitayaConfig):
        """
        Initialize oscilloscope.
        
        Args:
            connection: Red Pitaya connection object
            config: Configuration object
        """
        self.connection = connection
        self.config = config
    
    def configure(self):
        """Configure oscilloscope according to settings."""
        # Reset acquisition
        self.connection.send_command('ACQ:RST', wait_response=False)
        time.sleep(0.1)
        
        # Configure fast input channels (IN1 and IN2)
        self.connection.send_command(f'ACQ:SOUR1:GAIN {self.config.fast_input1_gain}', wait_response=False)
        self.connection.send_command(f'ACQ:SOUR2:GAIN {self.config.fast_input2_gain}', wait_response=False)
        
        # Configure slow input channel (IN3)
        # Note: Red Pitaya may have different channel numbering for slow inputs
        # Adjust based on your specific Red Pitaya model
        self.connection.send_command(f'ACQ:SOUR3:GAIN {self.config.slow_input_gain}', wait_response=False)
        
        # Set decimation
        self.connection.send_command(f'ACQ:DEC {self.config.decimation}', wait_response=False)
        
        # Configure trigger
        self.connection.send_command(f'ACQ:TRIG:LEV {self.config.trigger_level}', wait_response=False)
        self.connection.send_command(f'ACQ:TRIG {self.config.trigger_source}', wait_response=False)
        
        # Set trigger delay
        if self.config.trigger_delay > 0:
            self.connection.send_command(f'ACQ:TRIG:DLY {self.config.trigger_delay}', wait_response=False)
        
        time.sleep(0.1)
    
    def start_acquisition(self):
        """Start data acquisition."""
        self.connection.send_command('ACQ:START', wait_response=False)
    
    def wait_for_trigger(self, timeout: float = 5.0) -> bool:
        """
        Wait for trigger condition to be met.
        
        Args:
            timeout: Maximum time to wait in seconds
            
        Returns:
            True if triggered, False if timeout
        """
        start_time = time.time()
        while time.time() - start_time < timeout:
            status = self.connection.query('ACQ:TRIG:STAT?')
            if status.strip() == 'TD':
                return True
            time.sleep(0.01)
        return False
    
    def get_data(self, channel: int) -> np.ndarray:
        """
        Retrieve data from specified channel.
        
        Args:
            channel: Channel number (1, 2, or 3)
            
        Returns:
            NumPy array of voltage values
        """
        # Request data using query (which handles response properly)
        response = self.connection.query(f'ACQ:SOUR{channel}:DATA?')
        
        # SCPI data format: #<header_length><data_length><data>
        # Example: #800016384,0.1,0.2,0.3,...
        data_str = response.strip()
        
        # Parse SCPI block data format
        if data_str.startswith('#'):
            # Find the header length digit
            header_len = int(data_str[1])
            # Extract data length
            data_len = int(data_str[2:2+header_len])
            # Extract actual data (skip header)
            data_start = 2 + header_len
            data_str = data_str[data_start:]
        
        # Convert to numpy array
        # Try comma-separated first (most common)
        try:
            data = np.fromstring(data_str, sep=',', dtype=np.float32)
        except:
            try:
                # Try space-separated
                data = np.fromstring(data_str, sep=' ', dtype=np.float32)
            except:
                # Last resort: split and convert manually
                parts = data_str.split(',')
                if len(parts) == 1:
                    parts = data_str.split()
                data = np.array([float(x) for x in parts if x.strip()], dtype=np.float32)
        
        return data
    
    def acquire_all_channels(self) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        """
        Acquire data from all three channels simultaneously.
        
        Returns:
            Tuple of (fast_input1_data, fast_input2_data, slow_input_data)
        """
        # Start acquisition
        self.start_acquisition()
        
        # Wait for trigger
        if not self.wait_for_trigger(timeout=self.config.timeout):
            raise TimeoutError("Acquisition trigger timeout")
        
        # Small delay to ensure data is ready
        time.sleep(0.01)
        
        # Get data from all channels
        data_ch1 = self.get_data(1)  # Fast input 1
        data_ch2 = self.get_data(2)  # Fast input 2
        data_ch3 = self.get_data(3)  # Slow input
        
        return data_ch1, data_ch2, data_ch3
    
    def get_time_axis(self) -> np.ndarray:
        """
        Generate time axis for acquired data.
        
        Returns:
            NumPy array of time values in seconds
        """
        dt = 1.0 / self.config.sampling_rate
        return np.arange(self.config.buffer_size) * dt

