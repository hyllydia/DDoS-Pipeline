#coding:utf-8
"""
Author:Hou Yuling
Time:11/14/2022 2:54 PM
"""
import pyperclip
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver import FirefoxOptions
import time
import logging
import subprocess
import requests
from requests.auth import HTTPBasicAuth
import json

host = '10.7.1.103'
port = '2008'
username = 'admin'
password = 'sonicwall'
ip = '10.7.5.48'
gateway = '10.7.5.1'

def register_fw_chrome(ip=ip, username=username, password=password):
    # solve 'chrome privacy error' 安全链接
    options = webdriver.ChromeOptions()
    options.add_argument('--ignore-ssl-errors=yes')
    options.add_argument('--ignore-certificate-errors')
    driver = webdriver.Chrome(chrome_options=options,executable_path="/usr/local/bin/chromedriver")
    # open browser
    url = "https://" + ip + '/'
    driver.get(url)
    time.sleep(1)
    elem_user = driver.find_element_by_xpath('//input[@name="username"]')
    elem_user.send_keys(username)
    elem_pwd = driver.find_element_by_xpath('//input[@type="password"]')
    elem_pwd.send_keys(password)
    driver.find_element_by_xpath("//div[contains(text(),'LOG IN')]").click()
    time.sleep(10)
    # 进入注册页面
    #driver.find_element_by_tag_name('button').click()
    driver.find_element_by_xpath("//button[contains(text(),'Register Device')]").click()
    time.sleep(5)
    register_user = driver.find_element_by_xpath('//input[@name="uname"]')
    register_user.send_keys('system_shanghai@163.com')
    register_pwd = driver.find_element_by_xpath('//input[@name="auth"]')
    register_pwd.send_keys('S0nicwall')
    driver.find_element_by_xpath('//button[contains(text(),"Register")]').click()
    time.sleep(8)
    driver.quit()

def register_fw_firefox(ip=ip, username=username, password=password):
    # solve 'chrome privacy error' 安全链接
    options = webdriver.FirefoxOptions()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument('--ignore-ssl-errors=yes')
    options.add_argument('--ignore-certificate-errors')
    driver = webdriver.Firefox(firefox_options=options,executable_path="/usr/local/bin/geckodriver")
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
    for x in list("admin"):
        elem_user.send_keys(x)
    #elem_user.clear()
    #elem_user.send_keys("admin")
    # pyperclip.copy('admin')
    # elem_user.send_keys(Keys.CONTROL,'v')
    #elem_user.send_keys("admin")
    elem_pwd = driver.find_element_by_name("password")
    for y in list("sonicwall"):
        elem_pwd.send_keys(y)
    # elem_pwd.clear()
    # elem_pwd.send_keys("sonicwall")
    # pyperclip.copy('sonicwall')
    # elem_pwd.send_keys(Keys.CONTROL, 'v')
    #elem_pwd.send_keys("sonicwall")
    time.sleep(3)
    driver.find_element_by_xpath("//div[contains(text(),'LOG IN')]").click()
    time.sleep(20)
    # 进入注册页面
    #driver.find_element_by_xpath("//button[contains(text(),'Register Device')]").click()
    print("**")
    driver.find_element_by_xpath("//button[contains(text(),'Register Device')]").click()
    #WebDriverWait(driver, 50).until(EC.element_to_be_clickable((By.XPATH, "//button[contains(text(),'Register Device')]"))).click()
    print("***")
    #driver.find_element_by_class_name("sw-btn sw-btn--light").click()
    time.sleep(20)
    register_user = driver.find_element_by_xpath('//input[@name="uname"]')
    for x in list("system_shanghai@163.com"):
        register_user.send_keys(x)
    #register_user.send_keys('system_shanghai@163.com')
    register_pwd = driver.find_element_by_xpath('//input[@name="auth"]')
    for y in list("S0nicwall"):
        register_pwd.send_keys(y)
    #register_pwd.send_keys('S0nicwall')
    driver.find_element_by_xpath('//button[contains(text(),"Register")]').click()
    time.sleep(8)
    driver.quit()

def api_login(ip=ip, username=username, password=password):
    url = 'https://' + ip + '/api/sonicos/auth'
    body = {'override': True}
    headers = {'Content-Type': 'application/json', 'Accept-Encoding': 'application/json'}
    try:
        r = requests.post(url, auth=HTTPBasicAuth(username, password), data=json.dumps(body), headers=headers,verify=False)
        msg_res = r.json()['status']['info'][0]['message']
        if (r.status_code == 200):
            print("Login successful.")
            logging.info("login response msg:{}".format(msg_res))
        else:
            logging.error("login error msg:{}".format(msg_res))
        r.raise_for_status()
    except requests.exceptions.RequestException as e:
        print("- LoginERROR - Web service exception, msg = {}".format(e))

if __name__=="__main__":
    register_fw_firefox()
    #register_fw_chrome()
    api_login()