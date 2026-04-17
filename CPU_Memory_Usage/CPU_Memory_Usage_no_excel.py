# -*- coding: utf-8 -*-
# @Time    : 5/17/2023 12:19 AM
# @Author  : Yuling Hou
# @File    : Python multiprocess.py
# @Software: PyCharm
"""
想要的效果：
1.python CPU_Memory_Usage.py --type (NSa6700/NSsp10700)
2.根绝输入的 type类型去Firewall_Info读取相应的盒子信息firewall info
3.然后盒子信息作为参数传递给influxdb函数去进行数据库的命名，还要传递给各个函数从而进行文件的命名
4.数据直接存进数据数据库， 不需要存入excle中
"""
import argparse
import paramiko
import Firewall_Info
import time
import re
import xlwt
from multiprocessing import Pool
from InfluxDB import save_to_influxdb_cpu,save_to_influxdb_memory,drop_measurement,save_to_influxdb_memory_verbose

class CPUMemoryTest:
    def __init__(self,ip,port,username,password,command_cpu,command_me,command_me_ver,firewall_type):
        """
        初始化ssh对象
        :param ip: Firewall IP
        :param port: ssh 端口默认22
        :param username: login username
        :param password: login password
        """
        self.ip=ip
        self.port=port
        self.username=username
        self.password=password
        #self.count=count
        self.command_cpu=command_cpu
        self.command_me=command_me
        self.command_me_ver= command_me_ver
        self.firewall_type=firewall_type

        self.ssh=paramiko.SSHClient()
        self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy)
    def ssh_connect(self,count):
        try:
            self.ssh.connect(hostname=self.ip, port=self.port, username=self.username, password=self.password, look_for_keys=False,allow_agent=False)
            print("***" + str(count + 1) + " "+ self.firewall_type + ":ssh connect successfully!***")
            self.send_command(count)
            time.sleep(30)
            self.ssh_close()
            time.sleep(90)
        except Exception as e:
            print("ssh connect error:{}",e)
            self.ssh_close()
    def send_command(self,count):
        """
        send command to Firewall and write the content to file
        :return:
        """
        try:
            con_firewall=self.ssh.invoke_shell()

            print("========CPU Utilizaiton========")
            con_firewall.send(self.command_cpu)
            time.sleep(3)
            output = con_firewall.recv(65535)
            ans = output.decode(encoding="utf-8", errors="strict")
            with open(self.firewall_type+"_cpu_usage.txt",'w+') as f:
                f.write(ans)
                time.sleep(20)
                f.close()
            self.save_data_cpu(count)

            time.sleep(20)

            print("========Memory Usage========")
            con_firewall.send(self.command_me)
            time.sleep(3)
            output = con_firewall.recv(65535)
            ans = output.decode(encoding="utf-8", errors="strict")
            with open(self.firewall_type+"_memory.txt", 'w+') as f:
                f.write(ans)
                time.sleep(20)
                f.close()
            self.save_data_memory(count)

            print("========Memory Usage Verbose========")
            con_firewall.send(self.command_me_ver)
            time.sleep(3)
            output = con_firewall.recv(65535)
            ans = output.decode(encoding="utf-8", errors="strict")
            with open(self.firewall_type+"_memory_verbose.txt", 'w+') as f:
                f.write(ans)
                time.sleep(20)
                f.close()
            self.save_data_memory_verbose(count)

            time.sleep(20)

        except Exception as e:
            print("send command failed!{}",e)
    def save_data_cpu(self, count):
        """
        save data to excel
        :param count:
        :return:
        """
        with open(self.firewall_type+"_cpu_usage.txt", 'r+') as fs:
            for line in fs.readlines():
                re_str = r'\d+\.\d\d\%$'
                if "Current 1s CPU Utilization:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    tol_data_c = "".join(res)
                if "Current 10s CPU Utilization:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    free_data_c = "".join(res)
                if "Total Average CPU Utilization:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    ava_data_c = "".join(res)
                """
                save data to influxdb
                :param count:
                :return:
                """
            save_to_influxdb_cpu(self.firewall_type,float(tol_data_c[0:-1]),float(free_data_c[0:-1]),float(ava_data_c[0:-1]))
            print("recode " + self.firewall_type+ " cpu data success!")
            time.sleep(20)
    def save_data_memory(self,count):
        """
        save data to excel
        :param count:
        :return:
        """
        with open(self.firewall_type+"_memory.txt", 'r+') as fs:
            for line in fs.readlines():
                re_str = r'\d+\sKiB$'
                if "Total system memory:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    tol_data = "".join(res)
                if "Free system memory:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    free_data = "".join(res)
                if "Available system memory:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    ava_data = "".join(res)
                if "All Available memory:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    all_data = "".join(res)
            save_to_influxdb_memory(self.firewall_type,int(tol_data[0:-3]), int(free_data[0:-3]), int(ava_data[0:-3]),int(all_data[0:-3]))
            print("recode "+self.firewall_type+ " memory data success!")
            time.sleep(20)

    def save_data_memory_verbose(self,count):
        """
        save data to excel
        :param count:
        :return:
        """
        with open(self.firewall_type+"_memory_verbose.txt", 'r+') as fs:
            for line in fs.readlines():
                re_str = r'\d+\d$'
                if "size-16" in line:
                    #print(line.strip())
                    res = re.findall(re_str, line.strip())
                    data_16 = "".join(res)
                if "size-32" in line:
                    #print(line.strip())
                    res = re.findall(re_str, line.strip())
                    data_32 = "".join(res)
                if "size-64" in line:
                    #print(line.strip())
                    res = re.findall(re_str, line.strip())
                    data_64 = "".join(res)
                if "size-128" in line:
                    #print(line.strip())
                    res = re.findall(re_str, line.strip())
                    data_128 = "".join(res)
                if "size-256" in line:
                    #print(line.strip())
                    res = re.findall(re_str, line.strip())
                    data_256 = "".join(res)
                if "size-512" in line:
                    #print(line.strip())
                    res = re.findall(re_str, line.strip())
                    data_512 = "".join(res)
                re_ver = r'^size-\dK\s+\d+\d$'
                if "size-1K" in line:
                    #print(line.strip())
                    res = re.findall(re_ver, line.strip())
                    new_line = "".join(res)
                    if new_line != "":
                        res = re.findall(re_str, new_line)
                        data_1k = "".join(res)
                if "size-2K" in line:
                    # print(line.strip())
                    res = re.findall(re_ver, line.strip())
                    new_line = "".join(res)
                    if new_line != "":
                        res = re.findall(re_str, new_line)
                        data_2k = "".join(res)
                if "size-4K" in line:
                    # print(line.strip())
                    res = re.findall(re_ver, line.strip())
                    new_line = "".join(res)
                    if new_line != "":
                        res = re.findall(re_str, new_line)
                        data_4k = "".join(res)
                if "size-8K" in line:
                    # print(line.strip())
                    res = re.findall(re_ver, line.strip())
                    new_line = "".join(res)
                    if new_line != "":
                        res = re.findall(re_str, new_line)
                        data_8k = "".join(res)
                if "size-16K" in line:
                    # print(line.strip())
                    res = re.findall(re_ver, line.strip())
                    new_line = "".join(res)
                    if new_line != "":
                        res = re.findall(re_str, new_line)
                        data_16k = "".join(res)
                if "size-24K" in line:
                    # print(line.strip())
                    res = re.findall(re_ver, line.strip())
                    new_line = "".join(res)
                    if new_line != "":
                        res = re.findall(re_str, new_line)
                        data_24k = "".join(res)
                if "size-32K" in line:
                    # print(line.strip())
                    res = re.findall(re_ver, line.strip())
                    new_line = "".join(res)
                    if new_line != "":
                        res = re.findall(re_str, new_line)
                        data_32k = "".join(res)
                if "size-64K" in line:
                    # print(line.strip())
                    res = re.findall(re_ver, line.strip())
                    new_line = "".join(res)
                    if new_line != "":
                        res = re.findall(re_str, new_line)
                        data_64k = "".join(res)
                if "size-128K" in line:
                    # print(line.strip())
                    res = re.findall(re_ver, line.strip())
                    new_line = "".join(res)
                    if new_line != "":
                        res = re.findall(re_str, new_line)
                        data_128k = "".join(res)
                if "size-256K" in line:
                    # print(line.strip())
                    res = re.findall(re_ver, line.strip())
                    new_line = "".join(res)
                    if new_line != "":
                        res = re.findall(re_str, new_line)
                        data_256k = "".join(res)
                re_oversize=r"^size-oversize\s+\d+\d$"
                if "size-oversize" in line:
                    # print(line.strip())
                    res = re.findall(re_oversize, line.strip())
                    new_line = "".join(res)
                    if new_line != "":
                        res = re.findall(re_str, new_line)
                        data_oversize = "".join(res)
            save_to_influxdb_memory_verbose(self.firewall_type,int(data_16), int(data_32), int(data_64),int(data_128),int(data_256),
                                            int(data_512),int(data_1k),int(data_2k),int(data_4k),int(data_8k),int(data_16k),
                                            int(data_24k),int(data_32k),int(data_64k),int(data_128k),int(data_256k),int(data_oversize))
            print("recode "+self.firewall_type+ " memory verbose success!")
            time.sleep(20)

    def ssh_close(self):
        try:
            self.ssh.close()
        except Exception as e:
            print("ssh close failed!{}",e)

    def drop_measurement(self,firewall_type):
        drop_measurement(self.firewall_type)
