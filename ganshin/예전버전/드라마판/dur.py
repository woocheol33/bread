import re,sys,collections
for f in sys.argv[1:] or ['ep1.txt','ep2.txt','ep3.txt','ep4.txt']:
    L=[];act=0.0;sc=0;gs=set();cur=0
    for l in open(f):
        l=l.strip()
        if not l or l[0]=='@' or re.match(r'(장소|소리|웃음[^ ]*( [^:]*)?):',l): continue
        if l.startswith('## '): sc+=1;cur=sc; continue
        if l[0]=='#': t=l[2:]; continue
        if l[0]=='[': act+=max(1.0,min(6.5,len(l)*.047)); continue
        m=re.match(r'(.*?)\s*<(.*)>$',l); s=''
        if m: l,s=m[1],m[2]
        k=next((k for k in ('복사기 1','복사기 2','복사기 3','아기 프린터','냉장고 불','미래 계획표','미래 상자','배고픈 안경','월요일 안경','사랑 안경') if l.startswith(k+' ')),None); w,x=(k,l[len(k)+1:]) if k else l.split(' ',1)
        L.append((w,x,s)); 
        if w in('간신','주인'): gs.add(cur)
    T=sum(max(.95,len([c for c in x if c.isalnum()])*.125+.5) for _,x,_ in L)+act; c=collections.Counter(a for a,_,_ in L)
    print(t,'| 대사',len(L),'장면',sc,'| 약',f'{int(T//60)}:{int(T%60):02d}','| 30자 넘는 대사',sum(len(x)>32 for _,x,_ in L),'| 간신 대사',round(100*(c['간신']+c['주인'])/len(L)),'%',dict(c.most_common(5)))
