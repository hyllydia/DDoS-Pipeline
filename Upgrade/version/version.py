import sys
import time

import requests
import logging
import json
import os
import re
from requests.auth import HTTPDigestAuth
import csv
import xlrd
import xlwt
import telnetlib
from telnetlogin import upload

prev_time_stamp = "1664227894"
prev_time_date = "2022-01-02 05:31:34"


class Version():

    def __init__(self):
        self.tel_session = upload()

    def read_csv_file(self, filename):
        csv_dict = csv.DictReader(open(filename))
        return csv_dict

    def xls_to_csv(self, filename, wsheet):
        wb = xlrd.open_workbook(filename)
        sh = wb.sheet_by_name(wsheet)
        curr_dir = os.getcwd()
        csvfile = curr_dir + '\\tmp.csv'
        a = open(csvfile, 'w')
        wr = csv.writer(a, quoting=csv.QUOTE_ALL)
        for rownum in range(sh.nrows):
            content_list = sh.row_values(rownum)
            wr.writerow(content_list)
        a.close()

    def read_xls_file(self, filename, worksheet):
        self.xls_to_csv(filename, worksheet)
        curr_dir = os.getcwd()
        cf = curr_dir + '\\tmp.csv'
        xls_data = self.read_csv_file(cf)
        return xls_data

    def get_ipstr(self, location, type):
        filename = location + '\\topology.xlsx'
        data = self.read_xls_file(filename, type)
        type_list = list(data)
        ipstr = type_list[0]["HOST_IP"]
        return ipstr

    def get_consoleInfo(self, type):
        filename = os.getcwd() + '\\topology.xlsx'
        data = self.read_xls_file(filename, type)
        type_list = list(data)
        console_server = type_list[0]["CONSOLE_SERVER"]
        console_port = int(float(type_list[0]["CONSOLE_TELNETPORT"]))
        gateway = type_list[0]['GATEWAY']
        return console_server, console_port, gateway

    def do_telnet(self, host, port):
        self.tel_session.telnet_login(host, port)

    def conf_mgmt(self, ip, gateway):
        self.tel_session.config_MGMT(ip, gateway)

    def get_gen7_new_version_dir(self, type):
        path = "//10.103.202.40/FIRMWARE/GEN7/"
        lists = os.listdir(path)
        lists.sort(key=lambda x: os.path.getmtime(path + "\\" + x))
        filter_gen7_list = []
        for data in lists:
            if re.match("7.0.1-\d{4}-R\d{4}$", data) != None:
                filter_gen7_list.append(data)
        # new_version_dir = filter_gen7_list[-2]
        filter_gen7_list.reverse()
        print(filter_gen7_list)
        for version_dir in filter_gen7_list:
            fw_type = os.listdir(path + "/" + version_dir)
            if type in fw_type or type.lower() in fw_type:
                break
        file_path = self.get_match_filename_gen7_smoke(version_dir, type)
        print(file_path)
        with open(type + "-version.txt", 'w') as f:
            f.write(version_dir + "\n" + file_path)
        return version_dir

    def get_x86_new_version_dir(self, type):
        path = "//10.103.202.40/FIRMWARE/GEN7/NSa_X86/"
        lists = os.listdir(path)
        lists.sort(key=lambda x: os.path.getmtime(path + "\\" + x))
        filter_gen7_list = []
        for data in lists:
            if re.match("SONICOSX-7.0.1-\d-SPRINT-\d{2}-D\d{4}-R\d{4}$", data) != None:
                filter_gen7_list.append(data)
        # new_version_dir = filter_gen7_list[-2]
        filter_gen7_list.reverse()
        print(filter_gen7_list)

        r_version = filter_gen7_list[0]
        # for version_dir in filter_gen7_list:
        #     fw_type = os.listdir(path + "/" + version_dir)
        #     if type in fw_type:
        #         break
        # file_path = self.get_match_filename_gen7_smoke(version_dir, type)
        # print(file_path)
        # with open("version.txt", 'w') as f:
        #     f.write(version_dir + "\n" + file_path)
        # return version_dir

    def get_match_filename_gen7_smoke(self, path, pattern):
        path = path.upper()
        path1 = "//10.103.202.40/FIRMWARE/GEN7/"
        list = os.listdir(path1)
        list.sort()
        pattern = pattern.upper()
        if "TZ" in pattern:  # TZ series,TZ-470 or TZ470
            if "-" in pattern:
                pattern = pattern.split('-')[0] + pattern.split('-')[1]
        # else:
        #     pattern = 'NSA' + pattern

        for item in list:
            if path in item:
                filename1 = item + '/' + pattern + '/' + 'SonicOSX'
                print(filename1)
                break
        path2 = path1 + filename1
        list1 = os.listdir(path2)
        for filename in list1:
            if ".sig" in filename:
                filename2 = filename
                break
        download_path = path2 + '/' + filename2
        return download_path

    def get_match_filename_x86(self, version_name, model_name):
        version_name = version_name.upper()
        path = "//10.190.202.40/FIRMWARE/GEN7/NSa_X86/"
        file_list = os.listdir(path)
        file_list.sort()
        for item in file_list:
            if version_name in item:
                path1 = path + version_name + "/"
                list1 = os.listdir(path1)
                break
        for line in list1:
            if 'Release' in line:
                folder_name = line
                path2 = path1 + folder_name + "/"
                list2 = os.listdir(path2)
                break
        for folder1 in list2:
            if model_name.split('-')[0].lower() in folder1.lower():
                folder_name2 = folder1
                path3 = path2 + folder_name2 + "/"
                break
        path4 = path3 + "SonicOSX" + "/"
        list3 = os.listdir(path4)

        for filename in list3:
            if ".sig" in filename:
                version_file_name = filename
                break
        download_path = path4 + version_file_name
        return download_path

    def api_login(self, ipstr):
        url = 'https://' + ipstr + '/api/sonicos/auth'
        body = {'override': True}
        headers = {'Content-Type': 'application/json', 'Accept-Encoding': 'application/json'}
        # if "NSA" or "NSSP" in type:
        #     password = "sonicwall"
        # else:
        #     password ="password"
        try:
            r = requests.post(url, auth=HTTPDigestAuth('admin', 'password'), data=json.dumps(body), headers=headers,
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

    def get_version_by_api(self, ipstr):
        url = 'https://' + ipstr + '/api/sonicos/version'
        headers = {'Content-Type': 'application/json'}
        try:
            r = requests.get(url, headers=headers, verify=False)
            if (r.status_code == 200):
                print("Get version successfully")
                version = r.json().get("firmware_version")
                return version
            else:
                msg_r = r.json()['status']['info'][0]['message']
                logging.error("-get error message: {}".format(msg_r))
            r.raise_for_status()
        except requests.exceptions.RequestException as e:
            print("- GetERROR - Web service exception, msg = {}".format(e))

    def is_version_same(self, type):
        type = type.upper()
        ipstr = self.get_ipstr("C:/Program Files (x86)/Jenkins/jobs/gen7_Smoke_Test/workspace", type)
        console_server, console_port, gateway = self.get_consoleInfo(type)
        if ("-" in type and "TZ" in type):
            temp_list = type.split("-")
            # type = "".join(temp_list)
            type = temp_list[0] + temp_list[1]
        self.do_telnet(console_server, console_port)
        self.conf_mgmt(ipstr, gateway)
        self.api_login(ipstr)

        current_fw_version = self.get_version_by_api(ipstr)
        print(current_fw_version + "*********")
        compare_current_version = current_fw_version.split(" ")[1]
        ##The type parameter is in tz-470 format and needs to be converted to TZ470 on the FTP server
        # if ("-" in type and "TZ" in type):
        #     temp_list = type.split("-")
        #     # type = "".join(temp_list)
        #     type = temp_list[0] + temp_list[1]
        # elif ("-" in type):
        #     type_list = type.split("-")
        #     type = "NSA" + type_list[0]
        server_version = self.get_gen7_new_version_dir(type)
        compare_server_version = server_version.split("-R")[0]
        print(compare_server_version, compare_current_version)
        if compare_current_version == compare_server_version:
            # jenkins
            res = "1"
        else:
            res = "0"
        with open(type + "-version.txt", 'a') as f:
            f.write("\n" + res)

    def list_for_match_version(self):
        path = "//10.103.202.40/FIRMWARE/GEN7/"
        lists = os.listdir(path)
        lists.sort(key=lambda x: os.path.getmtime(path + "\\" + x))
        print(lists)
        filter_gen7_list = []
        for data in lists:
            if re.match("7.0.1-\d{4}-R\d{4}$", data) != None:
                filter_gen7_list.append(data)
        # new_version_dir = filter_gen7_list[-2]
        filter_gen7_list.reverse()
        print(filter_gen7_list)
        return filter_gen7_list

    def get_arm_version_dir(self, match_version_list):
        path = "//10.103.202.40/FIRMWARE/GEN7/"
        type_list = ["NSA4700", "NSA5700", "NSA6700", "NSSP10700", "NSSP11700", "NSSP13700"]
        for version_dir in match_version_list:
            fw_type_list = os.listdir(path + version_dir)
            if set(type_list) <= set(fw_type_list):
                break
        print(version_dir)
        with open("version.txt", 'w') as f:
            f.write(version_dir + "\n")
        return version_dir

    def compare_prev_current_version_time(self):
        os.chdir("C://Program Files (x86)/Jenkins/jobs/x86_performance_pipeline/workspace")
        path = "//10.103.202.40/FIRMWARE/GEN7/"
        filter_version_list = self.list_for_match_version()
        new_time_stamp = os.path.getmtime(path + "/" + filter_version_list[0])
        timeArray = time.localtime(new_time_stamp)
        new_time_str = time.strftime("%Y-%m-%d %H:%M:%S", timeArray)
        print(new_time_str)
        print("********"+os.getcwd())
        with open("versiontime.txt", 'r') as f:
            data_list = f.readlines()
            prev_time_stamp = data_list[0].strip()
            prev_time_str = data_list[1]
            print(prev_time_stamp)
            print(prev_time_str)
        arm_version_dir = self.get_arm_version_dir(filter_version_list)
        if (float(prev_time_stamp) < new_time_stamp):
            print("new version is coming,write the new version time stamp " + new_time_str +
                  " into versiontime.txt instead of prev time stamp " + prev_time_str)
            with open("versiontime.txt", 'w') as f:
                f.write(str(new_time_stamp) + "\n")
                f.write(new_time_str)
            res = "1"
        else:
            res = "0"
        with open("version.txt", 'w') as f:
            f.write(arm_version_dir + "\n" + res)
        if res == "1":
            self.trigger_remote_build()

    def trigger_remote_build(self):
        url = "http://10.7.100.21:8081/job/x86_performance_pipeline/buildWithParameters"
        paras = {"token": "123"}
        res = requests.get(url=url, params=paras, auth=('admin', '114b746fa07a2bc4e2fdbd5674716c6851'))
        print("url:", res.request.url)
        print("response:", res.text)


if __name__ == '__main__':
    obj = Version()
    # sys.argv.pop(0)
    # for model in sys.argv:
    #     obj.is_version_same(model)
    # obj.is_version_same(sys.argv[1])
    obj.compare_prev_current_version_time()
    # obj.trigger_remote_build()
