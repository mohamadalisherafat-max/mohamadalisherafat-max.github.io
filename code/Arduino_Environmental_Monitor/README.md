# Arduino Mega environmental monitor and event logger

**Mohammad Ali Sherafat · Sapienza University of Rome · June 2025**  
Supervised by Prof. Marco Balsi

I built a prototype that gathers temperature, humidity, gas sensor signals and optical dust readings. An Arduino Mega 2560 displays measurements locally, sends them to an Android terminal via HC-05 Bluetooth and records timestamped events on an SD card. A buzzer and a servo demonstrate local responses to threshold crossings.

## Design decisions

The original lab included an external supply and a battery backup path with diode isolation and regulated voltage rails. The report describes testing the switch between sources. Source selection is handled by the circuit. The included firmware does not measure battery life or manage the regulators. The report also describes an ESP8266 and ThingSpeak experiment, which is outside this Bluetooth sketch.

A practical issue emerged during code review. The original loop could write an alert and then immediately label the same reading normal. The updated logger writes one status mask per record so a high temperature and a gas sensor event can be represented together. An unavailable SD card no longer stops local monitoring. Without a running clock, records retain uptime and use NA for the timestamp.

The interrupt handler captures a falling edge on the MQ-2 comparator. The main loop processes the event and checks whether the signal remains low. Display changes, buzzer patterns and servo movement use elapsed time. Sensor reads, serial writes and SD access can still delay the loop. Short edge events reuse the latest analog readings.

## Hardware map

| Component | Arduino Mega connection |
|---|---|
| DHT22 | D22 |
| MQ-2 | A0 and D3, active-low comparator |
| MQ-7 | A1, analog only |
| Optical dust sensor | A5 and D7 LED control |
| Servo and active buzzer | D6 and D8 respectively |
| HC-05 | Serial3, TX3 D14 and RX3 D15, 9600 baud |
| DS1307 and 16 × 2 LCD | I²C, LCD address 0x27 |
| SD card | SPI, chip select D53 |

## Reading the data

The monitor samples every 2.2 seconds and also logs comparator events. ENV.CSV records a session-local sequence number, RTC time, uptime in milliseconds, temperature, relative humidity, three raw ADC readings and a status mask. USB serial and Bluetooth use the same field order. The LCD shows the mask in decimal. Add the values for concurrent conditions.

| Value | Meaning |
|---:|---|
| 0 | No active flags |
| 1 | MQ-2 comparator input active or edge captured |
| 2 | MQ-2 reading above 200 counts |
| 4 | MQ-7 reading above 200 counts |
| 8 | Dust reading above 327 counts |
| 16 | Temperature above 27.5 °C |
| 32 | Relative humidity above 50% |
| 64 | Missing or invalid DHT reading |

These are demonstration thresholds. Gas and dust channels are uncalibrated electrical signals. This educational prototype is unsuitable for life-safety monitoring. Persistent alerts keep the buzzer pattern active. A sensor fault alone sets a diagnostic flag. After a storage or clock failure, restore the peripheral and restart to reinitialize it.

## Build and verification

The revised version compiled with Arduino CLI 1.2.2 and Arduino AVR Boards 1.8.8. Libraries used were LiquidCrystal I2C 1.1.2, DHT sensor library 1.4.7, Adafruit Unified Sensor 1.2.0, Servo 1.3.0, RTClib 2.1.4, Adafruit BusIO 1.17.4 and SD 1.3.0.

Run from the project root after installing the dependencies.

```sh
arduino-cli compile --fqbn arduino:avr:mega:cpu=atmega2560 Monitor
g++ -std=c++11 -Wall -Wextra test.cpp -o logic_test
./logic_test
```

The host tests exercise the decision logic, including all 64 alert combinations, fault handling, threshold boundaries and timer rollover. The original lab report documents hardware tests on the prototype. The revised firmware still needs bench verification of I/O, timing, power switching and storage failures.
