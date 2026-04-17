# -*- coding: utf-8 -*-
# @Time    : 2023/10/8 1:00
# @Author  : Yuling Hou
# @File    : iperf_server.py
# @Software: PyCharm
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
import paramiko
from multiprocessing import Pool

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

def server_cmd(ip):
    test_server = IperfUDPTraffic(ip=ip, port=22, username=username, password=password)
    test_server.ssh_exec_command(cmd_server)

def client_cmd():
    pass


def iperf_cmd():
    while True:
        test_server = IperfUDPTraffic(ip=ServerIP_pool[i], port=22, username=username, password=password)
        test_server.ssh_exec_command(cmd_server)
        time.sleep(10)
        cmd_client = "iperf3 -u -c 172.25.100." + str(i + 1) + " -b 2000M -t 18000 -V -p " + str(traffic_port) + " & \n"
        #test_client = IperfUDPTraffic(ip=ClientIP_pool[i], port=22, username=username, password=password)
        #test_client.ssh_exec_command(cmd_client)


if __name__ == '__main__':
    #一对一打UDP traffic
    #ClientIP_pool = ["10.7.3.34","10.7.3.35"]
    ServerIP_pool = ["10.7.3.27","10.7.3.28","10.7.3.30","10.7.3.31","10.7.3.32"]
    traffic_port = 3395
    username = "root"
    password = "sonicwall"
    cmd_server = "iperf3 -V -s -p " + str(traffic_port) + " & \n"
    for i in range(5):
        #print("**** "+str(i+1) +": traffic: *** ")
        print("server: "+ServerIP_pool[i] + " iperf server open" )
        p = Pool(len(ServerIP_pool))
        for item in ServerIP_pool:
            p.apply_async(server_cmd,args=(item,))
        p.close()
        p.join()
        # t = threading.Thread(target=server_cmd())
        # t.start()
        # t1 = threading.Thread(target=iperf_cmd())
        # t1.start()
        # time.sleep(5)
        # t2 = threading.Thread(target=client_cmd())
        # t2.start()
        #traffic_port +=1












