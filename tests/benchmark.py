import numpy as np
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from drift_ml import DriftMonitor
from tests.test_datasets import generate_test_scenarios
import time
import tracemalloc
from typing import Dict, List


def measure_accuracy(baseline_data: np.ndarray, scenarios: Dict) -> Dict:
    monitor = DriftMonitor()
    monitor.fit(baseline_data)
    
    results = {}
    
    expected_drift = {
        'no_drift': False,
        'gradual_drift_weak': True,
        'gradual_drift_medium': True,
        'gradual_drift_strong': True,
        'sudden_drift_small': True,
        'sudden_drift_medium': True,
        'sudden_drift_large': True,
        'covariate_shift': True
    }
    
    correct_detections = 0
    total_scenarios = len(scenarios)
    
    for scenario_name, (no_drift_data, with_drift_data) in scenarios.items():
        expected = expected_drift[scenario_name]
        
        if scenario_name == 'no_drift':
            result = monitor.check(no_drift_data)
        else:
            result = monitor.check(with_drift_data)
        
        detected = result['drift_detected']
        correct = (detected == expected)
        
        if correct:
            correct_detections += 1
        
        results[scenario_name] = {
            'expected': expected,
            'detected': detected,
            'correct': correct,
            'overall_score': result['overall_score']
        }
    
    accuracy = (correct_detections / total_scenarios) * 100
    
    return {
        'accuracy_percent': accuracy,
        'correct_detections': correct_detections,
        'total_scenarios': total_scenarios,
        'scenario_results': results
    }


def measure_memory(baseline_data: np.ndarray, test_data: np.ndarray, n_iterations: int = 10) -> Dict:
    monitor = DriftMonitor()
    
    tracemalloc.start()
    monitor.fit(baseline_data)
    current_fit, peak_fit = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    baseline_size_mb = peak_fit / (1024 * 1024)
    
    tracemalloc.start()
    for _ in range(n_iterations):
        result = monitor.check_with_metrics(test_data)
    current_check, peak_check = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    runtime_memory_mb = peak_check / (1024 * 1024)
    avg_memory_mb = result['metrics']['memory_mb']
    
    return {
        'baseline_storage_mb': baseline_size_mb,
        'runtime_memory_mb': runtime_memory_mb,
        'avg_check_memory_mb': avg_memory_mb,
        'total_memory_mb': baseline_size_mb + avg_memory_mb
    }


def measure_latency(baseline_data: np.ndarray, test_data: np.ndarray, n_iterations: int = 100) -> Dict:
    monitor = DriftMonitor()
    monitor.fit(baseline_data)
    
    latencies = []
    
    for _ in range(n_iterations):
        result = monitor.check_with_metrics(test_data)
        latencies.append(result['metrics']['latency_ms'])
    
    return {
        'mean_latency_ms': np.mean(latencies),
        'median_latency_ms': np.median(latencies),
        'min_latency_ms': np.min(latencies),
        'max_latency_ms': np.max(latencies),
        'std_latency_ms': np.std(latencies)
    }


def measure_scalability() -> Dict:
    sizes = [
        (1000, 10),
        (10000, 10),
        (50000, 10),
        (1000, 50),
        (10000, 50),
        (1000, 100)
    ]
    
    results = {}
    
    for n_samples, n_features in sizes:
        try:
            baseline_data = np.random.normal(0, 1, (n_samples, n_features))
            test_data = baseline_data + 0.5
            
            monitor = DriftMonitor()
            monitor.fit(baseline_data)
            
            test_size = min(10000, n_samples)
            result = monitor.check_with_metrics(test_data[:test_size])
            
            key = f"{n_samples}samples_{n_features}features"
            results[key] = {
                'latency_ms': result['metrics']['latency_ms'],
                'memory_mb': result['metrics']['memory_mb']
            }
        except Exception as e:
            key = f"{n_samples}samples_{n_features}features"
            results[key] = {
                'latency_ms': None,
                'memory_mb': None,
                'error': str(e)
            }
    
    return results


def run_benchmarks():
    print("Generating test scenarios...")
    baseline, scenarios = generate_test_scenarios()
    
    print("\n=== ACCURACY BENCHMARKS ===")
    accuracy_results = measure_accuracy(baseline, scenarios)
    print(f"Detection Accuracy: {accuracy_results['accuracy_percent']:.2f}%")
    print(f"Correct Detections: {accuracy_results['correct_detections']}/{accuracy_results['total_scenarios']}")
    
    print("\n=== MEMORY BENCHMARKS ===")
    test_data = scenarios['sudden_drift_medium'][1]
    memory_results = measure_memory(baseline, test_data)
    print(f"Baseline Storage: {memory_results['baseline_storage_mb']:.2f} MB")
    print(f"Runtime Memory: {memory_results['runtime_memory_mb']:.2f} MB")
    print(f"Avg Check Memory: {memory_results['avg_check_memory_mb']:.2f} MB")
    print(f"Total Memory: {memory_results['total_memory_mb']:.2f} MB")
    
    print("\n=== LATENCY BENCHMARKS ===")
    latency_results = measure_latency(baseline, test_data)
    print(f"Mean Latency: {latency_results['mean_latency_ms']:.2f} ms")
    print(f"Median Latency: {latency_results['median_latency_ms']:.2f} ms")
    print(f"Min Latency: {latency_results['min_latency_ms']:.2f} ms")
    print(f"Max Latency: {latency_results['max_latency_ms']:.2f} ms")
    
    print("\n=== SCALABILITY BENCHMARKS ===")
    scalability_results = measure_scalability()
    for key, values in scalability_results.items():
        print(f"{key}: {values['latency_ms']:.2f} ms, {values['memory_mb']:.2f} MB")
    
    return {
        'accuracy': accuracy_results,
        'memory': memory_results,
        'latency': latency_results,
        'scalability': scalability_results
    }


if __name__ == "__main__":
    results = run_benchmarks()
    print("\n=== SUMMARY ===")
    print(f"Accuracy: {results['accuracy']['accuracy_percent']:.2f}%")
    print(f"Total Memory: {results['memory']['total_memory_mb']:.2f} MB")
    print(f"Mean Latency: {results['latency']['mean_latency_ms']:.2f} ms")
