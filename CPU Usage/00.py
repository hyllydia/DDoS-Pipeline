#coding:utf-8
"""
Author:Hou Yuling
Time:11/29/2022 5:05 PM
"""
import re
with open("cpu_usage.txt", 'r') as f_:
    for line in f_:
        if "Current 1s CPU Utilization:" in line:
            print(line)
            ll=line.strip().split(":")
            print(ll[1])
            re_str="^[0-9]+\.[0=9]{2}"
            print(re.findall(re_str,line))

    # re1 = r'Current 1s CPU Utilization:\d+\.\d\d\%$'
    # print(f_.read())
    # print(type(f_.read()))
    # msg = re.findall(re1, f_.read())
    # print(msg)