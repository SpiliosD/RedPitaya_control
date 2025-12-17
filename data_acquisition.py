"""
Data acquisition module for Red Pitaya.
Handles data collection, storage, and analysis.
"""

import numpy as np
import time
from datetime import datetime
from typing import Tuple, Optional, Dict
from pathlib import Path
import json


class DataAcquisition:
    """Manages data acquisition, storage, and retrieval."""
    
    def __init__(self, save_directory: str = "data"):
        """
        Initialize data acquisition manager.
        
        Args:
            save_directory: Directory to save acquired data
        """
        self.save_directory = Path(save_directory)
        self.save_directory.mkdir(exist_ok=True)
        self.acquisition_count = 0
    
    def save_acquisition(self, time_axis: np.ndarray, 
                        fast_input1: np.ndarray,
                        fast_input2: np.ndarray,
                        slow_input: np.ndarray,
                        metadata: Optional[Dict] = None,
                        filename: Optional[str] = None) -> str:
        """
        Save acquisition data to file.
        
        Args:
            time_axis: Time axis array
            fast_input1: Fast input 1 data
            fast_input2: Fast input 2 data
            slow_input: Slow input data
            metadata: Optional metadata dictionary
            filename: Optional custom filename (without extension)
            
        Returns:
            Path to saved file
        """
        self.acquisition_count += 1
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"acquisition_{timestamp}_{self.acquisition_count:04d}"
        
        filepath = self.save_directory / f"{filename}.npz"
        
        # Prepare metadata
        save_metadata = {
            'timestamp': datetime.now().isoformat(),
            'acquisition_number': self.acquisition_count,
            'data_shape': {
                'time_axis': time_axis.shape,
                'fast_input1': fast_input1.shape,
                'fast_input2': fast_input2.shape,
                'slow_input': slow_input.shape
            }
        }
        
        if metadata:
            save_metadata.update(metadata)
        
        # Save data
        np.savez_compressed(
            filepath,
            time_axis=time_axis,
            fast_input1=fast_input1,
            fast_input2=fast_input2,
            slow_input=slow_input,
            metadata=save_metadata
        )
        
        # Save metadata as JSON for easy reading
        json_path = self.save_directory / f"{filename}_metadata.json"
        with open(json_path, 'w') as f:
            json.dump(save_metadata, f, indent=4)
        
        return str(filepath)
    
    def load_acquisition(self, filepath: str) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, Dict]:
        """
        Load acquisition data from file.
        
        Args:
            filepath: Path to .npz file
            
        Returns:
            Tuple of (time_axis, fast_input1, fast_input2, slow_input, metadata)
        """
        data = np.load(filepath)
        
        time_axis = data['time_axis']
        fast_input1 = data['fast_input1']
        fast_input2 = data['fast_input2']
        slow_input = data['slow_input']
        metadata = dict(data['metadata'].item()) if 'metadata' in data else {}
        
        return time_axis, fast_input1, fast_input2, slow_input, metadata
    
    def analyze_acquisition(self, time_axis: np.ndarray,
                           fast_input1: np.ndarray,
                           fast_input2: np.ndarray,
                           slow_input: np.ndarray) -> Dict:
        """
        Perform basic analysis on acquisition data.
        
        Args:
            time_axis: Time axis array
            fast_input1: Fast input 1 data
            fast_input2: Fast input 2 data
            slow_input: Slow input data
            
        Returns:
            Dictionary with analysis results
        """
        analysis = {}
        
        for name, data in [('fast_input1', fast_input1), 
                          ('fast_input2', fast_input2),
                          ('slow_input', slow_input)]:
            analysis[name] = {
                'mean': float(np.mean(data)),
                'std': float(np.std(data)),
                'min': float(np.min(data)),
                'max': float(np.max(data)),
                'rms': float(np.sqrt(np.mean(data**2))),
                'peak_to_peak': float(np.max(data) - np.min(data))
            }
        
        # Calculate sampling rate
        if len(time_axis) > 1:
            dt = time_axis[1] - time_axis[0]
            analysis['sampling_rate'] = float(1.0 / dt)
            analysis['duration'] = float(time_axis[-1] - time_axis[0])
        
        return analysis
    
    def export_to_csv(self, time_axis: np.ndarray,
                     fast_input1: np.ndarray,
                     fast_input2: np.ndarray,
                     slow_input: np.ndarray,
                     filename: Optional[str] = None) -> str:
        """
        Export acquisition data to CSV file.
        
        Args:
            time_axis: Time axis array
            fast_input1: Fast input 1 data
            fast_input2: Fast input 2 data
            slow_input: Slow input data
            filename: Optional custom filename
            
        Returns:
            Path to saved CSV file
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"acquisition_{timestamp}.csv"
        
        filepath = self.save_directory / filename
        
        # Combine data
        data = np.column_stack([time_axis, fast_input1, fast_input2, slow_input])
        
        # Save as CSV
        header = "Time (s),Fast Input 1 (V),Fast Input 2 (V),Slow Input (V)"
        np.savetxt(filepath, data, delimiter=',', header=header, comments='')
        
        return str(filepath)

