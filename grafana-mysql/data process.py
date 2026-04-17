

import pymysql
class data_process():
   def __init__(self,database):
      self.db = pymysql.connect(host=host, user=user, password=password, database=database, port=8090, charset='utf8')
      self.cursor = self.db.cursor()
      self.database = database

   def __del__(self):
      self.cursor.close()
      self.db.close()

   def write2db(self,table,data):
      if not data:
         print(f"skip to write to table {table} as the parameter data is NULL!")
         return
      if table == 'failed_records':
         sql = f"INSERT INTO `{table}` (`case_name`,`date_commit`) VALUES (%s,%s)"
      else:
         sql = f"INSERT INTO `{table}` (`run`,`pass`,`fail`,`duration`,`date_commit`) VALUES (%s,%s,%s,%s,%s)"
      try:
         self.cursor.executemany(sql, data)
         self.db.commit()
         print(f"update table {table} succeed!")
      except Exception as e:
         self.db.rollback()
         print(e)
         print(f"update table {table} failed!")