def  cpu_memory_task(fw_type):

    print('Run task %s ...'%(fw_type))

    # 查询cpu utilizaiton 的命令, 这个命令都放在Firewall_Info中， 做到数据和代码分离
    comamnd_cpu = Firewall_Info.command_cpu
    # 查询 memory utilizaiton 的命令
    command_me = Firewall_Info.command_memory
    command_me_ver = Firewall_Info.command_memory_verbose
    firewall_type=''
    # 判断fireall_type是否在Firewall_Info中， 从而获取盒子对应的所有信息， 包括ip， port， username，password并且打印参数
    print("========" + fw_type + " Information========")
    if fw_type in Firewall_Info.firewall_type:
        firewall_info = Firewall_Info.firewall_type[fw_type]
        ip = firewall_info["ip"]
        print(fw_type + " ip " + ": " + ip)
        port = firewall_info["port"]
        print(fw_type + " port " + ": " + str(port))
        username = firewall_info["username"]
        print(fw_type + " username " + ": " + username)
        password = firewall_info["password"]
        print(fw_type + " password " + ": " + password)
        try:
            # 创建一个CPUMemoryTest对象，然后实例化
            cpume_test = CPUMemoryTest(ip=ip, port=port, username=username, password=password, command_cpu=comamnd_cpu,
                                       command_me=command_me,command_me_ver = command_me_ver, firewall_type=fw_type)
            # delete influxdb measurement including cpu and memory table;
            # 将firewall_type传入drop_measurement()中
            cpume_test.drop_measurement(firewall_type)
            count = 0
            while True:
                cpume_test.ssh_connect(count)
                count += 1
        except Exception as e:
            print(e)

if __name__=="__main__":
    firewall_type_list=[]
    #用来监测CPU Utilization和 Memory Utilizaiton
    """
    创建一个解析器， 创建ArgumentParser对象，    
    """
    parser = argparse.ArgumentParser(description='python3 CPU_Memory_Usage.py --firewall-type NSa4700/NSa5700/NSa6700/NSsp10700/NSsp11700/NSsp15700')
    parser.add_argument('--firewall-type', type=list, required=True, nargs='+', help='specify firewall type')
    #解析参数
    args = parser.parse_args()
    firewall_type=args.firewall_type
    type_len=len(args.firewall_type)
    print(type_len)


    for i in range(type_len):
        type_arg="".join(firewall_type[i])
        firewall_type_list.append(type_arg)
        print(type_arg)
        #firewall_type_list.append(type_arg)

    print(firewall_type_list)
    #这里设置允许同时运行的的进程数量要考虑机器cpu的数量，进程的数量最好别小于cpu的数量，
    # 因为即使大于cpu的数量，增加了任务调度的时间，效率反而不能有效提高
    p = Pool(type_len)
    for item in firewall_type_list:
        p.apply_async(cpu_memory_task, args=(item,))
    p.close()
    p.join()
