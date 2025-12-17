"""
Signal generator module for Red Pitaya.
Handles configuration and control of signal generation.
"""

import time
from typing import Optional
from .redpitaya_connection import RedPitayaConnection
from .config import RedPitayaConfig


class SignalGenerator:
    """Controls Red Pitaya signal generator functionality."""
    
    def __init__(self, connection: RedPitayaConnection, config: RedPitayaConfig):
        """
        Initialize signal generator.
        
        Args:
            connection: Red Pitaya connection object
            config: Configuration object
        """
        self.connection = connection
        self.config = config
        self.channel = config.generator_channel
    
    def configure(self):
        """Configure signal generator according to settings."""
        # Reset generator
        self.connection.send_command('GEN:RST', wait_response=False)
        time.sleep(0.1)
        
        # Set waveform type (SAWU for rising sawtooth)
        self.connection.send_command(f'SOUR{self.channel}:FUNC {self.config.waveform_type}', wait_response=False)
        
        # Set frequency
        self.connection.send_command(f'SOUR{self.channel}:FREQ:FIX {self.config.frequency}', wait_response=False)
        
        # Set amplitude
        self.connection.send_command(f'SOUR{self.channel}:VOLT {self.config.amplitude}', wait_response=False)
        
        # Set offset
        self.connection.send_command(f'SOUR{self.channel}:VOLT:OFFS {self.config.offset}', wait_response=False)
        
        # Set trigger source to internal
        self.connection.send_command(f'SOUR{self.channel}:TRIG:SOUR INT', wait_response=False)
        
        # Enable or disable output
        if self.config.generator_enabled:
            self.connection.send_command(f'OUTPUT{self.channel}:STATE ON', wait_response=False)
        else:
            self.connection.send_command(f'OUTPUT{self.channel}:STATE OFF', wait_response=False)
        
        time.sleep(0.1)
    
    def start(self):
        """Start signal generation."""
        self.connection.send_command(f'OUTPUT{self.channel}:STATE ON', wait_response=False)
    
    def stop(self):
        """Stop signal generation."""
        self.connection.send_command(f'OUTPUT{self.channel}:STATE OFF', wait_response=False)
    
    def trigger(self):
        """Manually trigger signal generation."""
        self.connection.send_command(f'SOUR{self.channel}:TRIG:INT', wait_response=False)
    
    def set_frequency(self, frequency: float):
        """
        Set signal frequency.
        
        Args:
            frequency: Frequency in Hz
        """
        self.config.frequency = frequency
        self.connection.send_command(f'SOUR{self.channel}:FREQ:FIX {frequency}', wait_response=False)
    
    def set_amplitude(self, amplitude: float):
        """
        Set signal amplitude.
        
        Args:
            amplitude: Amplitude in Volts
        """
        self.config.amplitude = amplitude
        self.connection.send_command(f'SOUR{self.channel}:VOLT {amplitude}', wait_response=False)
    
    def set_offset(self, offset: float):
        """
        Set signal offset.
        
        Args:
            offset: Offset in Volts
        """
        self.config.offset = offset
        self.connection.send_command(f'SOUR{self.channel}:VOLT:OFFS {offset}', wait_response=False)

