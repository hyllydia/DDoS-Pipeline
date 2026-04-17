#coding:utf-8
"""
Author:Hou Yuling
Time:11/29/2022 2:21 PM
"""
import telnetlib
import logging
import time
import sys
import re
import xlwt
#import xlrd


def cpu_usage(num,host,port):
    tn=telnetlib.Telnet()
    try:
        tn.open(host=host, port=port, timeout=5)
        #15K-2: 10.7.1.107/2048
        #tn.open("10.7.1.107", 2048, timeout=5)
        #username = 'root'
        tn.read_until(b'login:', timeout=2)
        tn.write(('root').encode('ascii') + b'\n')
        tn.read_until(b'Password:', timeout=2)
        tn.write(('123456').encode('ascii') + b'\n')
        #tn.read_until(b'localhost login:', timeout=3)
        tn.write(b'\n')

        # tn.write(("techsupport").encode('ascii')+b'\n')
        # tn.read_until(b'Password:', timeout=2)
        # tn.write(('sonicwall-514').encode('ascii') + b'\n')
        # tn.write(b'\n')
        # tn.read_until(b'ChassisOS-1 >', timeout=2)
        # tn.write(('smconsole 1').encode('ascii') + b'\n')

        tn.read_until(b'User:', timeout=3)
        tn.write(b'\n')
        command = tn.read_some()
        logging.info(command)
        tn.write(b'\n')
        tn.write(('admin').encode('ascii') + b'\n')
        tn.read_until(b'Password:', timeout=2)
        tn.write(('sonicwall').encode('ascii') + b'\n')
        tn.write(b'\n')
        #创建excel表格用来存放数据
        xls = xlwt.Workbook()
        sheet1 = xls.add_sheet("Current 1s CPU Utilization")
        sheet2 = xls.add_sheet("Current 10s CPU Utilization")
        sheet3 = xls.add_sheet("Total Average CPU Utilization")

        loop=num+1
        for i in range(1,loop):
            try:
                print(str(i)+":cpu usage")
                tn.write(("diag show cpu").encode('ascii')+b'\n')
                response=tn.read_very_eager().decode('utf-8')
                #logging.info(response)
                #print(response)
                with open("cpu_usage_10700.txt",'w+',encoding='utf-8') as f:
                    f.write(response)
                    time.sleep(30)
                    f.close()
                with open("cpu_usage_10700.txt",'r+') as f_:
                    for line in f_.readlines():
                        re_str = r'\d+\.\d\d\%$'
                        if "Current 1s CPU Utilization: " in line:
                            ans=re.findall(re_str,line.strip())
                            #print(ans)
                            cur1_data="".join(ans)
                            #print("*")
                            print(cur1_data)
                            sheet1.write(i-1, 0, cur1_data)
                        if "Current 10s CPU Utilization: " in line:
                            ans = re.findall(re_str, line.strip())
                            cur10_data="".join(ans)
                            print(cur10_data)
                            sheet2.write(i-1, 0, cur10_data)
                        if "Total Average CPU Utilization: " in line:
                            ans = re.findall(re_str, line.strip())
                            avg_data="".join(ans)
                            print(avg_data)
                            sheet3.write(i-1, 0, avg_data)
                    #f_.close()
                xls.save("D:\cpu_usage_10700.xls")
                print("recode data success!")
                time.sleep(180)
            except KeyboardInterrupt:
                print("exit")
                sys.exit(0)
    except Exception as e:
        print(e)
if __name__=="__main__":
    #用来监测NSsp15700-1/2 CPU Usage Utilization, 每3min执行一次'diag show cpu',执行300次， 监测cpu15个小时
    num=300
    #15K-1 :10.7.1.111/2006
    # 15K-2: 10.7.1.107/2048
    # NSsp10700 10.7.1.103/2014
    console_host="10.7.1.103"
    console_port=2014
    cpu_usage(num,host=console_host,port=console_port)
