# -*- coding: utf-8 -*-
# @Time    : 5/17/2023 12:19 AM
# @Author  : Yuling Hou
# @File    : Python multiprocess.py
# @Software: PyCharm
from multiprocessing import Pool
import os, time, random
def long_time_task(name):
    print('Run task %s (%s)...' % (name, os.getpid()))
    start = time.time()
    time.sleep(random.random() * 3)
    end = time.time()
    print('Task %s runs %0.2f seconds.' % (name, (end - start)))

if __name__=='__main__':
    print('Parent process %s.' % os.getpid())
    p = Pool(4)
    ll_a=['a1','a2']
    for i,j in enumerate(ll_a):
        p.apply_async(long_time_task, args=(j,))
    print('Waiting for all subprocesses done...')
    p.close()
    p.join()
    print('All subprocesses done.')