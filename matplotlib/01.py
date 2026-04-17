import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
matplotlib.use('TkAgg')


filepath = 'D:/7.0.1-7 GEN7 NSSP Performance Results.xlsx'
df = pd.read_excel(filepath, sheet_name='x86')
print(df)

#设置画布大小
plt.figure(figsize=(10,6))


test_name=df.columns[0]
version1=df.columns[1]
version2=df.columns[2]
x=df[test_name]
y1=df[version1]
print(y1)
y2=df[version2]

#设置柱子宽度
bar_width=0.5
#设置Y轴标签
plt.ylabel("Perforamnce Data")
plt.xlabel("Test Name")
#设置图标的标题
plt.title("NSsp15700 Performance Data")
#绘制柱状图
y1=[1,2,3,4,5]
plt.bar(x,y1,bar_width,color='c')
plt.show()
