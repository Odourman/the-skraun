import mmap,struct,json,collections as C,sys,re
for i in (0,1):
 t={}; stack=C.Counter(); poll={}; starts=C.Counter(); writes=C.Counter(); seen=set(); gp=C.Counter()
 with open(f'boss-{i}.bus','rb') as f, mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as mm:
  for cy,tg,bp,arg in struct.iter_unpack('<QQQQ',mm):
   fr,op=tg>>32,tg&0xffffffff
   seen.add(fr)
   bank,pc=bp>>32,bp&0xffff
   addr,val=arg>>32,arg&255
   if op==2 and addr==0x296 and bank==3:
    t[fr,cy]=val;starts[fr]=cy; writes[val]+=1
   if op==1 and addr==0x284 and fr in starts and bank==3:
    st=starts[fr];init=t[fr,st]
    if cy-st<4000:poll.setdefault((fr,init),(cy-st,val,pc))
   if op==2 and 0x1e0<=addr<=0x1ff:stack[fr]=max(stack[fr],0x200-addr)
   if op==2 and addr==0x1b and bank==3:gp[pc,cy%76]+=1
 capped=C.defaultdict(list)
 for (f,l),p in poll.items():capped[l].append(p[0])
 print(json.dumps(dict(expert=i,frames=len(seen),max_stack_bytes=max(stack.values()),stack_hist=dict(C.Counter(stack.values())),timer_loads=dict(writes),first_poll_cycles={x:[min(a),max(a),len(a)] for x,a in capped.items()},grp0_top=[[*key,v] for key,v in gp.most_common(14)])))
