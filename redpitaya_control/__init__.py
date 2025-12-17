"""
Red Pitaya Control System Package

A comprehensive Python package for controlling Red Pitaya devices
as signal generators and oscilloscopes.
"""

from .redpitaya_control import RedPitayaControl
from .config import RedPitayaConfig
from .redpitaya_connection import RedPitayaConnection
from .signal_generator import SignalGenerator
from .oscilloscope import Oscilloscope
from .synchronization import Synchronizer
from .data_acquisition import DataAcquisition

__version__ = "1.0.0"
__all__ = [
    'RedPitayaControl',
    'RedPitayaConfig',
    'RedPitayaConnection',
    'SignalGenerator',
    'Oscilloscope',
    'Synchronizer',
    'DataAcquisition',
]

