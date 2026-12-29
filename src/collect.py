import re,urllib.request,concurrent.futures as cf,pathlib,hashlib,zipfile,json,time,datetime
D=pathlib.Path('cache'); D.mkdir(exist_ok=True)
projects='lang3 collections4 compress csv dbcp2 pool2 math3 text imaging configuration2 jexl3 vfs2 bcel fileupload2-core rng-core numbers-core geometry-core statistics-descriptive weaver-processor digester3 jcs3-core parent-placeholder codec io cli beanutils logging net validator daemon fileupload exec email jxpath chain discovery dbutils modeler transaction scxml graph commons-placeholder'.split()
projects=[x for x in projects if 'placeholder' not in x and x!='graph']
def get(u,path):
 if path.exists():return path.read_bytes()
 for i in range(3):
  try:
   r=urllib.request.urlopen(u,timeout=24)
   b=r.read()
   path.write_bytes(b);return b
  except Exception as e:
   if getattr(e,"code",0)==404:break
   time.sleep(i+1)
 return b''
def project(x):
 name=re.sub(r'\d+$','',x.split('-')[0])
 artifact='commons-'+x
 if x=='bcel':artifact='bcel'
 if x=='weaver-processor':artifact='commons-weaver-processor'
 group=artifact if projects.index(x)>=projects.index('codec') and x!='exec' else 'org/apache/commons'
 root='https://repo.maven.apache.org/maven2/'+group+'/'+artifact+'/'
 gh='https://api.github.com/repos/apache/commons-'+name
 data=get(gh,D/(x+'.json'))
 a=json.loads(data or b'{}')
 s=get(root,D/(x+'.html')).decode()
 vs=sorted((date,v) for v,date in re.findall(r'href="(\d+(?:\.\d+)+)/"[^\n]*?</a>\s+(\d{4}-\d\d-\d\d)',s) if date<='2026-11-30' and int(v.split('.')[0])<100)
 rows=[]
 for dt,v in reversed(vs):
  if len(rows)==5:break
  f=artifact+'-'+v+'-sources.jar'; url=root+v+'/'+f
  b=get(url,D/f)
  if b and zipfile.is_zipfile(D/f):
   rows.append(dict(project=name,date=dt,version=v,url=url,sha256=hashlib.sha256(b).hexdigest(),repo=gh,stars=a.get('stargazers_count'),forks=a.get('forks_count'),created=a.get('created_at'),updated=a.get('updated_at')))
 print(x,len(rows),a.get('stargazers_count'),flush=True)
 return rows
if __name__=='__main__':
 with cf.ThreadPoolExecutor(8) as pool:
  results=list(pool.map(project,projects))
 json.dump(results,open('retrieval.json','w'),indent=1)
