import requests
from bs4 import BeautifulSoup as B
r=requests.get('https://www.alibaba.com/trade/search?SearchText=phone+holder',headers={'User-Agent':'Mozilla/5.0'})
s=B(r.text,'html.parser')
for a in s.select('a[href*=product-detail]')[:15]: print(a['href'])
