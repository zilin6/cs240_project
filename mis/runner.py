# runner.py

import os
import json
import subprocess
import logging
import random
import shutil
import argparse
from pathlib import Path
log = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)

def run_sample_groups(input_file, selected_file,output_file, phase, alpha, mu, n):
    cmd = [
        'python', 'mis_sample.py', input_file,
        '--i-set', selected_file,
        '--phase', str(phase),
        '--alpha', str(alpha),
        '--mu', str(mu),
        '--n', str(n),
        '--jobconf', 'mapreduce.job.reduces=4',
        # '-r', 'local', 
        #   '-v',
    ]
    log.info(f"Running sampling command: {' '.join(cmd)}")
    with open(output_file, 'w') as f_out:
        subprocess.run(cmd, stdout=f_out)

def run_update_status(input_file, selected_file, output_file):
    cmd = [
        'python', 'mis_update.py', input_file,
        '--i-set', selected_file,
        # '-r', 'local',
        #   '-v',
    ]
    log.info(f"Running update command: {' '.join(cmd)}")
    with open(output_file, 'w') as f_out:
        subprocess.run(cmd, stdout=f_out)

# 用来计算degree的函数
def calc_heavy_num(grouped_file):
    num = 0
    with open(grouped_file) as f:
        for line in f:
            group_id, list = line.strip().split('\t')
            list = json.loads(list)
            group_id = json.loads(group_id)
            if str(group_id).startswith('group_'):
                # 这里的 list 是一个list, 里面是一个个的node和neighbors
                for node, neighbors in list:
                    # 这里的neighbors 是一个list
                    num += len(neighbors)
    return num

def central_select(file,output_file,I_Set,I_N_Set):
    # 每一个 group 中只选一个满足要求的
    # 返回 heavy vertice 的数量
    with open(file) as f:
        for line in f:
            group_id, list = line.strip().split('\t')
            list = json.loads(list)
            group_id = json.loads(group_id)
            if str(group_id).startswith('group_'):
                # random.shuffle(list)
                for node,neighbors in list:
                    # node, neighbors = list[0]
                    if node not in I_N_Set:
                # 阈值判断在 mapreduce中完成
                # selected.append((node, neighbors))
                        I_Set.add(node)
                        for neighbor in neighbors:
                            I_N_Set.add(neighbor)
                        break
                # 这里的neighbors 是一个list
    # print("selected : ", selected)
    # print("I_Set : ", I_Set)
    # print("I_N_Set : ", I_N_Set)
    with open(output_file, 'w') as f:
            f.write(f'{I_Set}\n')
            f.write(f'{I_N_Set}')
    
    # return selected

def centralized_finish(input_file,selected_file,I_Set,I_N_Set):
    heavy_set = set()
    heavy_dict = {}
    with open(input_file) as f:
        for line in f:
            group_id, list = line.strip().split('\t')
            list = json.loads(list)
            group_id = json.loads(group_id)
            # 但这里的 vertice 有可能已经在+
            if str(group_id).startswith('group_'):
                for node, neighbors in list:

                    heavy_dict[node] = neighbors
                    heavy_set.add(node)
   
    print("heavy_set : ", heavy_set)
    print("heavy_dict : ", heavy_dict)
   
    for node in heavy_set:
        if node not in I_N_Set:
            I_Set.add(node) 
            for neighbor in heavy_dict[node]:
                I_N_Set.add(neighbor)

    with open(selected_file, 'w') as f:
            f.write(f'{I_Set}\n')
            f.write(f'{I_N_Set}')
 
    

def run_mis_pipeline(input_file, alpha=0.1, mu=0.2):
    # input_file = initial_graph
    total_phases = int(1 / alpha)
    n = 0
    with open(input_file) as f:
        for line in f:
            n += 1

    # I set 包含 I 中的节点以及他们的邻居
    I_Set = set()
    I_N_Set = set()
    selected_file = 'I_N_Set.json'
    with open(selected_file, 'w') as f:
        f.write(f'{I_Set}\n')
        f.write(f'{I_N_Set}')
        
    for i in range(1, total_phases + 1):
        log.info(f'>>> Phase {i}')
        print("phase",i)
        grouped_file = f'phase_{i}_grouped.json'
        
        # 计算并分组：调用mis_sample.py对节点进行分组
        run_sample_groups(input_file, selected_file, grouped_file, i, alpha, mu, n)
        num = calc_heavy_num(grouped_file) # 计算重节点数量
        
        # 当重节点数量超过阈值时，循环选择并更新
        updated_file = f'state_phase_{i}.json'
        tmp = 0
        while num >= n ** (i * alpha):    
            tmp += 1
            print("in while")
            central_select(grouped_file,selected_file,I_Set,I_N_Set)
            # 初始化update_file, update_file中 去除了 I_set 中的vertice以及 他们的邻居
            run_update_status(input_file, selected_file, updated_file)
            # 打补丁加个break
            input_file = updated_file
            # 更新 grouped.json    
            shutil.copy(grouped_file, f'tmp_{i}_{tmp}.json')
            run_sample_groups(input_file, selected_file,grouped_file, i, alpha, mu, n)
            # 更新 selected_file ,其实里面就是 I_set 以及 I_N_set
            num = calc_heavy_num(grouped_file)
        # 如果没有执行 while循环,直接执行这个函数,那么selected_file仍然存在且做了不必要的I set和 I_N_Set的选择
        # 如果执行了 while 循环,那么 I_Set和I_N_Set是有效的
        centralized_finish(grouped_file,selected_file,I_Set,I_N_Set)

    # log.info(f'✅ Final MIS output stored in {input_file}')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('graph', type=str, help="Input Graph File")
    args = parser.parse_args()
    
    INPUT_FILE = args.graph
    # OUTPUT_FILE = Path("results") / Path(INPUT_FILE).name
  
    run_mis_pipeline( INPUT_FILE , alpha=0.1, mu=0.2)
