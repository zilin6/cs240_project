import os
import json
import subprocess
import logging
import ast
import shutil
import argparse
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
        '-r', 'local',
        '--jobconf', 'mapreduce.job.reduces=4'
    ]

    while True:
        with open(output_file, 'w') as f_out:
            subprocess.run(cmd, stdout=f_out, cwd='./')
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
    # alpha后面再变吧
    # alpha = 0.5
    mu = 1
    alpha = mu/ 8
    epsilon = 0.7
    # m = 0
    l = 0
    n = 0
    total_elements = set()
    with open(input_file) as f:
        for line in f:
            n += 1
            set_id, val_str = line.split('\t')
            val = json.loads(val_str)
            elements = val["elements"]
            weight = val["weight"]
          
            for element in elements:    
                total_elements.add(element)
            l = max(1 , len(elements) / weight)       
    # 这里需要使用mapreduce计算l吗？先遍历吧，需要的话后面加，感觉不需要
    # print("l : ", l)
    m = len(total_elements)
    print("n",n)
    print("m",m)
    print("l",l)
    S_Set = set()
    C_Set = set()
    C_Set_file = 'C_Set.json'
    write_set_file(C_Set, C_Set_file)
    output_file = 'output.json'
    total_weight = 0
    # n 为 元素总数量
    # print(num)
    # print(total_elements)
   
    while len(C_Set) < len(total_elements):
       
         # 这里需要有一个 mapreduce 来计算每个集合的单位代价
         # 参数 C_Set, l , \epsilon
        # print("length of C_Set",len(C_Set))
        run_sample_groups(input_file, C_Set_file, output_file,epsilon,alpha,mu,m,l)
        # print(1)
        with open(output_file) as f:
            for line in f:
                group_id, val_str = line.split('\t')
                group_id = json.loads(group_id)
                val_list = json.loads(val_str)
                # print(group_id,val_list)
                for set_id,raw in val_list:
                    S_Set.add(set_id)
                    # total_weight += raw['weight']
                    for ele in raw['elements']:
                        C_Set.add(ele)
                        # total_weight += 
                    with open(C_Set_file, 'w') as f_1:
                        f_1.write(f'{C_Set}\n')
                # print("S_Set : ",S_Set)
                # print("C_Set : ",C_Set)
            
        l = l / (1 + epsilon)
    print(S_Set)
    # print(total_weight)
    print("Finished")

if __name__ == '__main__':
    # run_setcover_pipeline('dataset/foodreview_generate/test.json')
    parser = argparse.ArgumentParser(description="Run set cover pipeline.")
    parser.add_argument("input_file", type=str, help="Path to the input data file.")
    args = parser.parse_args()

    # Run the pipeline with the provided input file
    run_setcover_pipeline(args.input_file)