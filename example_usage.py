"""
Example usage script demonstrating various Red Pitaya control scenarios.
"""

from redpitaya_control import RedPitayaControl
from config import RedPitayaConfig
import numpy as np
import matplotlib.pyplot as plt


def example_basic_acquisition():
    """Example: Basic single acquisition."""
    print("=" * 60)
    print("Example 1: Basic Single Acquisition")
    print("=" * 60)
    
    config = RedPitayaConfig(
        ip_address="192.168.1.100",  # Update with your IP
        frequency=1000.0,
        amplitude=1.0
    )
    
    with RedPitayaControl(config) as rp:
        rp.initialize()
        time_axis, ch1, ch2, ch3, analysis = rp.acquire_data(save=True, analyze=True)
        print(f"Acquired {len(time_axis)} samples")
        print(f"Analysis: {analysis}")


def example_multiple_acquisitions():
    """Example: Multiple acquisitions with statistics."""
    print("=" * 60)
    print("Example 2: Multiple Acquisitions")
    print("=" * 60)
    
    config = RedPitayaConfig(
        ip_address="192.168.1.100",
        frequency=2000.0,
        amplitude=2.0
    )
    
    with RedPitayaControl(config) as rp:
        rp.initialize()
        acquisitions = rp.continuous_acquisition(
            num_acquisitions=5,
            save=True,
            delay_between=0.2
        )
        print(f"Completed {len(acquisitions)} acquisitions")


def example_dynamic_configuration():
    """Example: Changing generator settings during operation."""
    print("=" * 60)
    print("Example 3: Dynamic Configuration")
    print("=" * 60)
    
    config = RedPitayaConfig(
        ip_address="192.168.1.100",
        frequency=1000.0,
        amplitude=1.0
    )
    
    with RedPitayaControl(config) as rp:
        rp.initialize()
        
        # Acquire at initial settings
        print("Acquiring at 1 kHz, 1 V...")
        time_axis1, ch1_1, ch2_1, ch3_1, _ = rp.acquire_data()
        
        # Change frequency and amplitude
        print("Changing to 2 kHz, 2 V...")
        rp.update_generator_settings(frequency=2000.0, amplitude=2.0)
        
        # Acquire at new settings
        print("Acquiring at new settings...")
        time_axis2, ch1_2, ch2_2, ch3_2, _ = rp.acquire_data()
        
        print("Acquisition complete with different settings")


def example_custom_configuration():
    """Example: Loading configuration from file."""
    print("=" * 60)
    print("Example 4: Custom Configuration from File")
    print("=" * 60)
    
    # Create and save custom configuration
    config = RedPitayaConfig(
        ip_address="192.168.1.100",
        frequency=5000.0,
        amplitude=0.5,
        decimation=64,
        trigger_level=0.25
    )
    config.save_to_file("custom_config.json")
    print("Configuration saved to custom_config.json")
    
    # Load configuration
    loaded_config = RedPitayaConfig.load_from_file("custom_config.json")
    print(f"Loaded configuration: {loaded_config.frequency} Hz, {loaded_config.amplitude} V")
    
    with RedPitayaControl(loaded_config) as rp:
        rp.initialize()
        time_axis, ch1, ch2, ch3, _ = rp.acquire_data(save=True)
        print(f"Acquired data with custom settings")


def example_data_analysis():
    """Example: Advanced data analysis."""
    print("=" * 60)
    print("Example 5: Data Analysis")
    print("=" * 60)
    
    config = RedPitayaConfig(ip_address="192.168.1.100")
    
    with RedPitayaControl(config) as rp:
        rp.initialize()
        time_axis, ch1, ch2, ch3, analysis = rp.acquire_data(analyze=True)
        
        # Additional analysis
        print("\nDetailed Analysis:")
        print(f"Sampling rate: {analysis.get('sampling_rate', 'N/A'):.2e} Hz")
        print(f"Duration: {analysis.get('duration', 'N/A'):.6f} s")
        
        for channel in ['fast_input1', 'fast_input2', 'slow_input']:
            if channel in analysis:
                stats = analysis[channel]
                print(f"\n{channel}:")
                print(f"  Mean: {stats['mean']:.4f} V")
                print(f"  Std Dev: {stats['std']:.4f} V")
                print(f"  RMS: {stats['rms']:.4f} V")
                print(f"  Peak-to-Peak: {stats['peak_to_peak']:.4f} V")


if __name__ == "__main__":
    # Uncomment the example you want to run
    
    # example_basic_acquisition()
    # example_multiple_acquisitions()
    # example_dynamic_configuration()
    # example_custom_configuration()
    # example_data_analysis()
    
    print("\nPlease uncomment an example function to run it.")
    print("Make sure to update the IP address in the configuration!")

