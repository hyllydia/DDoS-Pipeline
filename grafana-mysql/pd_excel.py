import pandas as pd

filepath='D:/7.0.1-7 GEN7 NSSP Performance Results.xlsx'
df=pd.read_excel(filepath,sheet_name='x86')
print(df.columns[2])
version1=df.columns[2]
# print(version1)
print(df[version1])
#print(df)
#get data from excel
# df_col=df.values.tolist()
# data=[]

# for column_name,item in df.iteritems():
#     print(column_name)
    #print("***")
    #print(item)
