#pragma once
#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <array>
namespace HealthObserver {
inline unsigned frame=0, pc=0, bank=0;
inline bool fixtureEnabled=false, fixtureFired=false, fixtureRedirect=false;
inline unsigned fixturePhase=0, fixtureDelay=0, fixtureRanger=0, fixtureRangerPC=0, fixtureExitPC=0;
inline uint64_t previous=0;
inline unsigned previousIndex=0;
inline bool havePrevious=false;
inline std::array<uint64_t,16384> counts{}, cycles{};
inline FILE* trace=nullptr;
inline unsigned minPush=0x200;
inline bool enabled=false;
inline void record(unsigned type,uint64_t tick,unsigned address,unsigned value) {
 if(!enabled) return;
 if(trace && (type==5 || (type==2 && (address&0xff)==0x8a) || (type==1 || type==2) && ((address&0x1fff)>=0x280 && (address&0x1fff)<=0x297) || (type==3 && ((address&63)<=1 || ((address&63)>=0x15 && (address&63)<=0x1a))))) {
  uint64_t record[4]={tick,(uint64_t(frame)<<32)|type,(uint64_t(bank)<<32)|pc,(uint64_t(address)<<32)|value};
  std::fwrite(record,sizeof(record),1,trace);
 }
 if(type==2 && (address&0xff00)==0x100 && (address&0x80))
   if(address<minPush) minPush=address;
}
inline void instruction(uint64_t tick,unsigned p,unsigned b,unsigned sp) {
 if(!enabled) return;
 if(havePrevious && tick>=previous) cycles[previousIndex]+=tick-previous;
 pc=p;bank=b;previous=tick;previousIndex=(b&3)*4096+(p&4095);havePrevious=true;
 counts[previousIndex]++;
 record(0,tick,p,sp);
}
}
