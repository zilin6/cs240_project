import json
from collections import defaultdict
import argparse
from pathlib import Path

def convert_edges_to_json(edges_file, output_file):
    adjacency = defaultdict(set)
    
    with open(edges_file, 'r') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                u, v = line.split()
                adjacency[u].add(v)
                adjacency[v].add(u)
            except ValueError as e:
                print(f"Invalid line: {line}, Error Reason: {e}")
                continue
    
    json_data = {}
    for node in adjacency:
        json_data[node] = {"neighbors": sorted(list(adjacency[node]))}
    
    with open(output_file, 'w') as f:
        for node, data in json_data.items():
            f.write(f'"{node}"\t{json.dumps(data, ensure_ascii=False)}\n')
    
    print(f"Transformation Complete, Result Saved in {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('input_file', type=str, help="Edge File to be transformed")
    args = parser.parse_args()
    
    INPUT_FILE = args.input_file
    OUTPUT_JSON_FILE = Path("dataset/facebook_generate") / Path(INPUT_FILE).with_suffix(".json").name
    
    convert_edges_to_json(INPUT_FILE, OUTPUT_JSON_FILE)
    print("Task Finished")