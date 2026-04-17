#coding:utf-8
"""
Author:Hou Yuling
Time:2/14/2022 3:41 PM
"""
import pymysql
import pandas as pd
import re

class DataProcess:
    def __init__(self,host,username,password,port,database):
        self.con=pymysql.connect(
            host=host,
            user=username,
            password=password,
            port=port,
            database=database,
            charset='utf8'
        )
        self.cur=self.con.cursor()
        self.database=database
        self.sql_cases=[]

    def __del__(self):
        self.cur.close()
        self.con.close()

    def createTb(self,table,df,casenum):
        sql_createTb = """
            create table `%s`.`%s`(
            id int(4) primary key,
            Version_Name varchar(40) not null
            )"""%(self.database,table)
        self.cur.execute(sql_createTb)

        #column0--test names(include 20 cases)
        test_name = df.columns[0]
        test_list = df[test_name].tolist()
        # 20个指标
        try:
            for i in range(casenum):
                #正则匹配出来字符串和数字， 然后用"_"连接， 符合mysql的语法
                test_re = r'\w+'
                test_str = re.findall(test_re, test_list[i])
                test_item = "_".join(test_str)
                #print(test_item)
                #这里有个问题有两个case字段too long无法add， 这个时候进行字符串切片？？
                if "Application" in test_item:
                    print(len(test_item))
                    test_item = test_item[0:41]
                elif i == 6:
                    print(len(test_item))
                    test_item = test_item[0:60]

                self.sql_cases.append(test_item)
                sql_add = f"alter table `{table}` add %s varchar(255)" % (test_item)
                self.cur.execute(sql_add)
        except Exception as e:
            print(e)

    def write2db(self,table,df,casenum):

        """
        一共三列， 第0列是test_name, 第一列是版本R1080， 第二列是版本R1234
        """
        res=[]
        for i in range(1,3):
            value = []
            version=df.columns[i]
            #print(version)
            data=df[version].tolist()
            #print(data[0:20])
            data=['0' if x=='nan' else x for x in data]
            value.append(i)
            value.append(version)
            value=value+data[0:casenum]
            value_res=tuple(value)
            res.append(value_res)
        print(res)
        """
        这里的value后面的%s自己手写需要改进一下啊!!!
        """
        sql_insert=f"INSERT INTO `{table}` VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"
        try:
            self.cur.executemany(sql_insert,res)
            self.con.commit()
            print(f"update table {table} succeed!")
        except Exception as e:
            self.con.rollback()
            print(e)
            print(f"update table {table} failed!")


if __name__=="__main__":
    #paramaters
    host='10.7.13.201'
    username='root'
    password='123456'
    port=3306

    database = '15k_performance'
    table = '15k'

    """
    casenum:现在有17个case的数据需要记录
    """
    casenum=17
    filepath = 'D:/7.0.1-7 GEN7 NSSP Performance Results.xlsx'
    df = pd.read_excel(filepath, sheet_name='x86')

    db=DataProcess(host=host,username=username,password=password,port=port,database=database)

    db.createTb(table,df,casenum)
    db.write2db(table,df,casenum)



