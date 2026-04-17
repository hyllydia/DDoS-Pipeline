#coding:utf-8
"""
Author:Hou Yuling
Time:2022/10/13
"""
import datetime
import time
import logging
import requests
from requests.auth import HTTPBasicAuth
from requests_toolbelt.multipart.encoder import MultipartEncoder
from selenium import webdriver

from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from telnetlogin import upload

class Update_version:
    def __init__(self,ip,version,username,password):
        self.ip=ip
        self.version=version
        self.username=username
        self.password=password
        self.tel_session = upload()



    def download_sw(self, username, password, ip, version):
        self.tel_session.download_sw(username, password, ip, version)

    def uploaded_fd(self):
        self.tel_session.uploaded_factory_default()

    # def do_telnet(self, host, port):
    #     self.tel_session.telnet_login(host, port)
    #
    # def conf_mgmt(self, ip, gateway):
    #     self.tel_session.config_MGMT(ip, gateway)
    #
    # def enable_basic_auth(self):
    #     self.tel_session.enable_basic_authentication()
    def register_fw(self, ipstr):
        # solve 'chrome privacy error' 安全链接
        options = webdriver.ChromeOptions()
        options.add_argument('--ignore-ssl-errors=yes')
        options.add_argument('--ignore-certificate-errors')
        driver = webdriver.Chrome(chrome_options=options)
        # open browser
        url = "https://" + ipstr + '/'
        driver.get(url)
        time.sleep(1)
        elem_user = driver.find_element_by_xpath('//input[@name="emailInput"]')
        elem_user.send_keys('admin')
        elem_pwd = driver.find_element_by_xpath('//input[@type="password"]')
        elem_pwd.send_keys('password')
        driver.find_element_by_xpath("//div[. = 'LOG IN']").click()
        time.sleep(8)
        # 进入注册页面
        driver.find_element_by_tag_name('button').click()
        time.sleep(3)
        register_user = driver.find_element_by_xpath('//input[@name="uname"]')
        register_user.send_keys('system_shanghai@163.com')
        register_pwd = driver.find_element_by_xpath('//input[@name="auth"]')
        register_pwd.send_keys('S0nicwall')
        driver.find_element_by_xpath('//button[contains(text(),"Register")]').click()
        time.sleep(8)
        driver.quit()

    def import_orig_exp(self, ipstr, filename, filepath):
        url = 'https://' + ipstr + '/api/sonicos/import/exp'
        # files = {'importFile': (filename, open(filepath,'rb',),'application/octet-stream')}
        m = MultipartEncoder(
            fields={
                'importFile': (filename, open(filepath, 'rb'), 'application/octet-stream')
            }
        )
        try:
            r = requests.post(url, headers={'Content-Type': m.content_type}, data=m, verify=False)
            # r = requests.post(url,files=files,verify=False)
            print(m.content_type)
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

    def import_exp_confirm(self, ipstr):
        url = "https://" + ipstr + '/api/sonicos/confirm-import'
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

    def upload_file(self, ipstr, filename, filepath, host, port, gateway):
        url = 'https://' + ipstr + '/api/sonicos/import/firmware'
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
                print(m.content_type)
                msg = r.json()['status']['info'][0]['message']
                logging.info("--upload file message:{}".format(msg))
                if 'Firmware already exist' in msg:
                    print('Firmware already exist, no need to download version!')
                    self.api_login(ipstr)
                    self.boot_current_fd(ipstr)
                    self.do_telnet(host, port)
                    self.conf_mgmt(ipstr, gateway)
                    self.enable_basic_auth()
                elif 'uploaded successfully' in msg:
                    print('Download version succesfully!')
                    self.api_login(ipstr)
                    self.boot_upload_fd(ipstr)
                    self.do_telnet(host, port)
                    self.conf_mgmt(ipstr, gateway)
                    self.enable_basic_auth()
            except requests.exceptions.RequestException as e:
                # logging.error('--upload file error message:{}'.format(msg))
                logging.error(e)



    def boot_current_fd(self, ipstr):
        url = 'https://' + ipstr + '/api/sonicos/boot/current/factory-default'
        print(url)
        headers = {'Content-Type': 'application/json'}
        print('boot current factory-default')
        try:
            r = requests.post(url, headers=headers, verify=False, timeout=(10, 700))
            r.raise_for_status()
            print(r.text)
            # time.sleep(300)
        except requests.exceptions.RequestException as e:
            logging.error(e)

    def boot_upload_fd(self, ipstr):
        url = 'https://' + ipstr + '/api/sonicos/boot/uploaded/factory-default'
        print(url)
        headers = {'Content-Type': 'application/json'}
        print('boot uploaded factory-default')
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



