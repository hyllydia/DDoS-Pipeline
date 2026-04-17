# -*- coding: utf-8 -*-
# @Time    : 2024/2/25 22:41
# @Author  : Yuling Hou
# @File    : test_ver2.py
# @Software: PyCharm
import re
str1="Type: size-1K"
l_ver=["size-1K                 11219","Type: size-1K","Zone: size-1K (run every 240 minutes)"]
re_ver = r'^size-\dK\s+\d+\d$'
for item in l_ver:
    res = re.findall(re_ver,item)
    data = "".join(res)
    #print(type(data))
    print("data:"+str(data))