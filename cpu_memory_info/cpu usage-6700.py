#coding:utf-8
"""
Author:Hou Yuling
Time:11/29/2022 2:21 PM
"""
import paramiko
import time
import re
import xlwt
from InfluxDB import save_to_influxdb,drop_measurement
import firewall_info

class SSHTest:
    def __init__(self,ip,port,username,password,command):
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
        self.command=command

        self.ssh=paramiko.SSHClient()
        self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy)
    def ssh_connect(self,count):
        try:
            self.ssh.connect(hostname=self.ip, port=self.port, username=self.username, password=self.password, look_for_keys=False,allow_agent=False)
            print("***" + str(count + 1) + ":ssh connect successfully!***")
            self.send_command(count)
            time.sleep(20)
            self.ssh_close()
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
            con_firewall.send(self.command)
            time.sleep(3)
            output = con_firewall.recv(65535)
            ans = output.decode(encoding="utf-8", errors="strict")
            with open("cpu_usage_6700.txt",'w+') as f:
                f.write(ans)
                time.sleep(20)
                f.close()
            self.save_data(count)
        except Exception as e:
            print("send command failed!{}",e)
    def save_data(self, count):
        """
        save data to excel
        :param count:
        :return:
        """
        with open("cpu_usage_6700.txt", 'r+') as fs:
            for line in fs.readlines():
                re_str = r'\d+\.\d\d\%$'
                if "Current 1s CPU Utilization:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    tol_data = "".join(res)
                    #print(type(tol_data))
                    sheet1.write(count, 0, tol_data)
                if "Current 10s CPU Utilization:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    free_data = "".join(res)
                    # print(free_data)
                    sheet2.write(count, 0, free_data)
                if "Total Average CPU Utilization:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    ava_data = "".join(res)
                    # print(ava_data)
                    sheet3.write(count, 0, ava_data)
                """
                save data to influxdb
                :param count:
                :return:
                """
            save_to_influxdb(float(tol_data[0:-1]),float(free_data[0:-1]),float(ava_data[0:-1]))
            xls.save("D:\cpu_usage_6700.xls")
            print("recode data success!")
            time.sleep(180)
    def ssh_close(self):
        try:
            self.ssh.close()
        except Exception as e:
            print("ssh close failed!{}",e)
if __name__=="__main__":
    #用来监测NSsp15700-1/2 CPU Usage Utilization, 每3min执行一次'diag show cpu',执行300次， 监测cpu15个小时
    num=300
    #15K-1 :10.7.1.111/2006
    # 15K-2: 10.7.1.107/2048
    # NSsp10700 10.7.1.103/2014
    #NSa6700 Telnet进去， 输入命令output是乱码的所以无法准确定位想要的数据， 现在更改为ssh的办法
    # console_host="10.7.1.103"
    # console_port=2037


    ip_6700=firewall_info.NSa6700["ip"]
    print(ip_6700)
    port = firewall_info.NSa6700["port"]
    username = firewall_info.NSa6700["username"]
    password = firewall_info.NSa6700["password"]
    comamnd = "diag show cpu\n"

    # create excel
    xls = xlwt.Workbook()
    sheet1 = xls.add_sheet("Current 1s CPU Utilization")
    sheet2 = xls.add_sheet("Current 10s CPU Utilization")
    sheet3 = xls.add_sheet("Total Average CPU Utilization")

    #delete influxdb measurement
    drop_measurement()

    sshtest = SSHTest(ip=ip_6700, port=port, username=username, password=password, command=comamnd)
    count = 0
    while True:
        sshtest.ssh_connect(count)
        count += 1
