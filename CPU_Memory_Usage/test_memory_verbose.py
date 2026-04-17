# -*- coding: utf-8 -*-
# @Time    : 2024/2/25 21:54
# @Author  : Yuling Hou
# @File    : test_memory_verbose.py
# @Software: PyCharm
import re
memory_verbose={}
def me_data():
    with open("NSa4700_memory_verbose.txt",'r+') as f:
        for line in f.readlines():
            re_ver = r"^size-\w+\s+\d+\d$"
            res = re.findall(re_ver,line.strip())
            if  res:
                re_key=r'^size-\w+'
                re_value=r'\d+\d$'
                key = re.findall(re_key,"".join(res))
                value = re.findall(re_value,"".join(res))
                memory_verbose["".join(key)] = "".join(value)
    #print(memory_verbose)
    print_me_data(**memory_verbose)
                #print("".join(data))
                #memory_verbose.append("".join(data))

                #print_me_data(memory_verbose)
def print_me_data(**kwargs):
    for key,value in memory_verbose.items():
        print(key+":"+value)














    #     if not res:
    #         memory_verbose .append(res)
    # print(memory_verbose)
        # re_str=r"\d+\d$"
        #res = re.findall(re_ver,line.strip())
        #print(res)
        #data = "".join(res)
        # data_1K = re.findall(re_str,data)
        # print(data_1K)

        # re_str = r"\d+\d$"
        # if "size-oversize" in line:
        #     print(line.strip())
        #     res_line = re.findall(re_ver,line.strip())
        #     new_line = "".join(res_line)
        #     print("new_line:"+new_line)
        #     if new_line !="":
        #         res = re.findall(re_str, new_line)
        #         data_1k = "".join(res)
        #         print("***"+data_1k)
if __name__ == '__main__':
    me_data()
