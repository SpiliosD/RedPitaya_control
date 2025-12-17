"""
Synchronization module for coordinating signal generator and oscilloscope.
Ensures proper timing and triggering between generation and acquisition.
"""

import time
from typing import Optional
from redpitaya_connection import RedPitayaConnection
from signal_generator import SignalGenerator
from oscilloscope import Oscilloscope
from config import RedPitayaConfig


class Synchronizer:
    """Manages synchronization between signal generator and oscilloscope."""
    
    def __init__(self, generator: SignalGenerator, oscilloscope: Oscilloscope, 
                 connection: RedPitayaConnection, config: RedPitayaConfig):
        """
        Initialize synchronizer.
        
        Args:
            generator: Signal generator instance
            oscilloscope: Oscilloscope instance
            connection: Red Pitaya connection
            config: Configuration object
        """
        self.generator = generator
        self.oscilloscope = oscilloscope
        self.connection = connection
        self.config = config
    
    def setup_synchronized_operation(self):
        """Configure generator and oscilloscope for synchronized operation."""
        # Configure generator with internal trigger
        self.generator.configure()
        
        # Configure oscilloscope to trigger on generator output
        # Option 1: Trigger on generator signal via input channel
        # Option 2: Use AWG trigger source if available
        self.oscilloscope.configure()
        
        # If using AWG trigger, set trigger source to generator
        if 'AWG' in self.config.trigger_source:
            # Trigger on generated signal
            pass
        else:
            # Trigger on one of the input channels that receives the generated signal
            pass
    
    def synchronized_acquire(self) -> tuple:
        """
        Perform synchronized acquisition: generate signal and acquire data.
        
        Returns:
            Tuple of (time_axis, fast_input1_data, fast_input2_data, slow_input_data)
        """
        # Ensure generator is running
        if not self.config.generator_enabled:
            self.generator.start()
        
        # Start acquisition
        self.oscilloscope.start_acquisition()
        
        # Optionally trigger generator manually for synchronization
        # This ensures both start at the same time
        if self.config.generator_enabled:
            self.generator.trigger()
        
        # Wait for oscilloscope trigger
        if not self.oscilloscope.wait_for_trigger(timeout=self.config.timeout):
            raise TimeoutError("Synchronized acquisition trigger timeout")
        
        # Small delay to ensure data is ready
        time.sleep(0.01)
        
        # Acquire data from all channels
        data_ch1, data_ch2, data_ch3 = self.oscilloscope.acquire_all_channels()
        
        # Get time axis
        time_axis = self.oscilloscope.get_time_axis()
        
        return time_axis, data_ch1, data_ch2, data_ch3
    
    def continuous_acquire(self, num_acquisitions: int = 1, 
                          delay_between: float = 0.1) -> list:
        """
        Perform multiple synchronized acquisitions.
        
        Args:
            num_acquisitions: Number of acquisitions to perform
            delay_between: Delay between acquisitions in seconds
            
        Returns:
            List of acquisition tuples
        """
        acquisitions = []
        
        for i in range(num_acquisitions):
            try:
                result = self.synchronized_acquire()
                acquisitions.append(result)
                
                if i < num_acquisitions - 1:
                    time.sleep(delay_between)
            except Exception as e:
                print(f"Acquisition {i+1} failed: {e}")
                continue
        
        return acquisitions

