#pragma once

// Region scope presets for the scope pages (Settings > Radio > Scope, and Region scope inside a chat or channel).
// A scope is the region name a flood is tagged with. Repeaters only forward a scoped flood when they are set up
// to carry that region, so a name that no repeater knows means the message does not travel. Check a name against
// https://regions.eastmesh.au/ before relying on it; anything not listed here can be typed in on the scope page.
//
// To change the list, edit it here: one name per line.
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
  "au-tas",              // Tasmania
};
static const int SCOPE_PRESET_COUNT = sizeof(SCOPE_PRESETS) / sizeof(SCOPE_PRESETS[0]);
