import json
import random
import os
import tempfile
from typing import Dict, Set, Tuple
from mrjob.job import MRJob
from mrjob.runner import MRJobRunner


class WeightedSetCoverSolver:
    def __init__(self, input_file: str, eta: int = 10):
        self.input_file = input_file
        self.eta = eta
        self.sets: Dict[str, Tuple[float, Set[int]]] = {}  # sid -> (weight, elements)
        self.universe: Set[int] = set()
        self.solution: Set[str] = set()
        self.load_sets()

    def load_sets(self):
        """加载集合系统并构建全集"""
        with open(self.input_file, 'r') as f:
            for line in f:
                data = json.loads(line)
                sid = data['id']
                weight = float(data['weight'])
                elements = set(data['elements'])
                self.sets[sid] = (weight, elements)
                self.universe.update(elements)

    def sample_elements(self, ur: Set[int]) -> Set[int]:
        """使用 mrjob 并行采样未覆盖元素"""
        with tempfile.NamedTemporaryFile(mode='w+', delete=False) as tmp_input:
            for sid, (_, elems) in self.sets.items():
                if elems & ur:
                    data = {"id": sid, "elements": list(elems & ur)}
                    tmp_input.write(json.dumps(data) + "\n")
            tmp_input_path = tmp_input.name

        class MRSampleElements(MRJob):
            
            def configure_args(inner_self):
                super(MRSampleElements, inner_self).configure_args()
                inner_self.add_passthru_arg('--eta', type=int)
                inner_self.add_passthru_arg('--total_elements', type=int)

            def mapper(inner_self, _, line):
                record = json.loads(line)
                elements = record["elements"]
                p = min(1.0, 2 * inner_self.options.eta / inner_self.options.total_elements)
                for e in elements:
                    # yield e, None
                    # import sys
                    # sys.stderr.write(f"Sampling element {e} with probability {p:.4f}\n")
                    if random.random() < p:
                        yield e, None

            def reducer(inner_self, key, values):
                yield None, key

        args = [tmp_input_path, '--eta', str(self.eta), '--total_elements', str(len(ur))]
        sampled = set()
        mr_job = MRSampleElements(args=args)
        with mr_job.make_runner() as runner:
            runner.run()
            for _, element in mr_job.parse_output(runner.cat_output()):
                sampled.add(element)

        os.unlink(tmp_input_path)
        return sampled

    def local_ratio(self, sampled: Set[int]) -> Set[str]:
        weights = {sid: w for sid, (w, _) in self.sets.items()}
        sets = {sid: elems & sampled for sid, (_, elems) in self.sets.items()
                if elems & sampled}
        covered = set()
        selected = set()

        while True:
            remaining = set().union(*sets.values()) - covered
            if not remaining:
                break
            j = next(iter(remaining))
            containing = [sid for sid, elems in sets.items() if j in elems]
            if not containing:
                continue
            min_w = min(weights[sid] for sid in containing)
            for sid in containing:
                weights[sid] -= min_w
                if weights[sid] <= 1e-6:
                    selected.add(sid)
                    covered.update(self.sets[sid][1])
        return selected

    def run(self):
        ur = set(self.universe)
        round = 1
        while ur:
            sampled = self.sample_elements(ur)
            chosen = self.local_ratio(sampled)
            for sid in chosen:
                self.solution.add(sid)
                ur -= self.sets[sid][1]
            round += 1
        print("Set IDs:", sorted(self.solution))
        total_weight = sum(self.sets[sid][0] for sid in self.solution)
        print(f"Total weight: {total_weight:.2f}")


if __name__ == "__main__":
    solver = WeightedSetCoverSolver("input.json", eta=1)
    solver.run()
