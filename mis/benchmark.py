import ast
import json
import subprocess
import time
from pathlib import Path
import csv


def parse_new_algo_output(output_file_path):
    try:
        with open(output_file_path, 'r') as f:
            first_line = f.readline().strip()
            mis_set = ast.literal_eval(first_line)
            return len(mis_set)
    except Exception as e:
        print(f"Error parsing new algo output {output_file_path}: {e}")
        return -1


def parse_baseline_output(output_file_path):
    try:
        with open(output_file_path, 'r') as f:
            mis_list = json.load(f)
            mis_set = ast.literal_eval(mis_list['maximal_independent_sets'][0])
            return len(mis_set)
    except Exception as e:
        print(f"Error parsing baseline output {output_file_path}: {e}")
        return -1


def run_command(cmd_list, timeout_seconds=3600):
    print(f"Running: {' '.join(map(str, cmd_list))}")
    start_time = time.time()
    try:
        process = subprocess.run(
            cmd_list, capture_output=True, text=True, timeout=timeout_seconds)
        end_time = time.time()
        if process.returncode != 0:
            print(f"Error running command: {process.stderr}")
            return None, None
        return end_time - start_time, process.stdout
    except subprocess.TimeoutExpired:
        print(f"Command timed out: {' '.join(map(str, cmd_list))}")
        return None, None
    except Exception as e:
        print(f"Exception during command: {e}")
        return None, None


def main():
    # I can't understand why all the things are standalone python scripts
    # modules are 1 million times better
    # but now I cannot import and have to use subprocess
    dataset_dir = Path("dataset")
    graph_files = sorted(list(dataset_dir.glob("**/*.json")))
    if not graph_files:
        print(f"No graph files found in {dataset_dir}")
        return
    csv_header = [
        "dataset name", "baseline execution time", "baseline mis size",
        "new algo execution time", "new algo mis size", "speedup factor"
    ]
    
    all_results = []

    for graph_file_abs_path in graph_files:
        dataset_name = graph_file_abs_path.name
        print(f"\n--- Processing Dataset: {dataset_name} ---")
        cmd_baseline = ["python3", "baseline.py", str(graph_file_abs_path)]
        cmd_new_algo = ["python3", "runner.py", str(graph_file_abs_path)]
        base_exec_time, _ = run_command(cmd_baseline)
        new_exec_time, _ = run_command(cmd_new_algo)
        
        # hard coded paths in runner and baseline
        base_result = parse_baseline_output("results/" + dataset_name)
        new_algo_result = parse_new_algo_output("I_N_Set.json")
        # Clean up temporary files after each run
        cleanup_patterns = [
            "phase_*_grouped.json",
            "state_phase_*.json",
            "tmp_*_*.json"
        ]

        for pattern in cleanup_patterns:
            for file_path in Path('.').glob(pattern):
                try:
                    file_path.unlink()
                    print(f"Removed: {file_path}")
                except Exception as e:
                    print(f"Error removing {file_path}: {e}")
        all_results.append({
            "dataset name": dataset_name,
            "baseline execution time": base_exec_time,
            "baseline mis size": base_result,
            "new algo execution time": new_exec_time,
            "new algo mis size": new_algo_result,
            "speedup factor": (base_exec_time / new_exec_time) if new_exec_time else None
        })

    with open('benchmark_result.csv', 'w', newline='') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=csv_header)
        writer.writeheader()
        for row in all_results:
            writer.writerow(row)

    print("Benchmarking complete.")


if __name__ == "__main__":
    main()
