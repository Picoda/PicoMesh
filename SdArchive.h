#pragma once

// Optional SD card storage for the terminal UI (build with -D PICO_SD -D SD_CS=14 -D SD_MISO=16).
// The card shares the display's SPI0 bus. It holds:
//   - a message archive, one file per chat with fixed-size records, so history is not limited by RAM
//   - the chat cache (so it is not rewritten to the Pico's own flash)
// Settings and contacts stay in the Pico's flash. Without PICO_SD everything here is a no-op.

#include <stdint.h>
#include <stddef.h>

#define SD_REC_TEXT 120

struct SdRec {                       // one archived message
  uint32_t ts;
  uint8_t dir, state, hops, pad;
  char text[SD_REC_TEXT + 1];
};

class SdArchive {
public:
  bool ok = false;
#ifdef PICO_SD
  bool begin();                                              // mount the card and create /pico
  bool append(const char* key, const SdRec& r);              // add a record to a chat file
  int  count(const char* key);                               // records in a chat file
  bool read(const char* key, int n_newest, SdRec& out);      // 0 = newest record
  bool saveBlob(const void* data, size_t len);               // chat cache
  bool loadBlob(void* data, size_t len);
#else
  bool begin() { return false; }
  bool append(const char*, const SdRec&) { return false; }
  int  count(const char*) { return 0; }
  bool read(const char*, int, SdRec&) { return false; }
  bool saveBlob(const void*, size_t) { return false; }
  bool loadBlob(void*, size_t) { return false; }
#endif
};
