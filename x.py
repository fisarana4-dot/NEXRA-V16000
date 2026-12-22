import sys,os
from openpyxl import Workbook,load_workbook
c,f,s=map(float,sys.argv[1:4])
n='rice.xlsx'
if os.path.exists(n): wb=load_workbook(n)
else: wb=Workbook(); wb.active.append(['Alibaba','Freight','Selling','Profit'])
ws=wb.active
ws.append([c,f,s,s-c-f])
wb.save(n)
print('Saved. Profit:',s-c-f)
