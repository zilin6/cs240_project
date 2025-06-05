import networkx as nx
import json
import os
import random

os.makedirs('dataset/random_generator', exist_ok=True)

for i in range(9, 13):
    n = 2 ** i
    for j in range(3):
        p = random.uniform(0.3, 0.6)
        G = nx.erdos_renyi_graph(n, p)
        graph_data = {}
        for node in G.nodes():
            graph_data[str(node)] = {"neighbors": list(map(str, list(G.neighbors(node))))}
        filename = f'dataset/random_generator/Generate_MIS_Graph_{i}_{j}.json'
        with open(filename, 'w') as f:
            for node, neighbors in graph_data.items():
                f.write(f'"{node}"\t{"{"}"neighbors": {json.dumps(neighbors["neighbors"])}{"}"}\n')
        
        print(f"Generated graph with {n} nodes and probability {p:.2f} saved to {filename}")
