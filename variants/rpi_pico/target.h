#pragma once

#define RADIOLIB_STATIC_ONLY 1
#include <RadioLib.h>
#include <helpers/radiolib/RadioLibWrappers.h>
#include <PicoBoard.h>
#include <helpers/radiolib/CustomSX1262Wrapper.h>
#include <helpers/AutoDiscoverRTCClock.h>
#include <helpers/SensorManager.h>

#ifdef PICO_TERM_UI
  #include <TermDisplay.h>
  extern TermDisplay display;
  #include <UITask.h>        // the terminal UI, found through -I examples/companion_radio/ui-term
  extern UITask ui_task;     // upstream's main.cpp expects the variant to provide it
#endif

extern PicoBoard board;
extern WRAPPER_CLASS radio_driver;
extern AutoDiscoverRTCClock rtc_clock;
extern SensorManager sensors;

bool radio_init();
mesh::LocalIdentity radio_new_identity();
