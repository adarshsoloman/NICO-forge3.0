"""
Performance tracker for monitoring speed, cost, and success rates.

Tracks metrics during pipeline execution and exports results.
"""

import time
import json
from typing import Dict, Any, Optional
from pathlib import Path


class PerformanceTracker:
    """Tracks and reports performance metrics."""
    
    def __init__(self):
        """Initialize performance tracker."""
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.total_items = 0
        self.successful_items = 0
        self.failed_items = 0
        self.total_cost = 0.0
        self.step_metrics: Dict[str, Dict[str, Any]] = {}
    
    def start(self, total_items: int = 0) -> None:
        """
        Start tracking.
        
        Args:
            total_items: Total number of items to process
        """
        self.start_time = time.time()
        self.total_items = total_items
    
    def stop(self) -> None:
        """Stop tracking."""
        self.end_time = time.time()
    
    def record_success(self, count: int = 1) -> None:
        """
        Record successful items.
        
        Args:
            count: Number of successful items
        """
        self.successful_items += count
    
    def record_failure(self, count: int = 1) -> None:
        """
        Record failed items.
        
        Args:
            count: Number of failed items
        """
        self.failed_items += count
    
    def add_cost(self, cost: float) -> None:
        """
        Add to total cost.
        
        Args:
            cost: Cost to add (in dollars)
        """
        self.total_cost += cost
    
    def record_step(self, step_name: str, duration: float, items_processed: int, **kwargs) -> None:
        """
        Record metrics for a pipeline step.
        
        Args:
            step_name: Name of the step
            duration: Duration in seconds
            items_processed: Number of items processed
            **kwargs: Additional metrics to record
        """
        self.step_metrics[step_name] = {
            "duration": duration,
            "items_processed": items_processed,
            "items_per_second": items_processed / duration if duration > 0 else 0,
            **kwargs
        }
    
    def get_duration(self) -> float:
        """
        Get total duration in seconds.
        
        Returns:
            Duration in seconds
        """
        if self.start_time is None:
            return 0.0
        
        end = self.end_time if self.end_time else time.time()
        return end - self.start_time
    
    def get_items_per_second(self) -> float:
        """
        Get processing speed.
        
        Returns:
            Items processed per second
        """
        duration = self.get_duration()
        if duration > 0:
            return self.successful_items / duration
        return 0.0
    
    def get_success_rate(self) -> float:
        """
        Get success rate as percentage.
        
        Returns:
            Success rate (0-100)
        """
        total_processed = self.successful_items + self.failed_items
        if total_processed > 0:
            return (self.successful_items / total_processed) * 100
        return 0.0
    
    def get_summary(self) -> Dict[str, Any]:
        """
        Get summary of all metrics.
        
        Returns:
            Dictionary with all metrics
        """
        duration = self.get_duration()
        
        return {
            "duration_seconds": duration,
            "duration_formatted": self._format_duration(duration),
            "total_items": self.total_items,
            "successful_items": self.successful_items,
            "failed_items": self.failed_items,
            "success_rate": self.get_success_rate(),
            "items_per_second": self.get_items_per_second(),
            "total_cost_usd": self.total_cost,
            "step_metrics": self.step_metrics
        }
    
    def print_summary(self) -> None:
        """Print formatted summary to console."""
        summary = self.get_summary()
        
        print("\n" + "="*60)
        print("PERFORMANCE SUMMARY")
        print("="*60)
        print(f"Duration: {summary['duration_formatted']}")
        print(f"Items Processed: {summary['successful_items']}/{summary['total_items']}")
        print(f"Success Rate: {summary['success_rate']:.1f}%")
        print(f"Speed: {summary['items_per_second']:.2f} items/sec")
        
        if summary['total_cost_usd'] > 0:
            print(f"Total Cost: ${summary['total_cost_usd']:.4f}")
        
        if summary['step_metrics']:
            print("\nStep Breakdown:")
            for step_name, metrics in summary['step_metrics'].items():
                duration_str = self._format_duration(metrics['duration'])
                print(f"  {step_name}: {duration_str} ({metrics['items_processed']} items)")
        
        print("="*60 + "\n")
    
    def export_to_json(self, filepath: str) -> None:
        """
        Export metrics to JSON file.
        
        Args:
            filepath: Path to output JSON file
        """
        summary = self.get_summary()
        
        output_path = Path(filepath)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        print(f"Metrics exported to {filepath}")
    
    @staticmethod
    def _format_duration(seconds: float) -> str:
        """
        Format duration in human-readable format.
        
        Args:
            seconds: Duration in seconds
        
        Returns:
            Formatted string (e.g., "2h 15m 30s" or "45s")
        """
        if seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}m {secs}s"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            return f"{hours}h {minutes}m {secs}s"
