"""
Parallel processor for concurrent LLM API calls.

Manages thread pool execution with progress tracking and error handling.
"""

import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable, List, Dict, Any, Optional
from tqdm import tqdm


class ParallelProcessor:
    """Manages parallel processing of items with progress tracking."""
    
    def __init__(self, max_workers: Optional[int] = None):
        """
        Initialize parallel processor.
        
        Args:
            max_workers: Maximum number of parallel workers
                        (defaults to LLM_MAX_WORKERS env var, or 10)
        """
        if max_workers is None:
            max_workers = int(os.getenv("LLM_MAX_WORKERS", "10"))
        
        self.max_workers = max_workers
    
    def process_items(
        self,
        items: List[Any],
        process_func: Callable[[Any, int], Optional[Dict[str, Any]]],
        desc: str = "Processing",
        skip_indices: Optional[List[int]] = None
    ) -> List[Dict[str, Any]]:
        """
        Process items in parallel with progress bar.
        
        Args:
            items: List of items to process
            process_func: Function that takes (item, index) and returns result dict or None
            desc: Description for progress bar
            skip_indices: List of indices to skip (already processed)
        
        Returns:
            List of successfully processed results
        """
        skip_indices = skip_indices or []
        results = []
        failed_count = 0
        
        # Create list of (item, index) tuples for items to process
        items_to_process = [
            (item, idx) for idx, item in enumerate(items)
            if idx not in skip_indices
        ]
        
        total_items = len(items_to_process)
        
        if total_items == 0:
            print("No items to process (all already completed from checkpoint)")
            return results
        
        print(f"Processing {total_items} items with {self.max_workers} workers...")
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_item = {
                executor.submit(process_func, item, idx): (item, idx)
                for item, idx in items_to_process
            }
            
            # Process completed tasks with progress bar
            with tqdm(total=total_items, desc=desc) as pbar:
                for future in as_completed(future_to_item):
                    item, idx = future_to_item[future]
                    
                    try:
                        result = future.result()
                        if result is not None:
                            results.append(result)
                        else:
                            failed_count += 1
                    
                    except Exception as e:
                        print(f"\nError processing item {idx}: {e}")
                        failed_count += 1
                    
                    pbar.update(1)
        
        # Summary
        print(f"\nProcessing complete:")
        print(f"  Success: {len(results)}/{total_items}")
        if failed_count > 0:
            print(f"  Failed: {failed_count}/{total_items}")
        
        return results
    
    def process_items_with_checkpoint(
        self,
        items: List[Any],
        process_func: Callable[[Any, int], Optional[Dict[str, Any]]],
        checkpoint_manager: Any,
        checkpoint_interval: int = 50,
        desc: str = "Processing"
    ) -> List[Dict[str, Any]]:
        """
        Process items in parallel with periodic checkpointing.
        
        Args:
            items: List of items to process
            process_func: Function that takes (item, index) and returns result dict or None
            checkpoint_manager: CheckpointManager instance
            checkpoint_interval: Save checkpoint every N items
            desc: Description for progress bar
        
        Returns:
            List of all processed results (including from checkpoint)
        """
        # Load checkpoint if exists
        skip_indices = checkpoint_manager.get_processed_indices()
        all_results = checkpoint_manager.get_results()
        
        if skip_indices:
            print(f"Resuming from checkpoint: {len(skip_indices)} items already processed")
        
        # Create list of items to process
        items_to_process = [
            (item, idx) for idx, item in enumerate(items)
            if idx not in skip_indices
        ]
        
        total_items = len(items_to_process)
        
        if total_items == 0:
            print("All items already processed from checkpoint")
            return all_results
        
        print(f"Processing {total_items} remaining items with {self.max_workers} workers...")
        
        processed_count = len(skip_indices)
        processed_indices = skip_indices.copy()
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit all tasks
            future_to_item = {
                executor.submit(process_func, item, idx): (item, idx)
                for item, idx in items_to_process
            }
            
            # Process completed tasks with progress bar
            with tqdm(total=total_items, desc=desc) as pbar:
                for future in as_completed(future_to_item):
                    item, idx = future_to_item[future]
                    
                    try:
                        result = future.result()
                        if result is not None:
                            all_results.append(result)
                            processed_indices.append(idx)
                            processed_count += 1
                            
                            # Save checkpoint periodically
                            if processed_count % checkpoint_interval == 0:
                                checkpoint_manager.save_checkpoint(
                                    processed_indices=processed_indices,
                                    results=all_results,
                                    metadata={"total_items": len(items)}
                                )
                    
                    except Exception as e:
                        print(f"\nError processing item {idx}: {e}")
                    
                    pbar.update(1)
        
        # Final checkpoint
        checkpoint_manager.save_checkpoint(
            processed_indices=processed_indices,
            results=all_results,
            metadata={"total_items": len(items), "completed": True}
        )
        
        print(f"\nProcessing complete: {len(all_results)} total results")
        
        return all_results
