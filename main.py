"""
Main script for Red Pitaya control system.
Demonstrates simultaneous signal generation and oscilloscope operation.
"""

import numpy as np
import matplotlib.pyplot as plt
from redpitaya_control import RedPitayaControl
from config import RedPitayaConfig


def main():
    """Main function demonstrating Red Pitaya control."""
    
    # Create configuration
    # Update IP address to match your Red Pitaya device
    config = RedPitayaConfig(
        ip_address="192.168.1.100",  # Change to your Red Pitaya IP
        port=5000,
        
        # Signal generator settings
        generator_channel=1,
        waveform_type="SAWU",  # Rising sawtooth
        frequency=1000.0,  # 1 kHz
        amplitude=1.0,  # 1 V
        offset=0.0,
        generator_enabled=True,
        
        # Oscilloscope settings
        fast_input1_gain="HV",
        fast_input2_gain="HV",
        slow_input_gain="HV",
        decimation=8,  # 15.625 MSps sampling rate
        
        # Trigger settings
        trigger_source="CH1_PE",  # Trigger on positive edge of channel 1
        trigger_level=0.5,  # 0.5 V trigger level
        trigger_delay=0,
        
        # Timeout
        timeout=5.0
    )
    
    # Create control instance
    rp = RedPitayaControl(config, data_save_directory="data")
    
    try:
        # Connect to device
        print("Connecting to Red Pitaya...")
        if not rp.connect():
            print("Failed to connect to Red Pitaya. Please check:")
            print(f"  - IP address: {config.ip_address}")
            print(f"  - Network connection")
            print(f"  - Red Pitaya is powered on and accessible")
            return
        
        print("Connected successfully!")
        
        # Initialize device
        print("Initializing device...")
        rp.initialize()
        print("Device initialized.")
        
        # Perform single acquisition
        print("\nPerforming data acquisition...")
        time_axis, data_ch1, data_ch2, data_ch3, analysis = rp.acquire_data(
            save=True,
            analyze=True
        )
        
        print(f"Acquisition complete!")
        print(f"  Samples: {len(time_axis)}")
        print(f"  Duration: {time_axis[-1] - time_axis[0]:.6f} s")
        print(f"  Sampling rate: {1.0/(time_axis[1]-time_axis[0]):.2e} Hz")
        
        if analysis:
            print("\nAnalysis results:")
            for channel, stats in analysis.items():
                if isinstance(stats, dict) and 'mean' in stats:
                    print(f"  {channel}:")
                    print(f"    Mean: {stats['mean']:.4f} V")
                    print(f"    RMS: {stats['rms']:.4f} V")
                    print(f"    Peak-to-peak: {stats['peak_to_peak']:.4f} V")
        
        # Plot results
        print("\nPlotting results...")
        plot_results(time_axis, data_ch1, data_ch2, data_ch3)
        
        # Optionally perform multiple acquisitions
        # print("\nPerforming multiple acquisitions...")
        # acquisitions = rp.continuous_acquisition(num_acquisitions=5, save=True)
        # print(f"Completed {len(acquisitions)} acquisitions")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # Disconnect
        print("\nDisconnecting...")
        rp.disconnect()
        print("Disconnected.")


def plot_results(time_axis: np.ndarray, 
                fast_input1: np.ndarray,
                fast_input2: np.ndarray,
                slow_input: np.ndarray):
    """
    Plot acquisition results.
    
    Args:
        time_axis: Time axis in seconds
        fast_input1: Fast input 1 data
        fast_input2: Fast input 2 data
        slow_input: Slow input data
    """
    fig, axes = plt.subplots(3, 1, figsize=(12, 10))
    fig.suptitle('Red Pitaya Oscilloscope Data', fontsize=14, fontweight='bold')
    
    # Plot fast input 1
    axes[0].plot(time_axis * 1e3, fast_input1, 'b-', linewidth=0.5)
    axes[0].set_ylabel('Fast Input 1 (V)', fontsize=10)
    axes[0].set_title('Fast RF Input 1', fontsize=11)
    axes[0].grid(True, alpha=0.3)
    
    # Plot fast input 2
    axes[1].plot(time_axis * 1e3, fast_input2, 'r-', linewidth=0.5)
    axes[1].set_ylabel('Fast Input 2 (V)', fontsize=10)
    axes[1].set_title('Fast RF Input 2', fontsize=11)
    axes[1].grid(True, alpha=0.3)
    
    # Plot slow input
    axes[2].plot(time_axis * 1e3, slow_input, 'g-', linewidth=0.5)
    axes[2].set_ylabel('Slow Input (V)', fontsize=10)
    axes[2].set_xlabel('Time (ms)', fontsize=10)
    axes[2].set_title('Slow RF Input', fontsize=11)
    axes[2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('data/acquisition_plot.png', dpi=150, bbox_inches='tight')
    print("Plot saved to data/acquisition_plot.png")
    plt.show()


if __name__ == "__main__":
    main()

