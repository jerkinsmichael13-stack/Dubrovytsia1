import sys
from lxml import etree
NS={'svg':'http://www.w3.org/2000/svg','ink':'http://www.inkscape.org/namespaces/inkscape'}
def load(p):
    t=etree.parse(p); r=t.getroot(); d={}
    for e in r.iter():
        if not isinstance(e.tag,str): continue
        i=e.get('id')
        if not i: continue
        lay=None
        for a in e.iterancestors():
            if a.get('{%s}groupmode'%NS['ink'])=='layer': lay=a.get('{%s}label'%NS['ink']); break
        d[i]=(etree.QName(e).localname,lay,dict((k,v) for k,v in e.attrib.items()),(e.text or '').strip())
    return d
A=load(sys.argv[1]); B=load(sys.argv[2])
skip={'id','{http://www.inkscape.org/namespaces/inkscape}label'}
add=[i for i in B if i not in A]; rem=[i for i in A if i not in B]
print('added',len(add)); 
for i in add: print('  +',i,B[i][0],B[i][1],{k.split('}')[-1]:v[:80] for k,v in B[i][2].items() if k!='d'}, ('d len %d'%len(B[i][2].get('d',''))), B[i][3][:60])
print('removed',len(rem))
for i in rem: print('  -',i,A[i][0],A[i][1],A[i][2].get('{http://www.inkscape.org/namespaces/inkscape}label',''))
ch=0
for i in A:
    if i in B and i not in ('svg1496',):
        a=A[i];b=B[i]
        diffs=[]
        if a[1]!=b[1]: diffs.append(('layer',a[1],b[1]))
        for k in set(a[2])|set(b[2]):
            if k.split('}')[-1] in ('id',): continue
            if a[2].get(k)!=b[2].get(k): diffs.append((k.split('}')[-1],(a[2].get(k) or '')[:60],(b[2].get(k) or '')[:60]))
        if a[3]!=b[3]: diffs.append(('text',a[3][:40],b[3][:40]))
        if diffs:
            ch+=1; print('  ~',i,a[0],a[1],diffs[:4])
print('changed',ch)
