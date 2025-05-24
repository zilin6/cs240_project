import json
from collections import defaultdict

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
    INPUT_EDGES_FILE = "D:/Shanghaitech/2025Spring/CS240/Project/cs240_project/mis/dataset/facebook_original/0.edges"
    OUTPUT_JSON_FILE = "D:/Shanghaitech/2025Spring/CS240/Project/cs240_project/mis/dataset/facebook_generate/0.json"
    
    # 执行转换
    convert_edges_to_json(INPUT_EDGES_FILE, OUTPUT_JSON_FILE)
    print("Task Finished")