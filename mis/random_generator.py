import networkx as nx
import json

G = nx.erdos_renyi_graph(10, 0.3)

graph_data = {}
for node in G.nodes():
    graph_data[str(node)] = {"neighbors": list(map(str, list(G.neighbors(node))))}

with open('D:/Shanghaitech/2025Spring/CS240/Project/cs240_project/mis/dataset/Artificial_generate/Artificial_Generate_MIS_Graph_Init.json', 'w') as f:
    for node, neighbors in graph_data.items():
        f.write(f'"{node}"\t{"{"}"neighbors": {json.dumps(neighbors["neighbors"])}{"}"}\n')