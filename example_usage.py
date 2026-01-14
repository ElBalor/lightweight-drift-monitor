"""
Simple example showing how to use the lightweight drift detection tool.
Integration requires only 3-5 lines of code.
"""

import numpy as np
from drift_ml import DriftMonitor

# Generate baseline data (training data)
baseline_data = np.random.normal(0, 1, (1000, 10))

# Fit the monitor with baseline data
monitor = DriftMonitor().fit(baseline_data)

# Check for drift in new data (production data)
new_data = np.random.normal(0, 1, (1000, 10))  # No drift
result = monitor.check(new_data)
print(f"Drift detected: {result['drift_detected']}")

# Check for drift with shifted data
drifted_data = baseline_data + 1.0  # Simulated drift
result = monitor.check(drifted_data)
print(f"Drift detected: {result['drift_detected']}")
print(f"Overall drift score: {result['overall_score']:.3f}")

# Get metrics (memory and latency)
result_with_metrics = monitor.check_with_metrics(drifted_data)
print(f"Memory used: {result_with_metrics['metrics']['memory_mb']:.2f} MB")
print(f"Latency: {result_with_metrics['metrics']['latency_ms']:.2f} ms")
