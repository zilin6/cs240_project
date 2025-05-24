# mis_sample.py

from mrjob.job import MRJob
from mrjob.step import MRStep
import json
import random
import logging
import ast

log = logging.getLogger(__name__)

class MISSampleGroups(MRJob):

    def configure_args(self):
        super().configure_args()
        self.add_passthru_arg('--alpha', type=float, default=0.1)
        self.add_passthru_arg('--mu', type=float, default=0.2)
        self.add_passthru_arg('--n', type=int, default=1000)
        self.add_passthru_arg('--phase', type=int, default=1)
        self.add_file_arg('--i-set', help='Selected MIS nodes file')
        
    def load_selected(self):
        self.I_Set = set()
        self.I_N_Set = set()
        # self.neighbor_map = {}
        # 这里直接由中心节点计算好 I 以及 I 中vertice 的邻居的集合再传进来比较节省时间
        with open(self.options.i_set) as f:
            lines = f.readlines()
            self.I_Set = ast.literal_eval(lines[0])
            self.I_N_Set = ast.literal_eval(lines[1])

    def mapper_init(self):
        self.load_selected()

    def steps(self):
        return [MRStep(mapper_init=self.mapper_init,mapper=self.mapper_group,reducer=self.reducer_merge_group)]

    def mapper_group(self, _, line):
        node, raw = line.strip().split('\t')
        value = json.loads(raw)
        node = json.loads(node)
        # 这里应该根据 self.I_Set 以及 self.I_N_Set 来重新计算 degree
        degree = 0
        if node in self.I_Set or node in self.I_N_Set:
            return 
        for neighbor in value['neighbors']:
            if (neighbor not in self.I_Set) and (neighbor not in self.I_N_Set):
                degree += 1
        i = self.options.phase
        n = self.options.n
        alpha = self.options.alpha
        threshold = n ** (1 - i * alpha)

        if degree >= threshold:
            group_count = max(1, int(n ** (i * alpha)))
            group_id = random.randint(0, group_count - 1)
            yield f'group_{group_id}', [node, value['neighbors']]
        else:
            yield node, value

    # 感觉这里可以加一个reducer，将同一组的数据合并起来
    def reducer_merge_group(self, key, values):
        if str(key).startswith('group_'):
            combined = list(values)
            yield key, combined
        # 不能扔掉普通vertice,因为可能当前迭代不算heavy vertice ,后面 阈值下降就满足要求了
        else:
            for val in values:
                yield key, val

if __name__ == '__main__':
    MISSampleGroups.run()
