import os
import json
import subprocess
import logging
import ast
import shutil



def write_set_file(C_Set,  path):
    with open(path, 'w') as f:
        print(path)
        f.write(f'{C_Set}\n')
   

def run_sample_groups(input_file, c_set_file, output_file, epsilon, alpha, mu, m, l):
    cmd = [
        'python', 'wcs_sample.py', input_file,
        '--epsilon', str(epsilon),
        '--alpha', str(alpha),
        '--mu', str(mu),
        '--m', str(m),
        '--l', str(l),
        '--c_set', c_set_file,
        '-r', 'local', '--jobconf', 'mapreduce.job.reduces=4'
    ]
    # log.info(f"Running sampling command: {' '.join(cmd)}")
    while True:
        with open(output_file, 'w') as f_out:
            subprocess.run(cmd, stdout=f_out)
        if not sampling_failed(output_file):
            break
        print("retry")

def sampling_failed(output_file):
    with open(output_file) as f:
        for line in f:
            if line.strip().startswith('"FAIL"') or line.strip().startswith('FAIL'):
                return True
    return False


def run_setcover_pipeline(input_file):
    # input_file = initial_file
    # alpha后面再变吧
    alpha = 0.5
    mu = 0.5
    epsilon = 0.5
    m = 10
    l = 0
    with open(input_file) as f:
        for line in f:
            # print(line)
            set_id, val_str = line.split('\t')
            val = json.loads(val_str)
            elements = val["elements"]
            weight = val["weight"]
            l = max(1 , len(elements) / weight)       
    # 这里需要使用mapreduce计算l吗？先遍历吧，需要的话后面加，感觉不需要
    print("l : ", l)
    S_Set = set()
    C_Set = set()
    C_Set_file = 'C_Set.json'
    write_set_file(C_Set, C_Set_file)
    output_file = 'output.json'
    # n 为 元素总数量
    while len(C_Set) <= 15:

         # 这里需要有一个 mapreduce 来计算每个集合的单位代价
         # 参数 C_Set, l , \epsilon
        run_sample_groups(input_file, C_Set_file, output_file,epsilon,alpha,mu,m,l)
        # for i in range(1, int (1 / alpha) + 1):
        #     for j in range(1, int(2 * (m) ** ((i + 1) * alpha)) + 1):
        with open(output_file) as f:
            for line in f:
                group_id, val_str = line.split('\t')
                group_id = json.loads(group_id)
                val_list = json.loads(val_str)
                print(group_id,val_list)
                for set_id,raw in val_list:
                    S_Set.add(set_id)
                    for ele in raw['elements']:
                        C_Set.add(ele)
                    with open(C_Set_file, 'w') as f:
                        f.write(f'{C_Set}\n')
                    # 还要将C_Set写入C_Set.JSON
                    print("S_Set : ",S_Set)
                    print("C_Set : ",C_Set)
            
        l = l / (1 + epsilon)

    # log.info(f'✅ Final Set Cover stored in {output_file}')
    print("finish")

if __name__ == '__main__':
    run_setcover_pipeline('input.json')
