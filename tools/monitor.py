#!/usr/bin/env python3
"""
Agent Experiment Monitor

A utility script for monitoring and analyzing agent experiment runs.
Provides real-time tracking, performance metrics, and result analysis.
"""

import os
import json
import time
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path


class ExperimentMonitor:
    """
    Monitor class for tracking agent experiment execution and performance.
    """
    
    def __init__(self, config_path: str = "../configs/example_agent.json"):
        """
        Initialize the experiment monitor.
        
        Args:
            config_path: Path to the agent configuration file
        """
        self.config_path = config_path
        self.start_time = None
        self.metrics = {}
        self.logs = []
        
        # Setup logging
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('../results/monitor.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def load_config(self) -> Dict[str, Any]:
        """Load agent configuration from file."""
        try:
            with open(self.config_path, 'r') as f:
                config = json.load(f)
            self.logger.info(f"Loaded configuration: {config.get('agent_name', 'unknown')}")
            return config
        except FileNotFoundError:
            self.logger.error(f"Configuration file not found: {self.config_path}")
            return {}
        except json.JSONDecodeError as e:
            self.logger.error(f"Invalid JSON in configuration: {e}")
            return {}
    
    def start_monitoring(self, experiment_name: str):
        """Start monitoring an experiment."""
        self.start_time = time.time()
        self.experiment_name = experiment_name
        self.logger.info(f"Starting monitoring for experiment: {experiment_name}")
        
        # Initialize metrics
        self.metrics = {
            "experiment_name": experiment_name,
            "start_time": datetime.now().isoformat(),
            "status": "running",
            "tasks_completed": 0,
            "errors": 0,
            "warnings": 0
        }
    
    def log_event(self, event_type: str, message: str, data: Optional[Dict] = None):
        """Log an experiment event."""
        timestamp = datetime.now().isoformat()
        event = {
            "timestamp": timestamp,
            "type": event_type,
            "message": message,
            "data": data or {}
        }
        
        self.logs.append(event)
        self.logger.info(f"[{event_type.upper()}] {message}")
        
        # Update metrics based on event type
        if event_type == "error":
            self.metrics["errors"] += 1
        elif event_type == "warning":
            self.metrics["warnings"] += 1
        elif event_type == "task_completion":
            self.metrics["tasks_completed"] += 1
    
    def update_status(self, status: str):
        """Update experiment status."""
        self.metrics["status"] = status
        self.logger.info(f"Status updated: {status}")
    
    def get_runtime_stats(self) -> Dict[str, Any]:
        """Get current runtime statistics."""
        if not self.start_time:
            return {}
        
        runtime = time.time() - self.start_time
        return {
            "runtime_seconds": round(runtime, 2),
            "runtime_formatted": self._format_duration(runtime),
            "events_logged": len(self.logs),
            "average_events_per_minute": round((len(self.logs) / (runtime / 60)), 2) if runtime > 0 else 0
        }
    
    def save_results(self, results_dir: str = "../results"):
        """Save monitoring results to file."""
        if not self.start_time:
            self.logger.warning("Cannot save results: monitoring not started")
            return
        
        # Ensure results directory exists
        Path(results_dir).mkdir(parents=True, exist_ok=True)
        
        # Prepare final results
        final_metrics = {
            **self.metrics,
            "end_time": datetime.now().isoformat(),
            "runtime_stats": self.get_runtime_stats(),
            "logs": self.logs
        }
        
        # Save to file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{results_dir}/monitor_{self.experiment_name}_{timestamp}.json"
        
        try:
            with open(filename, 'w') as f:
                json.dump(final_metrics, f, indent=2)
            self.logger.info(f"Results saved to: {filename}")
        except Exception as e:
            self.logger.error(f"Failed to save results: {e}")
    
    def _format_duration(self, seconds: float) -> str:
        """Format duration in human-readable format."""
        if seconds < 60:
            return f"{seconds:.1f}s"
        elif seconds < 3600:
            return f"{seconds/60:.1f}m"
        else:
            return f"{seconds/3600:.1f}h"


def main():
    """Example usage of the ExperimentMonitor."""
    monitor = ExperimentMonitor()
    
    # Load configuration
    config = monitor.load_config()
    if not config:
        print("Failed to load configuration. Exiting.")
        return
    
    # Start monitoring
    monitor.start_monitoring("example_test")
    
    # Simulate some experiment activity
    monitor.log_event("info", "Experiment initialized successfully")
    time.sleep(1)
    monitor.log_event("task_completion", "Completed data preprocessing")
    time.sleep(1)
    monitor.log_event("warning", "High memory usage detected")
    time.sleep(1)
    monitor.log_event("task_completion", "Model training completed")
    
    # Update status and save results
    monitor.update_status("completed")
    monitor.save_results()
    
    # Print runtime stats
    stats = monitor.get_runtime_stats()
    print(f"\nExperiment completed in {stats.get('runtime_formatted', 'unknown time')}")
    print(f"Total events logged: {stats.get('events_logged', 0)}")


if __name__ == "__main__":
    main()