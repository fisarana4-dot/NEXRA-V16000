import requests
u='https://www.alibaba.com/trade/search?SearchText=phone+holder'
t=requests.get(u,headers={'User-Agent':'Mozilla/5.0'}).text
print(t.count('product-detail'))
