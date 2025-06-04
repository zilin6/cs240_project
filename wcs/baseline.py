import itertools
from heapq import *
import json
import time
import sys
import argparse
from pathlib import Path

class PriorityQueue:
    def __init__(self):
        self._pq = []
        self._entry_map = {}
        self._counter = itertools.count()

    def addtask(self, task, priority = 0):
        if task in self._entry_map:
            self.removetask(task)
        count = next(self._counter)
        entry = [priority, count, task]
        self._entry_map[task] = entry
        heappush(self._pq, entry)

    def removetask(self, task):
        entry = self._entry_map.pop(task)
        entry[-1] = 'removed'

    def poptask(self):
        while self._pq:
            priority, count, task = heappop(self._pq)
            if task != 'removed':
                del self._entry_map[task]
                return task

    def __len__(self):
        return len(self._entry_map)
    
    def get_memory_usage(self):
        memory = 0
        memory += sys.getsizeof(self._pq)
        memory += sys.getsizeof(self._entry_map)
        memory += sys.getsizeof(self._counter)
        for entry in self._pq:
            memory += sum(sys.getsizeof(x) for x in entry)
        for task, entry in self._entry_map.items():
            memory += sys.getsizeof(task)
            memory += sum(sys.getsizeof(x) for x in entry)
        return memory      

MAXPRIORITY = 999999

def weightedsetcover(S, w):
    start_time = time.time()

    udict = {}
    selected = list()
    scopy = []
    
    initial_memory = sys.getsizeof(udict) + sys.getsizeof(selected) + sys.getsizeof(scopy)
    
    for index, item in enumerate(S):
        scopy.append(set(item))
        for j in item:
            if j not in udict:
                udict[j] = set()
            udict[j].add(index)

    pq = PriorityQueue()
    cost = 0
    coverednum = 0
    
    for index, item in enumerate(scopy):
        if len(item) == 0:
            pq.addtask(index, MAXPRIORITY)
        else:
            pq.addtask(index, float(w[index]) / len(item))
    queue_memory = pq.get_memory_usage()
    start_memory = initial_memory + queue_memory + sys.getsizeof(cost) + sys.getsizeof(coverednum)
    
    while coverednum < len(udict):
        a = pq.poptask()
        selected.append(a)
        cost += w[a]
        coverednum += len(scopy[a])
        for m in scopy[a]:
            for n in udict[m]:
                if n != a:
                    scopy[n].discard(m)
                    if len(scopy[n]) == 0:
                        pq.addtask(n, MAXPRIORITY)
                    else:
                        pq.addtask(n, float(w[n]) / len(scopy[n]))
        scopy[a].clear()
        pq.addtask(a, MAXPRIORITY)
    
    cost = round(cost, 2)
    end_memory = pq.get_memory_usage() + sys.getsizeof(selected) + sys.getsizeof(udict) + sys.getsizeof(scopy) + sys.getsizeof(cost) + sys.getsizeof(coverednum)
    elapsed_time = time.time() - start_time
    memory_usage = end_memory - start_memory
    
    return selected, cost, elapsed_time, memory_usage

def read_setcover_data(file_path):
    try:
        data = {}
        with open(file_path, 'r') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                parts = line.split('\t', 1)
                if len(parts) != 2:
                    raise ValueError(f"Format Error: {line}")
                key, json_str = parts
                key = key.strip('"')
                try:
                    item = json.loads(json_str)
                    elements = item.get('elements', [])
                    weight = float(item.get('weight', 0.0))
                    data[key] = (elements, weight)
                except json.JSONDecodeError:
                    raise ValueError(f"JSON Error: {json_str}")
        sorted_keys = sorted(data.keys(), key=lambda x: int(x[1:])) 
        S = [data[key][0] for key in sorted_keys]
        w = [data[key][1] for key in sorted_keys]
        return S, w, [key for key in sorted_keys]
    except FileNotFoundError:
        print(f"Error: cannot find {file_path}")
        return None, None, None
    except Exception as e:
        print(f"Reading Data Fault: {e}")
        return None, None, None

def save_results_to_json(selected_indices, cost, elapsed_time, memory_usage, output_path, set_keys):
    try:
        selected_sets = [set_keys[i] for i in selected_indices]
        selected_sets_str = ','.join(selected_sets)
        # print(len(selected_sets_str))
        result = {
            "selected_sets": selected_sets_str,
            "selected_sets number":len(selected_sets_str),
            "total_weight": cost,
            "processing_time_seconds": elapsed_time,
            "memory_usage_bytes": memory_usage
        }
        with open(output_path, 'w') as f:
            json.dump(result, f, indent=2)
        print(f"Results Saved in {output_path}")
        print(f"Processing Time: {elapsed_time:.4f} seconds")
        print(f"Memory Usage: {memory_usage} bytes")
    except Exception as e:
        print(f"Saving Error: {e}")

def run_setcover_algorithm(input_file, output_file):
    S, w, set_keys = read_setcover_data(input_file)
    if not S or not w:
        return False
    
    print("Computing, Please Wait")
    selected_indices, cost, elapsed_time, memory_usage = weightedsetcover(S, w)
    
    print(f"Computation Finished, Total weight: {cost}")
    save_results_to_json(selected_indices, cost, elapsed_time, memory_usage, output_file, set_keys)
    return True

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('graph', type=str, help="Input Graph File")
    args = parser.parse_args()
    
    INPUT_FILE = args.graph
    OUTPUT_FILE = Path("results") / Path(INPUT_FILE).name
    print(OUTPUT_FILE)
    if run_setcover_algorithm(INPUT_FILE, OUTPUT_FILE):
        print("Task Finished")
    else:
        print("Error")