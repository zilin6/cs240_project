import json
import random
from typing import List, Dict, Set, Tuple


class WeightedSetCover:
    def __init__(self, sets_file: str, eta: int = 10):
        self.sets_file = sets_file
        self.eta = eta
        self.sets: Dict[str, Tuple[float, Set[int]]] = {}  # sid -> (weight, elements)
        self.universe: Set[int] = set()
        self.solution: Set[str] = set()

    def load_sets(self):
        with open(self.sets_file, "r") as f:
            for line in f:
                data = json.loads(line)
                sid = data["id"]
                weight = float(data["weight"])
                elements = set(data["elements"])
                self.sets[sid] = (weight, elements)
                self.universe.update(elements)

    def sample_elements(self, ur: Set[int]) -> Set[int]:
        p = min(1.0, 2 * self.eta / len(ur))
        return set(e for e in ur if random.random() < p)

    def local_ratio(self, sampled_elements: Set[int]) -> Set[str]:
        covered = set()
        weights = {sid: w for sid, (w, _) in self.sets.items()}
        sets = {sid: elems & sampled_elements for sid, (_, elems) in self.sets.items()
                if elems & sampled_elements}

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
                    # print("selsec",self.sets[sid][1])
        return selected

    def run(self):
        ur = set(self.universe)
        round = 1
        while ur:
            sampled = self.sample_elements(ur)
            chosen_sets = self.local_ratio(sampled)

            for sid in chosen_sets:
                self.solution.add(sid)
                ur -= self.sets[sid][1]

            round += 1
        print(f"Set IDs: {sorted(self.solution)}")
        total_weight = sum(self.sets[sid][0] for sid in self.solution)
        print(f"Total weight: {total_weight:.2f}")
        return self.solution
if __name__ == "__main__":
    solver = WeightedSetCover("input.json", eta=1)
    solver.load_sets()
    solver.run()
