#pragma once

// Community radio presets (frequency MHz, spreading factor, bandwidth kHz, coding rate 5..8).
// Values taken from the MeshCore-mishmesh preset table (burakcan/MeshCore-mishmesh, MIT licence).

struct RadioPreset {
  const char* name;
  float freq;
  uint8_t sf;
  float bw;
  uint8_t cr;
};

static const RadioPreset PRESETS[] = {
  { "Australia",               915.800f, 10, 250.0f, 5 },
  { "Australia Narrow",      916.575f,  7,  62.5f, 8 },
  { "Australia Mid",         915.075f,  9, 125.0f, 5 },
  { "Australia SA/WA",       923.125f,  8,  62.5f, 8 },
  { "Australia QLD",          923.125f,  8,  62.5f, 5 },
  { "Brazil",                  923.125f,  8,  62.5f, 8 },
  { "EU/UK Narrow",          869.618f,  8,  62.5f, 8 },
  { "Czech Narrow", 869.432f,  7,  62.5f, 5 },
  { "EU 433 Long Rng",  433.650f,  8,  62.5f, 8 },
  { "Netherlands",             869.618f,  7,  62.5f, 5 },
  { "New Zealand",             917.375f, 11, 250.0f, 5 },
  { "NZ Narrow",    917.375f,  7,  62.5f, 5 },
  { "Portugal 433",            433.375f,  9,  62.5f, 6 },
  { "Portugal 868",            869.618f,  7,  62.5f, 6 },
  { "Switzerland",             869.618f,  8,  62.5f, 8 },
  { "USA/Canada",              910.525f,  7,  62.5f, 5 },
  { "Vietnam Narrow",        920.250f,  8,  62.5f, 5 },
};
static const int PRESET_COUNT = sizeof(PRESETS) / sizeof(PRESETS[0]);

/*
static const char* const SCOPE_PRESETS[] = {
  "au",                  // Australia
  "au-vic",              // Victoria
  "au-vic-metro",
  "au-vic-hume",
  "au-vic-mansfield",
  "au-vic-bendigo",
  "au-vic-ballarat",
  "au-vic-geelong",
  "au-vic-casey",
  "au-vic-bright",
  "au-vic-wbool",
  "au-vic-ptfairy",
  "au-vic-gippsland",
  "au-act",              // Canberra / ACT
  "au-nsw",              // New South Wales
  "au-nsw-syd",          // Sydney
  "au-nsw-ntl",          // Newcastle / Hunter
  "au-nsw-wol",          // Wollongong / Illawarra
  "au-nsw-bhs",          // Bathurst
  "au-nsw-noa",          // Nowra / Shoalhaven
  "au-qld",              // Queensland
  "au-sa",               // South Australia
};
static const int SCOPE_PRESET_COUNT = sizeof(SCOPE_PRESETS) / sizeof(SCOPE_PRESETS[0]);
*/