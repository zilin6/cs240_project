from mrjob.job import MRJob
import json
import random
from collections import defaultdict
import logging
log = logging.getLogger(__name__)

class MRRandomizedLocalRatio(MRJob):

    def configure_args(self):
        super().configure_args()
        self.add_passthru_arg('--mu', type=float, default=0.5)     # 控制 η=n^{1+μ}
        self.add_passthru_arg('--max-rounds', type=int, default=10)

    def mapper(self, _, line):
        # 解析输入："A"    {"weight":1,"neighbors": ["C", "D", "B"]}
        node_id, raw = line.strip().split('\t')
        node_id = node_id.strip('"')
        node_info = json.loads(raw)
        weight = node_info['weight']
        neighbors = node_info['neighbors']

        for neighbor in neighbors:
            if node_id < neighbor:
                yield 'graph', (node_id, neighbor, weight, None)
            else:
                yield 'graph', (neighbor, node_id, None, weight)

    def reducer(self, _, values):
        edges = {}
        weights = {}
        for u, v, wu, wv in values:
            if (u, v) not in edges:
                edges[(u, v)] = [0.0, 0.0]
            if wu is not None:
                edges[(u, v)][0] = wu
                weights[u] = wu
            if wv is not None:
                edges[(u, v)][1] = wv
                weights[v] = wv
        orig_weights = weights.copy()
        # 所有未覆盖的边初始化为 E
        uncovered_edges = set(edges.keys())
        covered_nodes = set()
        n = len(weights)
        η = n ** (1 + self.options.mu)

        for round in range(self.options.max_rounds):
            if not uncovered_edges:
                break
            p = min(1.0, η / len(uncovered_edges))
            sampled_edges = [e for e in uncovered_edges if random.random() <= p]
            # local_cover = set()
            for u, v in sampled_edges:
                if u in covered_nodes and v in covered_nodes:
                    continue
                # log.info(f"weights : {weights}")
                eps = min(weights[u], weights[v])
                weights[u] -= eps
                weights[v] -= eps
                if weights[u] == 0:
                    # local_cover.add(u)
                    covered_nodes.add(u)
                elif weights[v] == 0:
                    # local_cover.add(v)
                    covered_nodes.add(v)
                    
            uncovered_edges -= {
                (u, v) for (u, v) in uncovered_edges if u in covered_nodes or v in covered_nodes
            }

            # new_uncovered = set()
            # for u, v in uncovered_edges:
            #     if u not in local_cover and v not in local_cover:
            #         new_uncovered.add((u, v))
            # uncovered_edges = new_uncovered

        sum = 0
        for node in sorted(covered_nodes):
            yield 'cover', node
            sum += orig_weights[node]
        yield 'sum_cost', sum

if __name__ == '__main__':
    MRRandomizedLocalRatio.run()
