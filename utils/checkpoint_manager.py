"""
Checkpoint Manager for resumable pipeline processing.

Handles saving and loading checkpoint state to enable resumption of long-running
processes after interruption.
"""

import json
import os
from pathlib import Path
from typing import Any, Dict, List, Optional


class CheckpointManager:
    """Manages checkpoints for resumable processing."""
    
    def __init__(self, checkpoint_dir: str = "checkpoints", checkpoint_file: str = "checkpoint.json"):
        """
        Initialize checkpoint manager.
        
        Args:
            checkpoint_dir: Directory to store checkpoint files
            checkpoint_file: Name of the checkpoint file
        """
        self.checkpoint_dir = Path(checkpoint_dir)
        self.checkpoint_file = self.checkpoint_dir / checkpoint_file
        self.checkpoint_dir.mkdir(exist_ok=True)
    
    def save_checkpoint(
        self,
        processed_indices: List[int],
        results: List[Dict[str, Any]],
        metadata: Optional[Dict[str, Any]] = None
    ) -> None:
        """
        Save current processing state to checkpoint file.
        
        Args:
            processed_indices: List of indices that have been processed
            results: Processed results so far
            metadata: Optional metadata to store with checkpoint
        """
        checkpoint_data = {
            "processed_indices": processed_indices,
            "results": results,
            "metadata": metadata or {},
            "count": len(processed_indices)
        }
        
        with open(self.checkpoint_file, 'w', encoding='utf-8') as f:
            json.dump(checkpoint_data, f, ensure_ascii=False, indent=2)
    
    def load_checkpoint(self) -> Optional[Dict[str, Any]]:
        """
        Load checkpoint if it exists.
        
        Returns:
            Checkpoint data if file exists, None otherwise
        """
        if not self.checkpoint_file.exists():
            return None
        
        try:
            with open(self.checkpoint_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError) as e:
            print(f"Warning: Failed to load checkpoint: {e}")
            return None
    
    def has_checkpoint(self) -> bool:
        """Check if a checkpoint file exists."""
        return self.checkpoint_file.exists()
    
    def clear_checkpoint(self) -> None:
        """Delete the checkpoint file."""
        if self.checkpoint_file.exists():
            self.checkpoint_file.unlink()
    
    def get_processed_indices(self) -> List[int]:
        """
        Get list of already processed indices from checkpoint.
        
        Returns:
            List of processed indices, or empty list if no checkpoint
        """
        checkpoint = self.load_checkpoint()
        if checkpoint:
            return checkpoint.get("processed_indices", [])
        return []
    
    def get_results(self) -> List[Dict[str, Any]]:
        """
        Get already processed results from checkpoint.
        
        Returns:
            List of results, or empty list if no checkpoint
        """
        checkpoint = self.load_checkpoint()
        if checkpoint:
            return checkpoint.get("results", [])
        return []
