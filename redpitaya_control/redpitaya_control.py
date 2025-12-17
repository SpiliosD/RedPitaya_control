"""
Main control module for Red Pitaya.
Provides high-level interface for simultaneous signal generation and oscilloscope operation.
"""

import numpy as np
from typing import Optional, Tuple, Dict
from .redpitaya_connection import RedPitayaConnection
from .signal_generator import SignalGenerator
from .oscilloscope import Oscilloscope
from .synchronization import Synchronizer
from .data_acquisition import DataAcquisition
from .config import RedPitayaConfig


class RedPitayaControl:
    """Main control class for Red Pitaya signal generator and oscilloscope."""
    
    def __init__(self, config: Optional[RedPitayaConfig] = None, 
                 data_save_directory: str = "data"):
        """
        Initialize Red Pitaya control system.
        
        Args:
            config: Configuration object (uses default if None)
            data_save_directory: Directory to save acquired data
        """
        self.config = config or RedPitayaConfig()
        self.connection: Optional[RedPitayaConnection] = None
        self.generator: Optional[SignalGenerator] = None
        self.oscilloscope: Optional[Oscilloscope] = None
        self.synchronizer: Optional[Synchronizer] = None
        self.data_acquisition = DataAcquisition(data_save_directory)
        self.connected = False
    
    def connect(self) -> bool:
        """
        Connect to Red Pitaya device.
        
        Returns:
            True if connection successful
        """
        self.connection = RedPitayaConnection(
            self.config.ip_address,
            self.config.port,
            self.config.timeout
        )
        
        if self.connection.connect():
            self.connected = True
            
            # Initialize components
            self.generator = SignalGenerator(self.connection, self.config)
            self.oscilloscope = Oscilloscope(self.connection, self.config)
            self.synchronizer = Synchronizer(
                self.generator, 
                self.oscilloscope, 
                self.connection, 
                self.config
            )
            
            return True
        else:
            self.connected = False
            return False
    
    def disconnect(self):
        """Disconnect from Red Pitaya device."""
        if self.connection:
            self.connection.disconnect()
        self.connected = False
    
    def initialize(self):
        """Initialize and configure Red Pitaya for operation."""
        if not self.connected:
            raise ConnectionError("Not connected to Red Pitaya")
        
        # Reset device
        self.connection.reset()
        
        # Configure generator
        self.generator.configure()
        
        # Configure oscilloscope
        self.oscilloscope.configure()
        
        # Setup synchronization
        self.synchronizer.setup_synchronized_operation()
    
    def acquire_data(self, save: bool = False, 
                    analyze: bool = False) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, Optional[Dict]]:
        """
        Perform synchronized data acquisition.
        
        Args:
            save: Whether to save data to file
            analyze: Whether to perform analysis on data
            
        Returns:
            Tuple of (time_axis, fast_input1, fast_input2, slow_input, analysis_dict)
        """
        if not self.connected:
            raise ConnectionError("Not connected to Red Pitaya")
        
        # Perform synchronized acquisition
        time_axis, data_ch1, data_ch2, data_ch3 = self.synchronizer.synchronized_acquire()
        
        # Perform analysis if requested
        analysis = None
        if analyze:
            analysis = self.data_acquisition.analyze_acquisition(
                time_axis, data_ch1, data_ch2, data_ch3
            )
        
        # Save data if requested
        if save:
            metadata = {
                'config': self.config.to_dict(),
                'analysis': analysis
            }
            self.data_acquisition.save_acquisition(
                time_axis, data_ch1, data_ch2, data_ch3, metadata
            )
        
        return time_axis, data_ch1, data_ch2, data_ch3, analysis
    
    def continuous_acquisition(self, num_acquisitions: int = 10,
                              save: bool = True,
                              delay_between: float = 0.1) -> list:
        """
        Perform multiple acquisitions.
        
        Args:
            num_acquisitions: Number of acquisitions
            save: Whether to save each acquisition
            delay_between: Delay between acquisitions in seconds
            
        Returns:
            List of acquisition results
        """
        if not self.connected:
            raise ConnectionError("Not connected to Red Pitaya")
        
        acquisitions = []
        
        for i in range(num_acquisitions):
            print(f"Acquisition {i+1}/{num_acquisitions}...")
            
            try:
                time_axis, data_ch1, data_ch2, data_ch3, analysis = self.acquire_data(
                    save=save, analyze=True
                )
                
                acquisitions.append({
                    'time_axis': time_axis,
                    'fast_input1': data_ch1,
                    'fast_input2': data_ch2,
                    'slow_input': data_ch3,
                    'analysis': analysis
                })
                
                if i < num_acquisitions - 1:
                    import time
                    time.sleep(delay_between)
                    
            except Exception as e:
                print(f"Acquisition {i+1} failed: {e}")
                continue
        
        return acquisitions
    
    def update_generator_settings(self, frequency: Optional[float] = None,
                                  amplitude: Optional[float] = None,
                                  offset: Optional[float] = None):
        """
        Update signal generator settings.
        
        Args:
            frequency: New frequency in Hz
            amplitude: New amplitude in Volts
            offset: New offset in Volts
        """
        if not self.connected:
            raise ConnectionError("Not connected to Red Pitaya")
        
        if frequency is not None:
            self.generator.set_frequency(frequency)
        if amplitude is not None:
            self.generator.set_amplitude(amplitude)
        if offset is not None:
            self.generator.set_offset(offset)
    
    def __enter__(self):
        """Context manager entry."""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.disconnect()

