from tree_sitter import Language,Parser
import tree_sitter_java as java,math,zipfile,hashlib,json,csv,sys
from pathlib import Path
P=Parser(Language(java.language()))
def score(src):
 root=P.parse(src).root_node
 lines=set();vocab=set();n=0;g=1
 seq=[];stack=[root]
 while stack:
  t=stack.pop()
  if t.type in ['line_comment','block_comment']:continue
  if t.child_count and t.type not in ['string_literal','character_literal']:
   stack.extend(t.children);continue
  if t.end_byte<=t.start_byte:continue
  v=src[t.start_byte:t.end_byte]; seq.append(v); vocab.add(v); n+=1
  lines.update(range(t.start_point.row,t.end_point.row+1))
  if v in {b'if',b'for',b'while',b'case',b'catch',b'&&',b'||'} or (v==b'?' and t.parent.type=='ternary_expression'):g+=1
 l=len(lines);h=n*math.log2(max(1,len(vocab)))
 if not l or not h:return None
 return hashlib.sha256(b"\x00".join(seq)).hexdigest(),l,n,len(vocab),g,h,171-5.2*math.log(h)-.23*g-16.2*math.log(l),int(root.has_error)
def run():
 from collect import get
 seen={}
 with open('files.csv','w') as f:
  w=csv.writer(f);w.writerow('project version path digest token_hash loc tokens vocabulary complexity volume mi error'.split())
  for group in json.load(open('retrieval.json')):
   if len(group)!=5:continue
   for row in group:
    url=row['url'];p=Path('cache')/url.split('/')[-1]
    if hashlib.sha256(get(url,p)).hexdigest()!=row['sha256']:raise ValueError(url)
    with zipfile.ZipFile(p) as z:
     for item in z.infolist():
      name=item.filename
      if not name.endswith('.java') or name.split('/')[-1] in ['package-info.java','module-info.java']:continue
      src=z.read(item);key=hashlib.sha256(src).hexdigest()
      if key not in seen:seen[key]=score(src)
      if seen[key]:w.writerow([row['project'],row['version'],name,key,*seen[key]])
   print(group[0]['project'],len(seen),flush=True)
if __name__=='__main__':run()
