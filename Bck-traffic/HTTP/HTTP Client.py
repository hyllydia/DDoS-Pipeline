# -*- coding: utf-8 -*-
# @Time    : 2023/6/15 2:19
# @Author  : Yuling Hou
# @File    : HTTP Client.py
# @Software: PyCharm
import requests,sys,time,os,random,re

def get(http_url):
    """download a file from server"""
    headers = {
                  "Content-Type":"application/octet-stream",
    }
    try:
        req = requests.get(http_url,headers = headers)
        filename = req.headers.get("Content-Disposition").split(";")[-1].split("=")[-1]
        with open(file = filename,mode='wb') as f:
            f.write(req.content)
        return req.status_code
    except requests.exceptions.ConnectionError:
        print("Error,please check whether the http service is started!!! ")
        return 0

if __name__ == '__main__':
    try:
        flag = True
        http_serverIP = input("1.Please input HTTP server IP:").strip()
        re_result = re.match(r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$', http_serverIP)
        while flag:
            if re_result != None:
                print("------------------Http server is {}----------------------".format(re_result.group()))
                while True:
                    request_number = input("2.Please input file request time(s):").strip()
                    if (request_number.isdigit()):
                        print("Request number:{}".format(request_number))
                        break
                    else:
                        print("Input error,please input digit number!")
                action = input("3.Choose 'download----[1]' or 'upload----[2]':").strip()
                if action == "1":
                    # 1.download a file
                    url = "http://" + http_serverIP + ":" + str(9998) + "/download"
                    print(url)
                    for test_index in range(int(request_number)):
                        status_code = get(url)
                        if status_code != 200:
                            print("Download files failed!!!")
                            flag = False
                            break
                        else:
                            print("--------------Downloaded file {0} time(s),time:{1}---------------".format((test_index +1),\
                            time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())))
                elif action == "2":
                    # 2.upload a file
                    url = "http://" + http_serverIP + ":" + str(9998) + "/upload"
                    upload_dir = r"./uploaded files"
                    if not os.path.exists(upload_dir.split('/')[-1]):
                        os.mkdir(upload_dir.split('/')[-1])
                    files_list = os.listdir(upload_dir)
                    leng = len(files_list)
                    if leng == 0:
                        upload_dir_path = os.getcwd() + "\\" + upload_dir.split('/')[-1]
                        print("The folder {} is empty,please put files into it!".format(upload_dir_path))
                        flag = False
                    else:
                        for test_index in range(int(request_number)):
                            index = random.randrange(leng)
                            file_name = upload_dir + '/' + files_list[index]
                            with open(file_name, "rb") as file_object:
                                files = {'file': file_object}
                                status_code = 0
                                try:
                                    files = {'file': file_object}
                                    res = requests.post(url, files=files)
                                    status_code = res.status_code
                                except requests.exceptions.ConnectionError:
                                    print("Error,please check whether the http service is started!!! ")
                                    flag = False
                                    break
                                if status_code != 200:
                                    print("Upload files failed!!!")
                                else:
                                    print("--------------Uploaded file {0} time(s),time:{1}---------------".format((test_index +1),\
                                    time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())))
                else:
                    print("illegal input,you should input number 1 or 2!!!")
            else:
                print("IP address is illegal!!!")
                flag = False
    except KeyboardInterrupt:
        print("\nBye Bye !!!!!!")
        sys.exit(0)

