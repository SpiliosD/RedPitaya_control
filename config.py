"""
Configuration module for Red Pitaya control system.
Manages device settings, connection parameters, and acquisition parameters.
"""

import json
import os
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class RedPitayaConfig:
    """Configuration class for Red Pitaya device settings."""
    
    # Connection settings
    ip_address: str = "192.168.1.100"
    port: int = 5000
    
    # Signal generator settings
    generator_channel: int = 1  # Output channel (1 or 2)
    waveform_type: str = "SAWU"  # SAWU for rising sawtooth
    frequency: float = 1000.0  # Hz
    amplitude: float = 1.0  # Volts
    offset: float = 0.0  # Volts
    generator_enabled: bool = True
    
    # Oscilloscope settings
    fast_input1_gain: str = "HV"  # HV (high voltage) or LV (low voltage)
    fast_input2_gain: str = "HV"
    slow_input_gain: str = "HV"
    decimation: int = 8  # Decimation factor (1, 8, 64, 1024, 8192, 65536)
    buffer_size: int = 16384  # Red Pitaya buffer size
    
    # Trigger settings
    trigger_source: str = "CH1_PE"  # CH1_PE, CH1_NE, CH2_PE, CH2_NE, EXT_PE, EXT_NE, AWG_PE, AWG_NE
    trigger_level: float = 0.5  # Volts
    trigger_delay: int = 0  # Samples
    
    # Data acquisition settings
    timeout: float = 5.0  # Seconds
    sampling_rate: Optional[float] = None  # Will be calculated based on decimation
    
    def __post_init__(self):
        """Calculate sampling rate based on decimation."""
        # Red Pitaya base sampling rate is 125 MSps
        base_rate = 125e6
        self.sampling_rate = base_rate / self.decimation
    
    def to_dict(self) -> dict:
        """Convert configuration to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: dict) -> 'RedPitayaConfig':
        """Create configuration from dictionary."""
        return cls(**data)
    
    def save_to_file(self, filepath: str):
        """Save configuration to JSON file."""
        with open(filepath, 'w') as f:
            json.dump(self.to_dict(), f, indent=4)
    
    @classmethod
    def load_from_file(cls, filepath: str) -> 'RedPitayaConfig':
        """Load configuration from JSON file."""
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Configuration file not found: {filepath}")
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        return cls.from_dict(data)


# Default configuration instance
default_config = RedPitayaConfig()

