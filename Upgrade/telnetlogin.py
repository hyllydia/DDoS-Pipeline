#coding:utf-8
import telnetlib
import logging
import time
import datetime
logging.getLogger().setLevel(logging.INFO)

class upload:
    def __init__(self,):
        self.tn = telnetlib.Telnet()

    def telnet_login(self,host,port,username,password):
        # self.tn.open(host, port, timeout=5)
        # command = self.tn.read_some()
        # print(command)
        try:
            self.tn.open(host, port, timeout=5)
            self.tn.read_until(b'login:', timeout=2)
            self.tn.write('root'.encode('ascii') + b'\n')
            self.tn.read_until(b'Password:', timeout=2)
            self.tn.write(('123456').encode('ascii') + b'\n')
            self.tn.write(b'\n')
            self.tn.read_until(b'User:', timeout=3)
            self.tn.write(b'\n')
            command = self.tn.read_some()
            logging.info(command)

            if "User:" in command.decode():
                self.tn.write(b'\n')
                self.tn.write((username).encode('ascii') + b'\n')
                self.tn.read_until(b'Password:', timeout=2)
                self.tn.write((password).encode('ascii') + b'\n')
                self.tn.write(b'\n')
                self.tn.read_until(b'>', timeout=2)
            self.tn.write(('config').encode('ascii') + b'\n')
            time.sleep(1)
            command = self.tn.read_very_eager()
            if '#' in command.decode():
                print('Enter config mode successfully!')
            elif "[no]:" in command.decode():
                self.tn.write(('yes').encode('ascii') + b'\n')
                self.tn.read_until(b'#',timeout=0.5)
                print('Enter config mode successfully!')
        except Exception as e:
            logging.error('telnet failed！')
            print('error:{}'.format(e))

    def telnet_login_fd(self,host,port,username,password):
        # self.tn.open(host, port, timeout=5)
        # command = self.tn.read_some()
        # print(command)
        try:
            self.tn.open(host, port, timeout=5)
            self.tn.read_until(b'login:', timeout=2)
            self.tn.write('root'.encode('ascii') + b'\n')
            self.tn.read_until(b'Password:', timeout=2)
            self.tn.write(('123456').encode('ascii') + b'\n')
            self.tn.write(b'\n')
            self.tn.read_until(b'User:', timeout=3)
            self.tn.write(b'\n')
            command = self.tn.read_some()
            logging.info(command)

            if "User:" in command.decode():
                self.tn.write(b'\n')
                self.tn.write((username).encode('ascii') + b'\n')
                self.tn.read_until(b'Password:', timeout=2)
                self.tn.write(("password").encode('ascii') + b'\n')
                #change password
                self.tn.read_until(b'):', timeout=2)
                self.tn.write(("password").encode('ascii') + b'\n')
                self.tn.read_until(b'):', timeout=2)
                self.tn.write((password).encode('ascii') + b'\n')
                self.tn.read_until(b'password:', timeout=2)
                self.tn.write((password).encode('ascii') + b'\n')

                self.tn.write(b'\n')
                self.tn.read_until(b'>', timeout=2)
            self.tn.write(('config').encode('ascii') + b'\n')
            time.sleep(1)
            command = self.tn.read_very_eager()
            if '#' in command.decode():
                print('Enter config mode successfully!')
            elif "[no]:" in command.decode():
                self.tn.write(('yes').encode('ascii') + b'\n')
                self.tn.read_until(b'#',timeout=0.5)
                print('Enter config mode successfully!')
        except Exception as e:
            logging.error('telnet failed！')
            print('error:{}'.format(e))

    def config_MGMT(self,ip,gateway):
        print('config mgmt port:')
        self.tn.write(b'\r')
        self.tn.write(('interface X1').encode('ascii')+ b'\r')
        self.tn.write(('ip-assignment WAN static').encode('ascii') + b'\r')
        self.tn.write(('ip {} netmask 255.255.255.0'.format(ip)).encode('ascii') + b'\r')
        self.tn.write(('gateway {}'.format(gateway)).encode('ascii') + b'\r')
        self.tn.write(('dns primary 10.190.202.200').encode('ascii') + b'\r')
        self.tn.write(('exit').encode('ascii') + b'\r')
        self.tn.write(('management https').encode('ascii') + b'\r')
        self.tn.write(('management ping').encode('ascii') + b'\r')
        self.tn.write(('management ssh').encode('ascii') + b'\r')
        self.tn.write(('commit').encode('ascii') + b'\r')
        self.tn.write(('exit').encode('ascii') + b'\r')

    def download_sw(self, username, password, ip, version):
        try:
            logging.info('software downloading,please wait...')
            self.tn.write(b'\r')
            self.tn.write('import firmware ftp ftp://{}:{}@{}//{}'.format(username, password, ip, version)+'\r')
            self.tn.read_until('uploaded successfully', timeout=200)
            self.tn.write('\r')
            command = self.tn.read_very_eager()
            if '#' in command:
                print('download software successfully!')
            else:
                print('download software failed!')
        except Exception as e:
            logging.error('{}'.format(e))

    def uploaded_factory_default(self):
        try:
            self.tn.write('\r')
            self.tn.write('boot uploaded factory-default' + '\r')
            self.tn.read_until('[cancel]:', timeout=3)
            self.tn.write('yes' + '\r')
            logging.info('software upgrading,please wait...')
            print(datetime.datetime.now())
            self.tn.read_until('User:', timeout=800)
            res = self.tn.read_very_eager()
            self.tn.write('\r')
            if 'User:' in res:
                logging.info('software upgrading successfully!')
                print(datetime.datetime.now())
            else:
                print('time out!')
        except Exception as e:
            logging.error('{}'.format(e))

    def enable_basic_authentication(self):
        print('enable basic authentication:')
        self.tn.write(b'\r')
        self.tn.write(('administration').encode('ascii')+ b'\r')
        self.tn.write(('sonicos-api').encode('ascii') + b'\r')
        self.tn.write(('basic').encode('ascii') + b'\r')
        self.tn.write(('commit').encode('ascii') + b'\r')
        self.tn.write(('end').encode('ascii') + b'\r')
        self.tn.write(('exit').encode('ascii') + b'\r')
        self.tn.write(('exit').encode('ascii') + b'\r')
        self.tn.write(b'\r')

    # def telnet_logout(self):
    #     self.tn.write('exit'+'\r')
    #     self.tn.read_until('>', timeout=2)
    #     self.tn.write('exit' + '\r')
    #     self.tn.close()

if __name__ =='__main__':
    a = upload()
    a.telnet_login(host='10.7.1.107',port=2021)
    #a.telnet_logout()
    #telnet_exit()
