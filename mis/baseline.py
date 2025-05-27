# Bseline

import json
import argparse
import os
import numpy as np
from itertools import chain
import time
import sys
import argparse
from pathlib import Path

def get_adjacency_matrix(graph, nodes):
    start_time = time.time()
    
    adj_mtrx = np.array([[0]*len(nodes)]*len(nodes))
    for i_edge in range(len(graph)):
        node_start = np.where(nodes == graph[i_edge][0])[0][0]
        node_end = np.where(nodes == graph[i_edge][1])[0][0]
        adj_mtrx[node_start, node_end] = 1
        adj_mtrx[node_end, node_start] = 1
    for i in range(len(adj_mtrx)):
        adj_mtrx[i, i] = 1
        
    memory = adj_mtrx.nbytes
    exec_time = time.time() - start_time
    
    return adj_mtrx, memory, exec_time


def maximal_independent_sets(graph, solution_num, strategy='min degree'):
    start_time = time.time()
    
    nodes_array = np.array(graph).flatten()
    unique_nodes = np.unique(nodes_array)
    nodes = list(unique_nodes)
    node_to_idx = {node: idx for idx, node in enumerate(nodes)}

    adj_matrix, adj_memory, adj_time = get_adjacency_matrix(graph, unique_nodes)
    nodes_degree = {nodes[i]: np.sum(adj_matrix, axis=1)[i] for i in range(0, len(nodes))}
    
    disconnected_nodes = {}
    disc_memory = 0
    for node in nodes:
        idx = node_to_idx[node]
        zero_indices = np.where(adj_matrix[idx] == 0)[0]
        disconnected_node_names = [nodes[i] for i in zero_indices]
        disconnected_nodes[node] = disconnected_node_names
        disc_memory += sys.getsizeof(disconnected_node_names) + sys.getsizeof(node)
    
    max_ind_sets = {}
    track_nodes = []
    max_ind_set_num = 0
    while len(track_nodes) < len(nodes_degree) and max_ind_set_num < solution_num:
        sub_nodes_degree = {key: nodes_degree[key] for key in nodes_degree.keys() if key not in track_nodes}
        if strategy == 'min degree':
            priority_node = min(sub_nodes_degree, key=sub_nodes_degree.get)
        elif strategy == 'max degree':
            priority_node = max(sub_nodes_degree, key=sub_nodes_degree.get)
    
        max_ind_set = [priority_node]
        max_ind_sets[priority_node] = []
        track_nodes += [priority_node]
        track_sets = []
        
        while len(max_ind_set) > 0 and max_ind_set_num < solution_num:
            bad_nodes = []
            for node in nodes:
                for in_node in max_ind_set:
                    if node not in disconnected_nodes[in_node] or node in max_ind_set:
                        bad_nodes.append(node)
                        break
                    if any(set(max_ind_set + [node]).issubset(set(mis[:len(max_ind_set)+1])) for mis in track_sets):
                        bad_nodes.append(node)
                        break
            
            bad_nodes = list(set(bad_nodes))
            accepted_nodes = list(set(nodes) - set(bad_nodes))

            track_sets += [max_ind_set.copy()]
            if len(accepted_nodes) > 0:
                sub_nodes_degree = {key: nodes_degree[key] for key in accepted_nodes}
                if strategy == 'min degree':
                    max_ind_set += [min(sub_nodes_degree, key=sub_nodes_degree.get)]
                elif strategy == 'max degree':
                    max_ind_set += [max(sub_nodes_degree, key=sub_nodes_degree.get)]
            else:
                if not any(set(max_ind_set).issubset(set(mis)) for mis in max_ind_sets[priority_node]):
                    max_ind_sets[priority_node].append(max_ind_set.copy())
                    max_ind_set_num += 1
                max_ind_set = max_ind_set[:-1]

    max_ind_sets = {tuple(sorted(mis)) for mis in chain.from_iterable(list(max_ind_sets.values()))}
    
    result_memory = sys.getsizeof(max_ind_sets)
    total_memory = adj_memory + adj_time + disc_memory + result_memory + sys.getsizeof(nodes_degree)
    exec_time = time.time() - start_time
    
    return max_ind_sets, exec_time, total_memory


def read_graph_from_json(file_path):
    try:
        graph_data = {}
        with open(file_path, 'r') as f:
            for line in f:
                if not line.strip():
                    continue
                parts = line.strip().split('\t', 1)
                if len(parts) != 2:
                    print(f"Format Error: {line}")
                    continue
                node, neighbors_json = parts
                node = node.strip('"')
                try:
                    neighbors_data = json.loads(neighbors_json)
                    neighbors = neighbors_data.get('neighbors', [])
                    graph_data[node] = {'neighbors': neighbors}
                except json.JSONDecodeError:
                    print(f"Error:JSON Error {neighbors_json}")
        return graph_data
    except FileNotFoundError:
        print(f"Error:cannot find {file_path}")
        return None

def convert_graph_data(graph_data):
    edges = []
    for node, neighbors in graph_data.items():
        for neighbor in neighbors.get('neighbors', []):
            if (neighbor, node) not in edges:
                edges.append((node, neighbor))
    return edges

def save_results_to_json(results, exec_time, memory_usage, output_path):
    json_data = {
        "maximal_independent_sets": [str(mis) for mis in results],
        "execution_time_seconds": exec_time,
        "memory_usage_bytes": memory_usage
    }
    try:
        with open(output_path, 'w') as f:
            json.dump(json_data, f, indent=2)
        print(f"Result saved in {output_path}")
        print(f"Execution Time: {exec_time:.4f} seconds")
        print(f"Memory Usage: {memory_usage} bytes")
    except Exception as e:
        print(f"Saving Error: {e}")


def run_mis_algorithm(input_file, output_file, strategy='min degree'):

    graph_data = read_graph_from_json(input_file)
    if not graph_data:
        return None
    edges = convert_graph_data(graph_data)
    
    print("Computing, Please Wait")
    mis_results, exec_time, memory_usage = maximal_independent_sets(edges, 1, strategy)
    
    print("Computation Finished")
    save_results_to_json(mis_results, exec_time, memory_usage, output_file)
    
    return mis_results


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('graph', type=str, help="Input Graph File")
    args = parser.parse_args()
    
    INPUT_FILE = args.graph
    OUTPUT_FILE = Path("results") / Path(INPUT_FILE).name
    STRATEGY = "min degree"
    
    results = run_mis_algorithm(INPUT_FILE, OUTPUT_FILE, STRATEGY)