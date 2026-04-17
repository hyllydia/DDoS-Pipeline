# -*- coding: utf-8 -*-
# @Time    : 2023/10/12 23:08
# @Author  : Yuling Hou
# @File    : ssh_connect_HA.py
# @Software: PyCharm
import paramiko
import time
class SSHConnect:
    def __init__(self,ip, port, username, password):
        """
        初始化ssh对象
        :param ip: Firewall IP
        :param port: ssh 端口默认22
        :param username: login username
        :param password: login password
        """
        self.ip=ip
        self.port= port
        self.username=username
        self.password=password
        self.ssh=paramiko.SSHClient()
        self.ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy)
        self.ssh_connect()

    def ssh_connect(self):
        try:
            self.ssh.connect(hostname=self.ip, port=self.port, username=self.username, password=self.password,
                             look_for_keys=False, allow_agent=False)
            print("*** " + self.ip + ":ssh connect successfully! ***")
            #ssh 成功之后， 执行命令
            #self.ssh_exec_cmd(cmd)
        except Exception as e:
            print("ssh connect error:{}", e)
    def ssh_exec_cmd(self,cmd):
        content = self.ssh.invoke_shell()
        content.send(cmd)
        time.sleep(3)
        output = content.recv(65535)
        ans = output.decode(encoding="utf-8", errors="strict")
        print(ans)
        #stdin,stdout, stderr= self.ssh.exec_command(cmd)
        # exit_status = content.channel.recv_exit_status()
        # print("Exit status:{}".format(exit_status))
        #time.sleep(10)
        time.sleep(18000)
        #self.ssh_close()
    def ssh_close(self):
        try:
            self.ssh.close()
        except Exception as e:
            print("ssh close failed!{}", e)


if __name__ == '__main__':
    test = SSHConnect("10.7.5.155",22,"admin","sonicwall")
    #cmd1 = "sudo kill -9 $(lsof -i:3395 -t) \n"
    #cmd1 = "ps aux |grep 'iperf3' \n"
    #cmd2 = "iperf3 -s -V -p 3390 \n"
    cmd4= 'diag show mu \n'
    test.ssh_exec_cmd(cmd4)
    time.sleep(10)
    #test.ssh_exec_cmd(cmd1)
