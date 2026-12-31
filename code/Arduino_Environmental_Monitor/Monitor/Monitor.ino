// Arduino Mega 2560 classroom prototype. Uncalibrated sensor indicators.
#include <Wire.h>
#include <LiquidCrystal_I2C.h>
#include <DHT.h>
#include <Servo.h>
#include <RTClib.h>
#include <SPI.h>
#include <SD.h>
#include <util/atomic.h>
#include "Logic.h"

DHT dht(22,DHT22);
LiquidCrystal_I2C lcd(0x27,16,2);
RTC_DS1307 rtc;
Servo arm;
volatile bool pending=false;
bool clockOK=false, cardOK=false, first=true, moving=false;
uint32_t lastSample=0, lastDisplay=0, started=0, id=0;
uint8_t flags=0;
float temp=NAN, rh=NAN;
int mq2=0,mq7=0,dust=0;
bool page=false;
void gasEdge(){pending=true;}

void setup(){
  Serial.begin(9600);
  Serial3.begin(9600);
  pinMode(3,INPUT);
  pinMode(8,OUTPUT);
  digitalWrite(7,HIGH);
  pinMode(7,OUTPUT);
  arm.attach(6);
  arm.write(0);
  attachInterrupt(digitalPinToInterrupt(3),gasEdge,FALLING);
  Wire.begin();
  Wire.setWireTimeout(25000,true);
  lcd.init();
  lcd.backlight();
  dht.begin();
  clockOK=rtc.begin() && rtc.isrunning();
  cardOK=SD.begin(53);
  if(!cardOK) Serial.println(F("SD unavailable"));
}

void emit(Print &out, const char* stamp, uint32_t now){
  out.print(id);out.print(',');out.print(stamp);out.print(',');out.print(now);
  out.print(',');out.print(temp,1);out.print(',');out.print(rh,1);
  out.print(',');out.print(mq2);out.print(',');out.print(mq7);
  out.print(',');out.print(dust);out.print(',');out.println(flags);
}

void record(uint32_t now){
  char stamp[24]="NA";
  if(clockOK){
    DateTime dt=rtc.now();
    if(dt.isValid()){
      strcpy(stamp,"YYYY-MM-DDThh:mm:ss");
      dt.toString(stamp);
    } else clockOK=false;
  }
  ++id;
  emit(Serial,stamp,now);
  emit(Serial3,stamp,now);
  if(!cardOK) return;
  File log=SD.open("ENV.CSV",FILE_WRITE);
  if(log){
    if(log.size()==0) log.println(F("id,rtc,uptime_ms,temp_C,rh_pct,mq2_adc,mq7_adc,dust_adc,flags"));
    emit(log,stamp,now);
    log.flush();
    cardOK=!log.getWriteError();
    log.close();
  } else cardOK=false;
  if(!cardOK) Serial.println(F("SD write error"));
}

void displayPage(){
  lcd.clear();
  lcd.setCursor(0,0);
  if(flags){
    lcd.print(F("Flags:"));lcd.print(flags);
  } else if(page){
    lcd.print(F("MQ2:"));lcd.print(mq2);lcd.print(F(" M7:"));lcd.print(mq7);
  } else {
    lcd.print(F("T:"));lcd.print(temp,1);lcd.print(F(" H:"));lcd.print(rh,1);
  }
  lcd.setCursor(0,1);
  lcd.print(F("D:"));lcd.print(dust);
  if(!cardOK) lcd.print(F(" SD!"));
  if(!clockOK) lcd.print(F(" RTC!"));
}

void loop(){
  uint32_t now=millis();
  bool edge;
  ATOMIC_BLOCK(ATOMIC_RESTORESTATE){edge=pending;pending=false;}
  bool sample=first || due(now,lastSample,2200);
  if(sample){
    lastSample=now;
    rh=dht.readHumidity();temp=dht.readTemperature();
    mq2=analogRead(A0);mq7=analogRead(A1);
    digitalWrite(7,LOW);
    delayMicroseconds(280);
    dust=analogRead(A5);
    digitalWrite(7,HIGH);
  }
  uint8_t old=flags;
  // Retain short comparator pulses until the next sample.
  bool active=edge || digitalRead(3)==LOW || (!sample && (old&EDGE));
  flags=classify(temp,rh,mq2,mq7,dust,active);
  uint16_t period=intervalMs(flags);
  if(period && (!intervalMs(old) || flags!=old)){
    started=now; moving=true;
  }
  uint32_t elapsed=now-started;
  if(moving){
    if(elapsed>=3200){
      moving=false;arm.write(0);
    } else {
      int pos=elapsed<1350 ? elapsed/15 : (elapsed<1850 ? 90 : (3200-elapsed)/15);
      arm.write(pos);
    }
  }
  digitalWrite(8,period && (elapsed/period)%2==0 ? HIGH : LOW);
  if(sample || flags!=old || edge) record(now);
  if(first || flags!=old || due(now,lastDisplay,2000)){
    displayPage();lastDisplay=now;page=!page;
  }
  first=false;
}
