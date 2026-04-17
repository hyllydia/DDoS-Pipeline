#coding:utf-8
"""
Author:Hou Yuling
Time:10/20/2022 11:00 AM
"""
import re
version='sw_nssp_10700_eng.7.0.1-5095-R3547-H36564-1480.bin.sig'
re_str=r'7\.0\.1\-\d{4}\-.\d{4}$'
res=re.findall(re_str,version)[0]
print(res)