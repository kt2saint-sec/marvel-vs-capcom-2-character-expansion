"""Only change confirmed damage bytes in the nine added character slots.
Compare same target standing at point blank, no tag, empty follow-up.
"""
from read_present import u32
from repair_ya import changes as ya
TUNING={
 '3B':{85:(19,16)},
 '3C':{107:(18,11),108:(18,11),120:(8,7),121:(8,7),122:(12,10)},
 '3D':{43:(18,16),44:(8,6)},
 '3F':{66:(13,11)},
 '40':{105:(10,6),106:(10,6),**{n:(2,3)for n in range(65,69)}},
 '41':{62:(4,7),63:(3,6),67:(3,5)},
 '43':{103:(34,25),108:(34,25),109:(4,3),110:(4,3),116:(5,4)},
 '44':{96:(70,55)}
}
def changes(files):
 out=ya(files)
 for k,table in TUNING.items():
  name=f'PL{k}_DAT.BIN'
  dat=bytearray(out.get(name,files[name]));base=u32(dat,32)
  for idx,(a,b) in table.items():
   off=base+28*idx
   assert dat[off]==a,(k,idx,dat[off],a)
   dat[off]=b
  out[name]=bytes(dat)
 return out
if __name__=='__main__':
 from read_present import files
 print(changes({'PL'+k+'_DAT.BIN':t[1] for k,t in files('roster-v10r20').items()}).keys())
