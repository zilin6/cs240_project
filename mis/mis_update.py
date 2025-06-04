# mis_update.py

from mrjob.job import MRJob
from mrjob.step import MRStep
import json
import logging
import ast
log = logging.getLogger(__name__)

class MISUpdateStatus(MRJob):

    def configure_args(self):
        super().configure_args()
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

    # 输入应该是所有节点，不过直接忽略所有 I 中的节点 以及他们的邻居
    def mapper(self, _, line):
       
        node, raw = line.strip().split('\t')
        value = json.loads(raw)
        node = json.loads(node)
        if node in self.I_Set or node in self.I_N_Set:
            return 
        # 逻辑 ，如果这个点不为 I 或者 I 的邻居 ， 那么将 这个点的 邻居 中属于 I set 的点 删掉 并更新 degree
        new_neighbors = []
        for neighbor in value['neighbors']:
            if (neighbor not in self.I_Set) and (neighbor not in self.I_N_Set):
                new_neighbors.append(neighbor) 
        log.info(f"node : {node}, value : {value}")
        # 需要输出目前不是 heavy vertice 的节点 以及 heavy vertice 剩下的满足要求的节点 ：  满足阈值要求
        yield node, {"neighbors": new_neighbors}

    # 也许，这一步， 输入的I ，然后 MAPPER yeild的是I 在广播


    # 我感觉这里只需要mapper,不需要reducer
    # def reducer(self, key, values):
    #     # 这里要加上 d_{I}(v)的计算，然后重新计算heavy vertex
    #     # 重新计算需要的信息 ：I 的中点，以及他们的邻居， 这个for循环中(还没有进入while循环)计算出的heavy vertex的集合
    #     # 在reducer中计算
    #     for vertice in self.I_union: 

    #         return 
    #     for val in values:
    #         yield key, val

    def steps(self):
        return [MRStep(mapper_init=self.mapper_init, mapper=self.mapper)]

if __name__ == '__main__':
    MISUpdateStatus.run()
