#coding:utf-8
"""
Author:Hou Yuling
Time:12/13/2022 1:17 PM
"""
import paramiko
import time
import re
import xlwt
from InfluxDB_memory import save_to_influxdb,drop_measurement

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
            with open("memory.txt",'w+') as f:
                f.write(ans)
                time.sleep(20)
                f.close()
            self.save_data(count)
        except Exception as e:
            print("send command failed!{}",e)
    def save_data(self,count):
        """
        save data to excel
        :param count:
        :return:
        """
        with open("memory.txt", 'r+') as fs:
            for line in fs.readlines():
                re_str = r'\d+\sKiB$'
                if "Total system memory:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    tol_data = "".join(res)
                    # print(tol_data)
                    sheet1.write(count, 0, tol_data)
                if "Free system memory:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    free_data = "".join(res)
                    # print(free_data)
                    sheet2.write(count, 0, free_data)
                if "Available system memory:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    ava_data = "".join(res)
                    # print(ava_data)
                    sheet3.write(count, 0, ava_data)
                if "All Available memory:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    all_data = "".join(res)
                    # print(all_data)
                    sheet4.write(count, 0, all_data)
            save_to_influxdb(int(tol_data[0:-3]), int(free_data[0:-3]), int(ava_data[0:-3]),int(all_data[0:-3]))
            xls.save("D:\ssh_memory_10700.xls")
            print("recode data success!")
            time.sleep(10)
    def ssh_close(self):
        try:
            self.ssh.close()
        except Exception as e:
            print("ssh close failed!{}",e)

if __name__=="__main__":

    #Parameters
    #ip="10.7.5.69"
    #port=22
    ip="10.7.5.168"
    port =22
    username="admin"
    password="sonicwall"
    comamnd="diag show memory\n"

    #create excel
    xls = xlwt.Workbook()
    sheet1 = xls.add_sheet("Total system memory")
    sheet2 = xls.add_sheet("Free system memory")
    sheet3 = xls.add_sheet("Available system memory")
    sheet4 = xls.add_sheet("All Available memory")

    # delete influxdb measurement
    drop_measurement()

    sshtest = SSHTest(ip=ip, port=port, username=username, password=password, command=comamnd)
    count=0
    while True:
        sshtest.ssh_connect(count)
        count+=1
