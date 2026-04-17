# -*- coding: utf-8 -*-
# @Time    : 2023/6/15 2:20
# @Author  : Yuling Hou
# @File    : HTTP Server.py
# @Software: PyCharm
import tornado.web
import os
import sys,random
from tornado.netutil import bind_sockets
from tornado import httpserver


class MainHandler(tornado.web.RequestHandler):
    def get(self,*args,**kwargs):
        # self.render("./index_http.html")
        self.write("Http/Https download and upload test")
        pass

class Download(tornado.web.RequestHandler):
    def get(self):
        download_dir = "./test files"
        files_list = os.listdir(download_dir)
        leng = len(files_list)
        index = random.randrange(leng)
        file_name = r'./test files/' + files_list[index]
        saved_name = file_name.split('/')[-1]
        buf_size = 4096
        self.set_header('Content-Type', 'application/octet-stream')
        self.set_header('Content-Disposition', 'attachment; filename=' + saved_name)
        with open(file_name, 'rb') as f:
            while True:
                data = f.read(buf_size)
                if not data:
                    break
                self.write(data)
        self.finish()

class Upload(tornado.web.RequestHandler):
    def post(self):
        if not os.path.exists('uploaded files'):
            os.mkdir('uploaded files')
        upload_path = os.path.join(os.path.dirname(__file__), 'uploaded files')
        try:
            file_metas = self.request.files['file']
            for meta in file_metas:
                filename = meta['filename']
                filepath = os.path.join(upload_path, filename)
                with open(filepath, 'wb') as up:
                    up.write(meta['body'])
                self.write("Finish file uploading!!!")
        except Exception as e:
            self.write("No files selected!!!")

if __name__ == '__main__':
    try:
        application = tornado.web.Application(
            [
                (r"/", MainHandler),
                (r"/download", Download),
                (r"/upload", Upload),
            ], debug=True
        )
        sockets = bind_sockets(port=9998)
        server = httpserver.HTTPServer(application, max_buffer_size=504857600)
        server.add_sockets(sockets)
        tornado.ioloop.IOLoop.current().start()
    except KeyboardInterrupt:
        print("\nBye Bye !!!!!!")
        sys.exit(0)
