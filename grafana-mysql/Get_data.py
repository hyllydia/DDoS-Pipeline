#coding:utf-8
"""
Author:Hou Yuling
Time:2/14/2022 3:41 PM
"""
import pymysql
import openpyxl
import xlrd
import xlwt
import os


#connect mysql
# database_name='15k_performance'
# version="version_"+"701_8_5100_R1234"
# connect_db=pymysql.connect(
#     host='10.7.13.201',   #MySQL server IP
#     user='root',          #MySQL username
#     password='123456',    #MySQL password
#     port=3306,            #MySQL port
#     db=database_name,     #Database name
# )
#
# cur=connect_db.cursor()


#Getdata from excel
filepath='D:/7.0.1-7 GEN7 NSSP Performance Results.xlsx'
#wkb=xlrd.open_workbook(filepath)
wkb=openpyxl.load_workbook(filepath)

sheet=wkb['x86']
print(sheet.dimensions)
data=tuple(sheet)

# test_name=data[1][0].value
# version1=data[1][1].value
# version2=data[1][2].value
# print('test_name=',test_name)
# print('verison1=',version1)

_max_row=sheet.max_row
_max_col=sheet.max_column
print(_max_row)
print(_max_col)

row_i=1
row_data=[]
for col_j in range(3):
    data1=data[row_i][col_j].value
    row_data.append(data1)
    
test_name=row_data[0]
print('test_name=', test_name)
version1=row_data[1]
print('verison1=', version1)
version2=row_data[2]
print('verison2=',version2)





# rows_number=sheet.max_row
# print(rows_number)
# test_name=sheet.cell(1,1).value
# print(test_name,type(test_name))

# print(rows_number)
# cap=[]
# for i in range(rows_number):
#     x=sheet.row_values(i)
#     cap.append(x)
# print(cap)
# rows=[]
# for row_data in sheet[1:2]:
#     for cell in row_data:
#         #print(cell.value,end='')
#         test_name=cell.value
#         print(test_name)
    # version_701_8_5083_R1080=row_data[1]
    # version=row_data[2]
    # print(test_name,version_701_8_5083_R1080,version)


#     cur.excute("insert into 15k(test_name,version_701_8_5083_R1080,version) value('data[0]','data[1]','data[2]')")
# connect_db.commit()
# connect_db.close()
# print("数据成功存入数据库")


