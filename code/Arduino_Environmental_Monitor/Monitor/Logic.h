#pragma once
#include <stdint.h>
#include <math.h>

enum Flags { EDGE=1, MQ2=2, MQ7=4, DUST=8, HOT=16, HUMID=32, DHT_FAULT=64 };
inline uint8_t classify(float t,float rh,int mq2,int mq7,int dust,bool digital) {
  uint8_t flags = digital ? EDGE : 0;
  if (mq2>200) flags |= MQ2;
  if (mq7>200) flags |= MQ7;
  // Original dust proxy >200 corresponds to sensor voltage >1.6 V.
  if (dust*5.0f/1024 > 1.6f) flags |= DUST;
  if (!isfinite(t) || !isfinite(rh) || rh<0 || rh>100) flags |= DHT_FAULT;
  else {
    if (t>27.5f) flags |= HOT;
    if (rh>50) flags |= HUMID;
  }
  return flags;
}
inline uint16_t intervalMs(uint8_t flags) {
  if (flags & (EDGE|MQ2|MQ7)) return 100;
  if (flags & DUST) return 50;
  if ((flags & (HOT|HUMID))==(HOT|HUMID)) return 25;
  if (flags & HOT) return 500;
  if (flags & HUMID) return 800;
  return 0;
}
inline bool due(uint32_t now,uint32_t last,uint32_t period) {
  return uint32_t(now-last)>=period;
}
