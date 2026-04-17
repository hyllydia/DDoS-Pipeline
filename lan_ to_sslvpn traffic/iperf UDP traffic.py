# -*- coding: utf-8 -*-
# @Time    : 2023/10/7 1:30
# @Author  : Yuling Hou
# @File    : iperf UDP traffic.py
# @Software: PyCharm

""""
思路：
1、ssh 到10.7.3.34/35/36/37/38, 执行cmd_client
2、ssh 到 10.7.3.27/28/30/31/32, 执行cmd_server
"""
import time
import datetime
import paramiko
import threading
class IperfUDPTraffic:
    def __init__(self,ip,port,username,password):
        self.ip = ip
        self.port = port
        self.username = username
        self. password = password

        self.ssh = paramiko.SSHClient()
        self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy)
        self.ssh_connect()

    def ssh_connect(self):
        try:
            self.ssh.connect(hostname=self.ip, port=self.port,username=self.username,password=password,
                             look_for_keys=False,allow_agent=False)
            print("*** "+self.ip+" ssh connect successfully! "+"***")
        except Exception as e:
            print("ssh connect error:{}", e)
    def ssh_exec_command(self,cmd):
        content = self.ssh.invoke_shell()
        content.send(cmd)
        time.sleep(5)
        output = content.recv(65535)
        ans = output.decode(encoding="utf-8", errors="strict")
        print("*** "+self.ip +" content: *** ")
        print(ans)
        time.sleep(30)

    def ssh_close(self):
        try:
            self.ssh.close()
        except Exception as e:
            print("ssh close error{}",e)

def server_cmd(server_ip,i,traffic_port):
        cmd_server = "iperf3 -V -s -p " + str(traffic_port+i) + " & \n"
        test_server = IperfUDPTraffic(ip=server_ip, port=22, username=username, password=password)
        test_server.ssh_exec_command(cmd_server)
        time.sleep(36000)

def client_cmd(client_ip,i,traffic_port):
    cmd_client = "iperf3 -u -c 172.25.100." + str(i + 1) + " -b 2000M -t 18000 -V -p " + str(traffic_port+i) + " & \n"
    test_client = IperfUDPTraffic(ip=client_ip, port=22, username=username, password=password)
    test_client.ssh_exec_command(cmd_client)
    time.sleep(36000)



if __name__ == '__main__':
    #一对一打UDP traffic
    ClientIP_pool = ["10.7.3.34","10.7.3.35","10.7.3.36","10.7.3.40","10.7.3.38"]
    ServerIP_pool = ["10.7.3.27","10.7.3.28","10.7.3.30","10.7.3.31","10.7.3.32"]
    traffic_port = 3395
    username = "root"
    password = "sonicwall"
    start_time = datetime.datetime.now()
    print("start time: ",start_time)
    for i in range(5):
        print("**** "+str(i+1) +": traffic: *** ")
        print("client: "+ClientIP_pool[i]+" -----to----- ""server: "+ServerIP_pool[i] )
        t1 = threading.Thread(target=server_cmd, args=(ServerIP_pool[i],i,traffic_port))
        t1.start()
        time.sleep(20)
        t2 = threading.Thread(target=client_cmd,args=(ClientIP_pool[i],i,traffic_port))
        t2.start()

    end_time = datetime.datetime.now()
    print("end time: ",end_time)
    print(end_time-start_time)













