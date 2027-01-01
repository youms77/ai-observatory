import sys,re,html
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
t=re.sub(r'(?is)<(script|style|noscript|svg)\b.*?</\1>',' ',t)
t=re.sub(r'(?i)<(br|/p|/h\d|/li|/tr|/div)[^>]*>','\n',t)
t=html.unescape(re.sub(r'<[^>]+>',' ',t))
t='\n'.join(l for l in (re.sub(r'\s+',' ',x).strip() for x in t.split('\n')) if len(l)>1)
sys.stdout.reconfigure(encoding='utf-8'); a,b=int(sys.argv[2]),int(sys.argv[3]); print(len(t)); print(t[a:b])
