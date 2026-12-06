#include "SdArchive.h"

#ifdef PICO_SD
#include <Arduino.h>
#include <SPI.h>
#include <SD.h>

bool SdArchive::begin() {
  ok = SD.begin(SD_CS, SPI);               // SPI0, shared with the display (different chip select)
  if (ok && !SD.exists("/pico")) SD.mkdir("/pico");
  return ok;
}

static void chatPath(char* out, size_t n, const char* key) { snprintf(out, n, "/pico/%s.bin", key); }

bool SdArchive::append(const char* key, const SdRec& r) {
  if (!ok) return false;
  char p[48];
  chatPath(p, sizeof(p), key);
  File f = SD.open(p, "a");
  if (!f) return false;
  size_t w = f.write((const uint8_t*) &r, sizeof(r));
  f.close();
  return w == sizeof(r);
}

int SdArchive::count(const char* key) {
  if (!ok) return 0;
  char p[48];
  chatPath(p, sizeof(p), key);
  if (!SD.exists(p)) return 0;
  File f = SD.open(p, "r");
  if (!f) return 0;
  int n = (int) (f.size() / sizeof(SdRec));
  f.close();
  return n;
}

bool SdArchive::read(const char* key, int n_newest, SdRec& out) {
  if (!ok || n_newest < 0) return false;
  char p[48];
  chatPath(p, sizeof(p), key);
  if (!SD.exists(p)) return false;
  File f = SD.open(p, "r");
  if (!f) return false;
  int n = (int) (f.size() / sizeof(SdRec));
  bool good = false;
  if (n_newest < n) {
    f.seek((uint32_t) (n - 1 - n_newest) * sizeof(SdRec));
    good = f.read((uint8_t*) &out, sizeof(out)) == (int) sizeof(out);
  }
  f.close();
  return good;
}

bool SdArchive::saveBlob(const void* data, size_t len) {
  if (!ok) return false;
  File f = SD.open("/pico/ui_msgs.bin", "w");
  if (!f) return false;
  size_t w = f.write((const uint8_t*) data, len);
  f.close();
  return w == len;
}

bool SdArchive::loadBlob(void* data, size_t len) {
  if (!ok || !SD.exists("/pico/ui_msgs.bin")) return false;
  File f = SD.open("/pico/ui_msgs.bin", "r");
  if (!f) return false;
  bool good = (f.size() == len) && f.read((uint8_t*) data, len) == (int) len;
  f.close();
  return good;
}
#endif
