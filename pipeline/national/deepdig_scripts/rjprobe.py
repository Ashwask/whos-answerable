from fx import *
import re,sys
t=get('https://jaipur.rajasthan.gov.in/main-es2015.64437ecbfbf298005868.js',sub='rj').text
for k in sys.argv[1:]:
  for m in re.finditer(re.escape(k),t):
    print('=====',k); print(t[max(0,m.start()-700):m.start()+500])
