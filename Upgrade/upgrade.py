#coding:utf-8
"""
Author:Hou Yuling
Time:10/18/2022 1:59 PM
"""
import os
import sys
import re
import json
import time
import logging
import argparse
import requests
import datetime
from telnetlogin import upload
from requests.auth import HTTPBasicAuth
from requests_toolbelt.multipart.encoder import MultipartEncoder
from selenium import webdriver
import subprocess
from urllib3.exceptions import InsecureRequestWarning
from urllib3 import disable_warnings
disable_warnings(InsecureRequestWarning)

class UpdateVersion:
    def __init__(self):
        self.tel_session=upload()

    def do_telnet(self, host, port,username,password):
        self.tel_session.telnet_login(host,port,username,password)

    def do_telnet_fd(self, host, port, username, password):
        self.tel_session.telnet_login_fd(host, port, username, password)

    def conf_mgmt(self,ip,gateway):
        self.tel_session.config_MGMT(ip,gateway)

    def enable_basic_auth(self):
        self.tel_session.enable_basic_authentication()

    def upload_firmware_01(self, ip, filename, filepath, host, port, gateway,username,password):
        url = 'https://' + ip + '/api/sonicos/import/firmware'
        print(url)
        with open(filepath, 'rb') as f_:
            m = MultipartEncoder(
                fields={
                    'firmware': (filename, f_, 'application/octet-stream')
                }
            )
            try:
                r = requests.post(
                    url,
                    headers={'Content-Type': m.content_type},
                    data=m,
                    timeout=None,
                    verify=False
                )
                #print(m.content_type)
                msg = r.json()['status']['info'][0]['message']
                logging.info("--upload file message:{}".format(msg))
                if 'Firmware already exist' in msg:
                    print('Firmware already exist, no need to download version!')
                    self.api_login(ip,username,password)
                elif 'uploaded successfully' in msg:
                    print('Download version succesfully!')
                    #一般情况下只升级版本就可以了
                    self.api_login(ip,username,password)

                    #有时候升级版本后会factory default 重新配置盒子然后再导入版本
                    self.boot_uploaded_fd(ip)
                    self.do_telnet_fd(host, port,username,password)
                    self.conf_mgmt(ip, gateway)
                    self.enable_basic_auth()
                    self.register_fw(ip,username,password)
                    self.api_login(ip, username, password)
                    print("============import exp files============")
                    re_str2=r'[0-9]'
                    res_name=re.findall(re_str2,type)
                    #print(''.join(res_name))
                    cmd1='find -name "*{}*"'.format(''.join(res_name))
                    exp_filename=subprocess.Popen(cmd1,shell=True,stdout=subprocess.PIPE)
                    exp_filename=exp_filename.stdout.read().decode()[2:].strip('\n')
                    #exp_filename_2=exp_filename_1.decode()[2:]
                    #print(exp_filename_2)
                    #print(type(exp_filename_2))
                    #exp_filename_res=exp_filename_2.strip('\n')

                    print("exp_filename:"+exp_filename)
                    #print(type(exp_filename))
                    #print(exp_filename.stdout.read())

                    exp_filepath='/home/sonicwall/workspace/Upgrade/src/Upgrade/'+exp_filename
                    print("exp_filepath:"+exp_filepath)
                    self.import_expfiles(ip,exp_filename,exp_filepath)
                    self.import_exp_confirm(ip)
            except requests.exceptions.RequestException as e:
                logging.error(e)


    def import_expfiles(self,ip,exp_filename,exp_filepath):
        url = 'https://' + ip + '/api/sonicos/import/exp'
        # files = {'importFile': (filename, open(filepath,'rb',),'application/octet-stream')}
        m = MultipartEncoder(
            fields={
                'importFile': (exp_filename, open(exp_filepath, 'rb'), 'application/octet-stream')
            }
        )
        try:
            r = requests.post(url, headers={'Content-Type': m.content_type}, data=m, verify=False)
            # r = requests.post(url,files=files,verify=False)
            #print(m.content_type)
            # print(r.text)
            if (r.status_code == 200):
                print('import original exp file successfully!')
            else:
                msg_r = r.json()['status']['info'][0]['message']
                t = datetime.datetime.now()
                logging.error('{}-API_URL{}'.format(t, url))
                logging.error("-import error message:{}".format(msg_r))
        except requests.exceptions.RequestException as e:
            print("-GetERROR - Web service exception,msg={}".format(e))

    def import_exp_confirm(self, ip):
        url = "https://" + ip + '/api/sonicos/confirm-import'
        headers = {'Content-Type': 'application/json', 'Accept-Encoding': 'application/json'}
        try:
            r = requests.post(url, headers=headers, verify=False)
            if (r.status_code == 200):
                print('confirm import successfully!')
            else:
                msg_r = r.json()['status']['info'][0]['message']
                t = datetime.datetime.now()
                logging.error('{}-API_URL{}'.format(t, url))
                logging.error("-import error message:{}".format(msg_r))
        except requests.exceptions.RequestException as e:
            print("-GetERROR - Web service exception,msg={}".format(e))

    def api_login(self,ip,username,password):
        url = 'https://' + ip + '/api/sonicos/auth'
        body = {'override': True}
        headers = {'Content-Type': 'application/json', 'Accept-Encoding': 'application/json'}
        try:
            r = requests.post(url, auth=HTTPBasicAuth(username, password), data=json.dumps(body), headers=headers,
                              verify=False)
            msg_res = r.json()['status']['info'][0]['message']
            if (r.status_code == 200):
                print("Login successful.")
                logging.info("login response msg:{}".format(msg_res))
            else:
                logging.error("login error msg:{}".format(msg_res))
            r.raise_for_status()
        except requests.exceptions.RequestException as e:
            print("- LoginERROR - Web service exception, msg = {}".format(e))

    def boot_uploaded_fd(self,ip):
        url = 'https://' + ip + '/api/sonicos/boot/uploaded/factory-default'
        print(url)
        headers = {'Content-Type': 'application/json'}
        print('boot uploaded factory-default')
        try:
            print('before post')
            print(datetime.datetime.now())
            r = requests.post(url, headers=headers, verify=False, timeout=(10, 700))
            time.sleep(700)
            print('after post')
            # msg_res = r.json()['status']['info'][0]['message']
            # if (r.status_code==200):
            #     print('success!')
            #     logging.info('response message:{}'.format(msg_res))
            # else:
            #     logging.error('response message:{}'.format(msg_res))
            r.raise_for_status()
            print(r.text)
        except requests.exceptions.RequestException as e:
            print('error,msg={}'.format(e))
        print(datetime.datetime.now())

    def boot_uploaded_current(self,ip):
        url = 'https://' + ip + '/api/sonicos/boot/uploaded'
        print(url)
        headers = {'Content-Type': 'application/json'}
        print('boot uploaded current-configuration')
        try:
            print('before post')
            print(datetime.datetime.now())
            r = requests.post(url, headers=headers, verify=False, timeout=(10, 700))
            print('after post')
            # msg_res = r.json()['status']['info'][0]['message']
            # if (r.status_code==200):
            #     print('success!')
            #     logging.info('response message:{}'.format(msg_res))
            # else:
            #     logging.error('response message:{}'.format(msg_res))
            r.raise_for_status()
            print(r.text)
        except requests.exceptions.RequestException as e:
            print('error,msg={}'.format(e))
        print(datetime.datetime.now())

    def register_fw(self,ip, username, password):
        # solve 'chrome privacy error' 安全链接
        options = webdriver.FirefoxOptions()
        options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument('--ignore-ssl-errors=yes')
        options.add_argument('--ignore-certificate-errors')
        driver = webdriver.Firefox(firefox_options=options, executable_path="/usr/local/bin/geckodriver")
        # 切换成sonicwall用户， 然后打开Firefox
        # cmd1 = "su sonicwall"
        # subprocess.Popen(cmd1, shell=True)
        # time.sleep(2)
        # cmd2 = "export DISPLAY=:0.0"
        # subprocess.Popen(cmd2, shell=True)
        # time.sleep(5)
        # open browser
        url = "https://" + ip + '/'
        driver.get(url)
        time.sleep(5)
        elem_user = driver.find_element_by_name("username")
        for x in list(username):
            elem_user.send_keys(x)
        # elem_user.clear()
        # elem_user.send_keys("admin")
        # pyperclip.copy('admin')
        # elem_user.send_keys(Keys.CONTROL,'v')
        # elem_user.send_keys("admin")
        elem_pwd = driver.find_element_by_name("password")
        for y in list(password):
            elem_pwd.send_keys(y)
        # elem_pwd.clear()
        # elem_pwd.send_keys("sonicwall")
        # pyperclip.copy('sonicwall')
        # elem_pwd.send_keys(Keys.CONTROL, 'v')
        # elem_pwd.send_keys("sonicwall")
        time.sleep(3)
        driver.find_element_by_xpath("//div[contains(text(),'LOG IN')]").click()
        time.sleep(20)
        # 进入注册页面
        # driver.find_element_by_xpath("//button[contains(text(),'Register Device')]").click()
        print("**")
        driver.find_element_by_xpath("//button[contains(text(),'Register Device')]").click()
        # WebDriverWait(driver, 50).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Register Device')]"))).click()
        print("***")
        # driver.find_element_by_class_name("sw-btn sw-btn--light").click()
        time.sleep(20)
        register_user = driver.find_element_by_xpath('//input[@name="uname"]')
        for x in list("system_shanghai@163.com"):
            register_user.send_keys(x)
        # register_user.send_keys('system_shanghai@163.com')
        register_pwd = driver.find_element_by_xpath('//input[@name="auth"]')
        for y in list("S0nicwall"):
            register_pwd.send_keys(y)
        # register_pwd.send_keys('S0nicwall')
        driver.find_element_by_xpath('//button[contains(text(),"Register")]').click()
        time.sleep(8)
        driver.quit()

