#include "Monitor/Logic.h"
#include <cassert>
#include <cstdio>
int main(){
  assert(classify(27.5,50,200,200,327,false)==0);
  assert(classify(27.6,50,200,200,327,false)==HOT);
  assert(classify(27.5,51,200,200,327,false)==HUMID);
  assert(classify(25,40,0,0,328,false)==DUST);
  assert(classify(NAN,40,201,0,0,false)==(DHT_FAULT|MQ2));
  assert(classify(22,101,0,0,0,false)==DHT_FAULT);
  for(unsigned f=0;f<64;f++){
    assert(classify(f&HOT?28:20,f&HUMID?60:40,f&MQ2?201:0,
                  f&MQ7?201:0,f&DUST?328:0,f&EDGE)==f);
    assert((intervalMs(f)>0)==(f!=0));
  }
  assert(intervalMs(MQ7|HUMID)==100);
  assert(intervalMs(HOT|HUMID)==25);
  assert(due(10,UINT32_MAX-9,20));
  assert(!due(9,UINT32_MAX-9,20));
  puts("PASS: 64 flag combinations, thresholds, missing data, priority and timer rollover");
}
