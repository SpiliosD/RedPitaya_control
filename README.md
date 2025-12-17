# Red Pitaya Control System

A comprehensive Python project for controlling a Red Pitaya device to function simultaneously as a signal generator and oscilloscope. The system generates a sawtooth waveform and monitors three signals: two via fast RF inputs and one via slow RF input.

## Features

- **Signal Generator**: Configure and control sawtooth waveform generation
- **Oscilloscope**: Simultaneous data acquisition from multiple input channels
- **Synchronization**: Coordinated operation between signal generation and acquisition
- **Data Management**: Save, load, and analyze acquired data
- **Configuration**: Flexible configuration management via JSON files

## Requirements

- Python 3.7 or higher
- Red Pitaya device (connected to network)
- Network connection to Red Pitaya device

## Installation

1. Clone or download this repository

2. Install required Python packages:
```bash
pip install -r requirements.txt
```

## Configuration

Before using the system, update the Red Pitaya IP address in the configuration:

1. Edit `examples/main.py` and change the `ip_address` in the `RedPitayaConfig`:
```python
config = RedPitayaConfig(
    ip_address="192.168.1.100",  # Change to your Red Pitaya IP
    ...
)
```

2. Or create a configuration file:
```python
from redpitaya_control import RedPitayaConfig

config = RedPitayaConfig(
    ip_address="YOUR_RED_PITAYA_IP",
    frequency=1000.0,  # Hz
    amplitude=1.0,  # Volts
    # ... other settings
)

config.save_to_file("my_config.json")
```

## Usage

### Basic Usage

Run the main example script:
```bash
python examples/main.py
```

This will:
1. Connect to the Red Pitaya device
2. Configure signal generator for sawtooth waveform
3. Configure oscilloscope for three-channel acquisition
4. Perform synchronized data acquisition
5. Save data and generate plots

### Programmatic Usage

```python
from redpitaya_control import RedPitayaControl, RedPitayaConfig

# Create configuration
config = RedPitayaConfig(
    ip_address="192.168.1.100",
    frequency=1000.0,
    amplitude=1.0
)

# Create control instance
with RedPitayaControl(config) as rp:
    # Initialize device
    rp.initialize()
    
    # Acquire data
    time_axis, ch1, ch2, ch3, analysis = rp.acquire_data(
        save=True,
        analyze=True
    )
    
    # Update generator settings
    rp.update_generator_settings(frequency=2000.0, amplitude=2.0)
    
    # Perform multiple acquisitions
    acquisitions = rp.continuous_acquisition(num_acquisitions=10)
```

## Project Structure

```
RedPitaya_control/
├── redpitaya_control/        # Main package
│   ├── __init__.py           # Package initialization
│   ├── config.py             # Configuration management
│   ├── redpitaya_connection.py # Low-level SCPI communication
│   ├── signal_generator.py   # Signal generator control
│   ├── oscilloscope.py       # Oscilloscope control
│   ├── synchronization.py    # Synchronization management
│   ├── data_acquisition.py   # Data storage and analysis
│   └── redpitaya_control.py  # Main control interface
├── examples/                 # Example scripts
│   ├── main.py              # Main example script
│   └── example_usage.py     # Additional usage examples
├── data/                     # Data directory (created at runtime)
├── requirements.txt         # Python dependencies
├── README.md                # This file
└── .gitignore              # Git ignore file
```

## Module Descriptions

### `config.py`
Manages device configuration including connection settings, signal generator parameters, oscilloscope settings, and trigger configuration. Supports saving/loading from JSON files.

### `redpitaya_connection.py`
Handles TCP/IP communication with Red Pitaya using SCPI (Standard Commands for Programmable Instruments) protocol.

### `signal_generator.py`
Controls signal generation functionality. Configures waveform type (sawtooth), frequency, amplitude, and offset.

### `oscilloscope.py`
Manages oscilloscope functionality including channel configuration, trigger setup, and data acquisition from all three input channels.

### `synchronization.py`
Coordinates signal generator and oscilloscope for synchronized operation, ensuring proper timing between generation and acquisition.

### `data_acquisition.py`
Handles data storage (NPZ and CSV formats), loading, and basic analysis (statistics, RMS, peak-to-peak, etc.).

### `redpitaya_control.py`
High-level interface that combines all modules for easy operation of the complete system.

## Configuration Parameters

### Signal Generator
- `generator_channel`: Output channel (1 or 2)
- `waveform_type`: Waveform type ("SAWU" for rising sawtooth)
- `frequency`: Signal frequency in Hz
- `amplitude`: Signal amplitude in Volts
- `offset`: DC offset in Volts

### Oscilloscope
- `fast_input1_gain`: Gain for fast RF input 1 ("HV" or "LV")
- `fast_input2_gain`: Gain for fast RF input 2 ("HV" or "LV")
- `slow_input_gain`: Gain for slow RF input ("HV" or "LV")
- `decimation`: Decimation factor (1, 8, 64, 1024, 8192, 65536)
- `buffer_size`: Acquisition buffer size (default 16384)

### Trigger
- `trigger_source`: Trigger source (CH1_PE, CH1_NE, CH2_PE, CH2_NE, etc.)
- `trigger_level`: Trigger level in Volts
- `trigger_delay`: Trigger delay in samples

## Data Storage

Acquired data is saved in the `data/` directory with:
- `.npz` files: NumPy compressed format with all channels and metadata
- `_metadata.json` files: Human-readable metadata
- `.csv` files: Optional CSV export for external analysis

## Troubleshooting

### Connection Issues
- Verify Red Pitaya IP address is correct
- Check network connectivity (ping the device)
- Ensure Red Pitaya is powered on and SCPI server is running
- Check firewall settings

### Acquisition Issues
- Verify trigger settings match your signal characteristics
- Adjust trigger level if trigger is not occurring
- Check input gain settings (HV vs LV)
- Verify decimation factor is appropriate for your signal frequency

### Channel Configuration
- Note: Channel numbering may vary by Red Pitaya model
- Adjust channel numbers in `oscilloscope.py` if needed for your specific model
- Some models may have different channel configurations for slow inputs

## References

- [Red Pitaya Documentation](https://redpitaya.readthedocs.io/)
- [Red Pitaya SCPI Commands](https://redpitaya.readthedocs.io/en/latest/appsFeatures/remoteControl/command_list/commands-gen.html)

## License

This project is provided as-is for educational and research purposes.