if __name__=="__main__":
    test=UpdateVersion()
    parser=argparse.ArgumentParser(description='python3 upgrade.py --firewall-type NSa4700/NSa5700/NSa6700/NSsp10700/NSsp11700')
    parser.add_argument('--firewall-type', type=str, required=True, help='specify firewall type')
    args = parser.parse_args()
    type=args.firewall_type
    Flag=os.environ[type]
    print("============parameters============")
    if Flag:
        version = os.environ[type + "_Version"]
        print("version:"+version)
        username = os.environ[type + "_Username"]
        print("username:"+username)
        password = os.environ[type + "_Password"]
        print("password:"+password)
        # 根据version去提取文件路径
        re_str1 = r'7\.0\.1\-\d{4}\-.\d{4}'
        res_version = re.findall(re_str1, version)[0]
        # 先要smb访问10.103.202.40，然后把文件复制到本地/home/sonicwall/versions
        filename = version
        filepath = "/run/user/1000/gvfs/smb-share:server=10.103.202.40,share=firmware/GEN7"
        filepath = filepath + '/' + '7.0.1/'+res_version + '/' + type.upper() + '/SonicOSX/'+version
        #filepath="/home/sonicwall/versions/"+version
        print("version_pwd:"+filepath)
        # 读取文件中firewall的信息
        with open('firewall_info.txt', 'r') as f:
            for line in f.readlines():
                if type in line:
                    line = line.strip("\n")
                    ip = line.split(":")[2]
                    gateway = line.split(":")[3]
                    console_host = line.split(":")[4]
                    console_port = line.split(":")[5]
                    print("firewall_ip:"+ip)
                    print("firewall_gateway:"+gateway)
                    print("console_host:"+console_host)
                    print("console_port:"+console_port)
                    # 配置盒子X1管理口， 配置basic_authentication
                    print("============configure firewall============")
                    test.do_telnet(console_host, console_port, username, password)
                    test.conf_mgmt(ip, gateway)
                    test.enable_basic_auth()
                    #download latest version and upload
                    print("============download version============")

                    test.api_login(ip,username,password)
                    #test.upload_firmware(ip, filename, filepath, console_host, console_port, gateway, username,password)
                    #需要factory default 然后重新配置盒子， 注册盒子， 然后再导入配置
                    test.upload_firmware_01(ip, filename, filepath, console_host, console_port, gateway, username,password)
                    print("============configure firewall============")
                    """
                    先要去判断盒子是否需要去load新版本， 版本一直的不需要upload， 不一致的情况下需要去upload所需版本
                    """


                    #获取exp filename,filepath, 导入exp文件
                    # print("============import exp files============")
                    # re_str2=r'[0-9]'
                    # res_name=re.findall(re_str2,type)
                    # #print(''.join(res_name))
                    # cmd1='find -name "*{}*"'.format(''.join(res_name))
                    # exp_filename=subprocess.Popen(cmd1,shell=True,stdout=subprocess.PIPE)
                    # exp_filename=exp_filename.stdout.read().decode()[2:].strip('\n')
                    # #exp_filename_2=exp_filename_1.decode()[2:]
                    # #print(exp_filename_2)
                    # #print(type(exp_filename_2))
                    # #exp_filename_res=exp_filename_2.strip('\n')
                    #
                    # print("exp_filename:"+exp_filename)
                    # #print(type(exp_filename))
                    # #print(exp_filename.stdout.read())
                    #
                    # exp_filepath='/home/sonicwall/workspace/Upgrade/src/Upgrade/'+exp_filename
                    # print("exp_filepath:"+exp_filepath)
                    # test.import_expfiles(ip,exp_filename,exp_filepath)
                    # test.import_exp_confirm(ip)



