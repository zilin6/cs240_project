from collections import defaultdict
import json

graph = defaultdict(set)

# 读取边文件
with open("edges.txt") as f:
    for line in f:
        tokens = line.strip().split()
        if len(tokens) != 2:
            continue  # 忽略无效行
        u, v = tokens
        graph[u].add(v)
        graph[v].add(u)

# 写入初始化 JSON 状态
with open("graph_init.json", "w") as fout:
    for node in graph:
        neighbors = list(graph[node])
        data = {
            "neighbors": neighbors
        }
        fout.write(f"{json.dumps(node)}\t{json.dumps(data)}\n")
