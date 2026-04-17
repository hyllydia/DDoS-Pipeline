#coding:utf-8
"""
Author:Hou Yuling
Time:12/13/2022 1:54 PM
"""
import paramiko
import time
import re
import xlwt

ip="10.7.5.69"
port=22
username="admin"
password="sonicwall"
count = 0
#创建一个ssh对象
ssh = paramiko.SSHClient()

while True:
    try:
        #connect firewall
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy)
        ssh.connect(hostname=ip,port=port,username=username,password=password,look_for_keys=False,allow_agent=False)
        print("***"+str(count+1)+":ssh connect successfully!***")
        #send command and write data to txt file!
        command = ssh.invoke_shell()
        command.send("diag show memory\n")
        time.sleep(3)
        output = command.recv(65535)
        ans = output.decode(encoding="utf-8",errors="strict")
        with open("memory.txt",'w+') as f:
            f.write(ans)
            time.sleep(20)
            f.close()
        #create excel ,read data and save data:
        xls = xlwt.Workbook()
        sheet1 = xls.add_sheet("Total system memory")
        sheet2 = xls.add_sheet("Free system memory")
        sheet3 = xls.add_sheet("Available system memory")
        sheet4 = xls.add_sheet("All Available memory")
        with open("memory.txt",'r+') as fs:
            for line in fs.readlines():
                re_str=r'\d+\sKiB$'
                if "Total system memory:" in line:
                    print(line.strip())
                    res=re.findall(re_str,line.strip())
                    tol_data="".join(res)
                    #print(tol_data)
                    sheet1.write(count, 0, tol_data)
                if "Free system memory:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    free_data = "".join(res)
                    #print(free_data)
                    sheet2.write(count, 0, free_data)
                if "Available system memory:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    ava_data = "".join(res)
                    #print(ava_data)
                    sheet3.write(count, 0, ava_data)
                if "All Available memory:" in line:
                    print(line.strip())
                    res = re.findall(re_str, line.strip())
                    all_data = "".join(res)
                    #print(all_data)
                    sheet4.write(count, 0, all_data)
            xls.save("D:\ssh_memory_data.xls")
            print("recode data success!")
            time.sleep(10)
        ssh.close()
    except Exception as e:
        print("ssh error:{}",e)
        ssh.close()
    count += 1



