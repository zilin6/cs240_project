# setcover_sample.py

from mrjob.job import MRJob
from mrjob.step import MRStep
import json
import random
import ast
import random
import logging

logging.basicConfig(
    filename='log.txt',           # ← 输出日志文件名
    level=logging.INFO,           # ← 设置日志级别
    format='%(asctime)s %(levelname)s:%(message)s',  # 日志格式
    filemode='w'                  # 每次运行清空旧日志；用 'a' 表示追加
)


log = logging.getLogger(__name__)


class SetCoverSample(MRJob):

    def configure_args(self):
        super().configure_args()
        self.add_passthru_arg('--epsilon', type=float, default=0.1)
        self.add_passthru_arg('--alpha', type=float, default=0.1)
        self.add_passthru_arg('--mu', type=float, default=0.2)
        self.add_passthru_arg('--m', type=int, default=1000) 
        self.add_passthru_arg('--l', type=float, default=1.0)
        self.add_file_arg('--c_set',  help='Selected MIS nodes file')

    def load_selected(self):
        self.C_Set = set()
        # self.I_N_Set = set()
        with open(self.options.c_set) as f:
            lines = f.readlines()
            self.C_Set = ast.literal_eval(lines[0])
            # self.I_N_Set = ast.literal_eval(lines[1])

    def mapper_init(self):
        # log.info("11111111111111111")
        self.load_selected()

    def steps(self):
        return [MRStep(
            mapper_init=self.mapper_init,
                       mapper=self.mapper_group,
                       reducer=self.reducer_group),
                MRStep(
                    mapper=self.mapper_final,
                    reducer=self.reducer_final
                )
                ]

    def mapper_group(self, _, line):
        set_id, raw = line.strip().split('\t')
        set_id = json.loads(set_id)
        value = json.loads(raw)
        elements = value['elements']
        weight = value['weight']

        num = 0
        for ele in elements:
            if ele not in self.C_Set:
                num += 1
        # 文中的双重循环得柴分开来，第一次mapreduce就计算 S_{k,i}
        if float(num) / weight >= float(self.options.l) /  (1 + self.options.epsilon):
            for i in range(1 , int(1 / self.options.alpha) + 1):
                # for j in range(1 , 2 * (self.m) ** ( (i + 1 ) * self.alpha ) ):
                if num  >= self.options.m ** (1 - i * self.options.alpha) and num < self.options.m ** (1 - (i - 1) * self.options.alpha):
                        # random(0,1)
                    j = random.randint(1, int(2 * (self.options.m) ** (( i + 1 ) * self.options.alpha) ) )
                    # log.info(f"num : {num}")
                    # log.info(f"i : {i}")
                    # log.info(f"j range : {int(2 * (self.options.m) ** (( i + 1 ) * self.options.alpha) )}")
                    # log.info(f"j : {j}")
                    yield f'group_{i}',[j,set_id,value]

    def reducer_group(self, key, values):
        # if str(key).startswith('group_'):
        values = list(values)
        i = key.split('_')[1]
        if len(values) <= ( self.options.m ** (self.options.mu / 2)) :
            for j,set_id,raw in values:
                # log.info(f"group_{i}_{j} : {set_id,raw}")
                yield f'group_{i}_{j}', [set_id,raw]
                # yield f'group_{i}_{group_num}',{set_id,raw}
        else:
            for j,set_id,raw in  values:
                pro = random.random()
                # log.info(f"pro : {pro}")
                if pro < self.options.m ** (self.options.mu / 2) / len(values):
                    # log.info(f"group_{i}_{j} : {set_id,raw}")
                    yield f'group_{i}_{j}',[set_id,raw]
    
    def mapper_final(self,key,value):
        log.info(f"mapper_final : {key} {value}")
        yield key, value
        
    def reducer_final(self, key, values): 
        value = list(values)
        # log.info(f"reducer_final : {key} {value}")
        if len(value) <= 4 * self.options.m ** (self.options.mu / 2):
            # log.info(f"reducer_final : {key} {value}")
            yield key, value
        else:
            yield "FAIL"
            
if __name__ == '__main__':
    SetCoverSample.run()
