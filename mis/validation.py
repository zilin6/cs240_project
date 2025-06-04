import json
from itertools import combinations
import argparse

def parse_graph_input(file_path):
    try:
        with open(file_path, 'r') as f:
            graph_input = f.read()
    except FileNotFoundError:
        raise FileNotFoundError(f"Graph Input File Not Exist: {file_path}")
    except Exception as e:
        raise Exception(f"Reading Graph Input File Error: {e}")
    graph = {}
    for line in graph_input.strip().split('\n'):
        if not line.strip():
            continue
        try:
            node_part, neighbors_part = line.strip().split('\t', 1)
            node = node_part.strip('"')
            neighbors_data = json.loads(neighbors_part)
            graph[node] = neighbors_data["neighbors"]
        except ValueError:
            raise ValueError(f"Format Error: '{line[:50]}...'")
    return graph

def parse_independent_set_runner(file_path):
    try:
        with open(file_path, 'r') as f:
            line = f.readline()
    except FileNotFoundError:
        raise FileNotFoundError(f"MaxIndSet File Not Exist: {file_path}")
    except Exception as e:
        raise Exception(f"Reading MaxIndSet File Error: {e}")
    
    if not line:
        raise ValueError("MaxIndSet is Empty")
    line = line.strip().replace('{', '').replace('}', '').replace("'", "").replace(" ", "")
    if not line:
        raise ValueError("It is not Expected MaxIndSet Line")
    return set(line.split(','))

def parse_independent_set_baseline(file_path):
    try:
        with open(file_path, 'r') as f:
            data = json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(f"MaxIndSet File Not Exist: {file_path}")
    except json.JSONDecodeError:
        raise ValueError(f"Is not Valid JSON FILE: {file_path}")
    except Exception as e:
        raise Exception(f"Reading MaxIndSet File Error: {e}")
    
    if "maximal_independent_sets" not in data:
        raise ValueError("There is not segment 'maximal_independent_sets' in MaxIndSet File")
    
    sets = data["maximal_independent_sets"]
    if not sets:
        raise ValueError("maximal_independent_sets list is Empty")
    
    first_set_str = sets[0]
    
    first_set_str = first_set_str.strip().replace('(', '').replace(')', '').replace("'", "").replace(" ", "")
    if not first_set_str:
        raise ValueError("maximal_independent_sets is Empty")
    
    return set(first_set_str.split(','))


def is_independent_set(graph, nodes):
    for node in nodes:
        if node not in graph:
            print(f"Find Node {node} not in Graph!")
    
    for u, v in combinations(nodes, 2):
        if (u in graph and v in graph[u]) or (v in graph and u in graph[v]):
            return False
    
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('graph', type=str, help="Input Graph File")
    parser.add_argument('result', type=str, help="Output MaxIndSet File")
    parser.add_argument('mode', type=str, help="The MIS Result From Which Algorithm")
    args = parser.parse_args()
    
    GRAPH_FILE = args.graph
    MAXINDSET_FILE = args.result
    mode = args.mode
    
    graph = parse_graph_input(GRAPH_FILE)
    if mode == "runner":
        nodes = parse_independent_set_runner(MAXINDSET_FILE)
    elif mode == "baseline":
        nodes = parse_independent_set_baseline(MAXINDSET_FILE)
    result = is_independent_set(graph, nodes)
    if result:
        print("Pass")
    else:
        print("Fail")
        
if __name__ == "__main__":
    main()