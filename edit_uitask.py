#!/usr/bin/env python3
# Applies the second round of UI changes to /tmp/T (see assemble.sh). Run: python3 edit_uitask.py
import pathlib, re, shutil, sys
#T = pathlib.Path("/tmp/T")
UI = pathlib.Path("PicoMesh/examples/companion_radio/ui-term/UITask.cpp")
#W = pathlib.Path("/mnt/user-data/outputs/work")
p = UI  ; s = p.read_text()
def rep(old, new, cnt=1):
    global s
    assert s.count(old) == cnt, ("count %d (want %d) for: %s" % (s.count(old), cnt, old[:90]))
    s = s.replace(old, new)

# ---------------------------------------------------------------- includes + simulator guard
'''
s, n = re.subn(r'#include "UITask.h"\n.*?extern StdRNG fast_rng;[^\n]*\n', '''#include "UITask.h"
 #ifdef UI_SIM
  #include "sim/sim_env.h"            // desktop simulator: mock mesh, clock, storage and display
#else
#include <target.h>
#include <LittleFS.h>
#include <helpers/ArduinoHelpers.h>
#include <helpers/ui/MomentaryButton.h>
# extern DataStore store;       // defined in main.cpp
# extern StdRNG fast_rng;       // defined in main.cpp
 #endif
#include "CardKB.h"
#include "Ascii.h"
#include "Presets.h"
 #include "Emoji.h"
 #include "SdArchive.h"
''', s, count=1, flags=re.S)
assert n == 1, "include block not found"
'''
# ---------------------------------------------------------------- limits, enums, prefs
s, n = re.subn(r'(#define NO_CONV\s+0xFF[^\n]*\n)', r'\1#define MENTION_MAX 12\n', s, count=1); assert n == 1
rep("  PG_ABOUT, PG_REBOOT,\n  PG_EDIT\n", "  PG_ABOUT, PG_REBOOT,\n  PG_MENTION,\n  PG_EDIT\n")
rep("  uint16_t sleep_s;      // 0 = never\n};", "  uint16_t sleep_s;      // 0 = never\n  uint8_t font;          // TermFont\n  uint8_t fsize;         // 0..2\n  uint8_t theme;         // TermTheme\n  uint8_t pad;\n};")
rep("up.version = 1; up.rot = TERM_ROTATION;", "up.version = 2; up.font = FONT_PIXEL; up.fsize = TERM_FONT_SCALE - 1; up.theme = THEME_WHITE; up.rot = TERM_ROTATION;")
rep("t.version == 1", "t.version == 2")
rep("    if (up.bright < 5 || up.bright > 100) up.bright = 100;\n",
    "    if (up.bright < 5 || up.bright > 100) up.bright = 100;\n    if (up.font >= FONT_TYPES || up.fsize > 2 || up.theme >= THEME_COUNT) { up.font = FONT_PIXEL; up.fsize = TERM_FONT_SCALE - 1; up.theme = THEME_WHITE; }\n")
rep("char rt[12];", "char rt[16];")

# ---------------------------------------------------------------- members
rep("  char toast_txt[28];\n", "  char toast_txt[28];\n  const char* send_err = NULL;\n  char men[MENTION_MAX][24];\n  int men_n = 0;\n  SdArchive sd;\n")

# ---------------------------------------------------------------- helpers: name prefill, clock check
rep("  int utcOffsetSecs() const { return (int) prefs->tz_offset * 3600; }\n",
'''  int utcOffsetSecs() const { return (int) prefs->tz_offset * 3600; }
  const char* nameForEdit() const { return strcmp(prefs->node_name, "NONAME") == 0 ? "" : prefs->node_name; }

  // The Pico has no clock chip, so after a reboot its time is only right if it was set again (or a DS3231
  // is fitted). Receivers drop direct messages whose timestamp is older than ones they already saw, so a
  // wrong clock makes replies silently fail. "Valid" = not older than when this firmware was built.
  static uint32_t buildEpoch() {
    static const char* MON = "JanFebMarAprMayJunJulAugSepOctNovDec";
    char m[4] = { __DATE__[0], __DATE__[1], __DATE__[2], 0 };
    const char* hit = strstr(MON, m);
    int mon = hit ? (int) (hit - MON) / 3 + 1 : 1;
    int day = atoi(__DATE__ + 4);
    int year = atoi(__DATE__ + 7);
    int hh = atoi(__TIME__), mm = atoi(__TIME__ + 3);
    return (uint32_t) (daysFromCivil(year, mon, day) * 86400 + hh * 3600 + mm * 60);
  }
  bool clockValid() { return rtc_clock.getCurrentTime() + 86400UL >= buildEpoch(); }
''')
rep('startEdit(E_NAME, "Device name", prefs->node_name, 31, PG_ONB_NAME);', 'startEdit(E_NAME, "Device name", nameForEdit(), 31, PG_ONB_NAME);')
rep('startEdit(E_NAME, "Node name", prefs->node_name, 31, PG_SETTINGS);', 'startEdit(E_NAME, "Node name", nameForEdit(), 31, PG_SETTINGS);')

# ---------------------------------------------------------------- SD: keys, archive, cache
#rep("  int findConvDirect(const uint8_t* pub) {\n",
'''  void convKey(int conv, char* out, size_t n) {        // file name of a chat on the SD card
    const Conv& cv = blob.convs[conv];
    if (cv.kind == 1) snprintf(out, n, "d_%02x%02x%02x%02x%02x%02x", cv.key[0], cv.key[1], cv.key[2], cv.key[3], cv.key[4], cv.key[5]);
    else {
      uint32_t h = 5381;
      for (const char* q = cv.name; *q; q++) h = h * 33 + (uint8_t) *q;
      snprintf(out, n, "c_%08lx", (unsigned long) h);
    }
  }

  int findConvDirect(const uint8_t* pub) {
)'''
#rep("    bool ok = false;\n    if (LittleFS.exists(\"/ui_msgs\")) {", "    bool ok = sd.ok && sd.loadBlob(&blob, sizeof(blob)) && blob.magic == BLOB_MAGIC;\n    if (!ok && LittleFS.exists(\"/ui_msgs\")) {")
#rep('    File f = LittleFS.open("/ui_msgs", "w");\n    if (f) { f.write((const uint8_t*) &blob, sizeof(blob)); f.close(); }\n    dirty_blob = false;',
#    '    if (sd.ok) sd.saveBlob(&blob, sizeof(blob));          // the card takes the writes, not the Pico\'s flash\n    else {\n      File f = LittleFS.open("/ui_msgs", "w");\n      if (f) { f.write((const uint8_t*) &blob, sizeof(blob)); f.close(); }\n    }\n    dirty_blob = false;')
#rep("    blob.convs[conv].last_ts = ts ? ts : rtc_clock.getCurrentTime();\n    markDirty();\n    return m;",
'''    blob.convs[conv].last_ts = ts ? ts : rtc_clock.getCurrentTime();
    markDirty();
    if (sd.ok) {                                           // archive every message on the card
      char key[24];
      convKey(conv, key, sizeof(key));
      SdRec r;
      memset(&r, 0, sizeof(r));
      r.ts = ts; r.dir = dir; r.state = 0; r.hops = hops;
      strncpy(r.text, text, SD_REC_TEXT);
      sd.append(key, r);
    }
    return m;'''#)
#a = s.index("  Msg* nthMsg(int conv, int n) {"); b = s.index("  int countMsgs(int conv) {")
#'''s = s[:a] + '''  Msg* nthMsg(int conv, int n) {
#    int want = n;
#    uint32_t s = blob.seq_next;
#    uint32_t lo = (s > MSG_MAX) ? s - MSG_MAX : 1;
#    while (s > lo) {
#      s--;
#      Msg* m = msgBySeq(s);
#      if (m && m->conv == conv) { if (n == 0) return m; n--; }
#    }
#    if (sd.ok) {                                           // older than the RAM cache: read it from the card
#      char key[24];
#      convKey(conv, key, sizeof(key));
#      static SdRec r;
#      static Msg scratch;
#      if (sd.read(key, want, r)) {
#        memset(&scratch, 0, sizeof(scratch));
#        scratch.ts = r.ts; scratch.conv = conv; scratch.dir = r.dir; scratch.state = r.state; scratch.hops = r.hops;
#        strncpy(scratch.text, r.text, MSG_TEXT);
#        return &scratch;
#      }
#    }
#    return NULL;
#  }
#  int totalMsgs(int conv) {
#    int ram = countMsgs(conv);
#    if (!sd.ok) return ram;
#    char key[24];
#    convKey(conv, key, sizeof(key));
#    int on_card = sd.count(key);
#    return on_card > ram ? on_card : ram;
#  }
#''' + s[b:]
#rep("      int cnt = countMsgs(cur_conv);", "      int cnt = totalMsgs(cur_conv);")

# ---------------------------------------------------------------- direct messages: same lookup as the app, clear errors
a = s.index("    // find the contact by its stored prefix")
b = s.index("    if (!c) return false;", a) + len("    if (!c) return false;")
s = s[:a] + '''    // same lookup the companion uses for messages sent from the app: by the 6-byte key prefix
    c = the_mesh.lookupContactByPubKey(cv.key, 6);
    if (!c) { send_err = "contact not found"; return false; }''' + s[b:]
rep("    if (r == MSG_SEND_FAILED) return false;\n    Msg* m = addMsg(conv, 1, ts, text, 0xFF);",
    "    if (r == MSG_SEND_FAILED) { send_err = \"radio busy, try again\"; return false; }\n    Msg* m = addMsg(conv, 1, ts, text, 0xFF);")
a = s.index("  void sendText(const char* text) {"); b = s.index("  void resendFailed() {")
s = s[:a] + '''  void sendText(const char* text) {
    if (cur_conv == NO_CONV || !text[0]) return;
    char ex[MSG_TEXT + 1];
    //expandEmoticons(text, ex, sizeof(ex));                 // ":)" -> emoji, etc.
    bool direct = (blob.convs[cur_conv].kind == 1);
    if (direct && !clockValid()) { toast("set the clock first"); return; }
    send_err = NULL;
    bool ok = direct ? startDirect(cur_conv, ex) : startChannel(cur_conv, ex);
    thr_off = 0;
    if (ok) render(); else toast(send_err ? send_err : "send failed");
  }

''' + s[b:]

# ---------------------------------------------------------------- layout helpers: centred titles, logos, icons, page indent
rep("  void title(const char* t) { display.pageLine(t, TERM_GREEN); }\n",
'''  void centered(const char* t, uint16_t col) {
    char b[TERM_COLS_MAX + 1];
    int pad = (display.textColumns() - (int) strlen(t)) / 2;
    if (pad < 0) pad = 0;
    snprintf(b, sizeof(b), "%*s%s", pad, "", t);
    display.pageLine(b, col);
  }
  void title(const char* t) { centered(t, TERM_GREEN); }
  void blockLines(const char* const* lines, int n, int maxrows, uint16_t first_col, uint16_t last_col) {
    int w = 0;
    for (int i = 0; i < n; i++) { int l = strlen(lines[i]); if (l > w) w = l; }
    int pad = (display.textColumns() - w) / 2;
    if (pad < 0) pad = 0;
    for (int i = 0; i < n && i < maxrows; i++) {
      char b[TERM_COLS_MAX + 1];
      snprintf(b, sizeof(b), "%*s%s", pad, "", lines[i]);
      display.pageLine(b, i < n - 1 ? first_col : last_col);
    }
  }
  void logoLines(const char* const* lines, int n) { blockLines(lines, n, 32, TERM_GREEN, TERM_WHITE); }
  void iconLines(const char* const* lines, int n, int maxrows, uint16_t col) { blockLines(lines, n, maxrows, col, col); }

  int indentFor(uint8_t p) {                               // narrow layouts are centred on wide screens
    switch (p) {
      case PG_THREAD: case PG_EDIT: case PG_MSGS: case PG_HEARD: case PG_AIRTIME: case PG_ABOUT: case PG_CHAN_KEY_SHOW:
        return 0;
      default: { int i = (display.columns() - 20) / 2; return i > 0 ? i : 0; }
    }
  }
''')
rep("    display.pageClear();\n    char b[48], f[16];", "    display.pageClear();\n    display.pageIndent(indentFor(pg));\n    char b[48], f[16];")
rep("for (int i = 0; i < n; i++) display.pageLine(lg[i], i < n - 1 ? TERM_GREEN : TERM_WHITE);", "logoLines(lg, n);", cnt=2)
rep('display.pageLine("  terminal pager", TERM_GREY);', 'centered("terminal pager", TERM_GREY);')
rep('display.pageLine("Welcome! Let\'s set", TERM_WHITE);', 'centered("Welcome! Let\'s set", TERM_WHITE);')
rep('display.pageLine("up your pager.", TERM_WHITE);', 'centered("up your pager.", TERM_WHITE);')
rep("for (int i = 0; i < ICON_ADVERT_N && 4 + i < display.bodyRows() - 1; i++) display.pageLine(ICON_ADVERT[i], TERM_CYAN);",
    "iconLines(ICON_ADVERT, ICON_ADVERT_N, display.bodyRows() - 5, TERM_CYAN);")
rep("for (int i = 0; i < ICON_POWER_N && 3 + i < display.bodyRows() - 3; i++) display.pageLine(ICON_POWER[i], TERM_RED);",
    "iconLines(ICON_POWER, ICON_POWER_N, display.bodyRows() - 6, TERM_RED);")

# ---------------------------------------------------------------- emoji in the thread, edit line, keypad, backspace
rep("      bl += wrapInto(&blk[bl], 9, m->text);",
    "      char dtxt[MSG_TEXT + 1];\n      utf8ToDisplay(m->text, dtxt, sizeof(dtxt));          // emoji become one-byte glyph codes before wrapping\n      bl += wrapInto(&blk[bl], 9, dtxt);")
rep("    const char* tail = ebuf + ((elen > w) ? (elen - w) : 0);\n    char b[TERM_COLS_MAX + 4];",
    "    char dbuf[EDIT_MAX + 1];\n    int dl = utf8ToDisplay(ebuf, dbuf, sizeof(dbuf));\n    const char* tail = dbuf + ((dl > w) ? (dl - w) : 0);\n    char b[TERM_COLS_MAX + 4];")
a = s.index("  int kpCharCount() const { return 36; }")
b = s.index("    render();\n  }\n", s.index("  void kpSelect() {")) + len("    render();\n  }\n")
s = s[:a] + '''  int kpCharCount() const { return kp_set == 3 ? EMOJI_COUNT : 36; }
  const char* kpChars() const {
    static const char L[] = "abcdefghijklmnopqrstuvwxyz0123456789";
    static const char U[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789";
    static const char S[] = ".,!?:;'\\"-_+=/@#()&%*$<>~ \\\\|^[]{}`";
/*    static char E[EMOJI_COUNT + 1];
    if (kp_set == 3) {                                       // emoji page: glyph codes, drawn as pictures
      for (int i = 0; i < EMOJI_COUNT; i++) E[i] = (char) (EMOJI_BASE + i);
      E[EMOJI_COUNT] = 0;
      return E;
    }*/
    return kp_set == 0 ? L : (kp_set == 1 ? U : S);
  }
  int kpCells() const { return kpCharCount() + 5; }       // + SPC DEL shift OK ESC
  void ebufAppend(const char* t) {
    int n = strlen(t);
    if (elen + n <= emax) { memcpy(&ebuf[elen], t, n); elen += n; ebuf[elen] = 0; }
  }
  void ebufBackspace() {                                   // removes a whole UTF-8 character
    if (elen <= 0) return;
    int i = elen - 1;
    while (i > 0 && (ebuf[i] & 0xC0) == 0x80) i--;
    elen = i;
    ebuf[elen] = 0;
  }
  void kpSelect() {
    int n = kpCharCount();
    if (kp_cur < n) {
/*      if (kp_set == 3) ebufAppend(EMOJI_UTF8[kp_cur]);
      else*/ {
        char ch = kpChars()[kp_cur];
        if (ch == '@' && edit_kind == E_MSG) { openMention(); return; }
        if (elen < emax) { ebuf[elen++] = ch; ebuf[elen] = 0; }
      }
    } else switch (kp_cur - n) {
      case 0: ebufAppend(" "); break;
      case 1: ebufBackspace(); break;
      case 2: kp_set = (kp_set + 1) % 4; kp_cur = 0; break;
      case 3: finishEdit(true); return;
      case 4: finishEdit(false); return;
    }
    render();
  }

  // ---- @ mentions: pick a person to insert as @[name]
  void addMention(const char* name) {
    if (!name[0] || men_n >= MENTION_MAX) return;
    for (int i = 0; i < men_n; i++) { if (strcmp(men[i], name) == 0) return; }
    strncpy(men[men_n], name, 23);
    men[men_n][23] = 0;
    men_n++;
  }
  void buildMentions() {
    men_n = 0;
    const Conv& cv = blob.convs[cur_conv];
    if (cv.kind == 1) addMention(cv.name);
    for (int n = 0; n < 40 && men_n < MENTION_MAX; n++) {   // people who wrote in this chat ("name: text")
      Msg* m = nthMsg(cur_conv, n);
      if (!m) break;
      if (cv.kind != 2 || m->dir != 0) continue;
      const char* colon = strstr(m->text, ": ");
      if (colon && colon - m->text < 24) {
        char nm[24];
        int l = (int) (colon - m->text);
        memcpy(nm, m->text, l);
        nm[l] = 0;
        addMention(nm);
      }
    }
    int total = the_mesh.getNumContacts();                   // then everyone in the contacts
    for (int i = total - 1; i >= 0 && men_n < MENTION_MAX; i--) {
      ContactInfo ci;
      if (the_mesh.getContactByIdx(i, ci) && ci.type == ADV_TYPE_CHAT) addMention(ci.name);
    }
  }
  void insertMention(const char* name) {
    char b[40];
    snprintf(b, sizeof(b), "@[%s] ", name);
    if (elen + (int) strlen(b) <= emax) ebufAppend(b); else toast("no room");
  }
  void openMention() { buildMentions(); list_pg = 0; sel = 0; pg = PG_MENTION; render(); }
''' + s[b:]
rep("        else if (k == TK_BACKSPACE) { if (elen > 0) { ebuf[--elen] = 0; render(); } }\n        else if (k >= 32 && k < 127) { if (elen < emax) { ebuf[elen++] = (char) k; ebuf[elen] = 0; render(); } }",
'''        else if (k == TK_BACKSPACE) { ebufBackspace(); render(); }
        else if (k >= 32 && k < 127) {
          if (k == '@' && edit_kind == E_MSG) openMention();
          else if (elen < emax) { ebuf[elen++] = (char) k; ebuf[elen] = 0; render(); }
        }''')

# ---------------------------------------------------------------- mention page
rep("    case PG_EDIT:\n      renderEdit();\n      break;",
'''    case PG_MENTION: {
      title("== MENTION ==");
      int np = onPage(men_n, LP);
      if (men_n == 0) display.pageLine("(nobody yet)", TERM_GREY);
      if (sel >= np) sel = 0;
      for (int d = 0; d < np; d++) {
        snprintf(b, sizeof(b), "%c%d %s", sel == d ? '>' : ' ', d + 1, men[list_pg * LP + d]);
        display.pageLine(b, TERM_WHITE, sel == d);
      }
      foot(men_n > LP ? "7< 8> 0 cancel" : "0 cancel");
      break; }

    case PG_EDIT:
      renderEdit();
      break;''')
rep("    case PG_EDIT:\n      if (kb_present) {",
'''    case PG_MENTION:
      c = listInput(k, onPage(men_n, LP), men_n, LP);
      if (c == -1) { pg = PG_EDIT; render(); }
      else if (c >= 0) { insertMention(men[list_pg * LP + c]); pg = PG_EDIT; render(); }
      break;

    case PG_EDIT:
      if (kb_present) {''')

# ---------------------------------------------------------------- display settings: font, size, colour
rep('      else snprintf(b, sizeof(b), "Sleep: %dmin", (int) (up.sleep_s / 60));\n      item(3, b);',
'''      else snprintf(b, sizeof(b), "Sleep: %dmin", (int) (up.sleep_s / 60));
      item(3, b);
      snprintf(b, sizeof(b), "Font  %s", TermDisplay::fontName(up.font));                 item(4, b);
      snprintf(b, sizeof(b), "Size  %s", TermDisplay::sizeName(up.font, up.fsize));       item(5, b);
      snprintf(b, sizeof(b), "Color %s", TermDisplay::themeName(up.theme));               item(6, b);''')
rep("    case PG_DISPLAY:\n      c = menuInput(k, 3);", "    case PG_DISPLAY:\n      c = menuInput(k, 6);")
rep("        up.sleep_s = SLEEP_LIST[(i + 1) % 5];\n        saveUiPrefs(); render();\n      }\n      break;",
'''        up.sleep_s = SLEEP_LIST[(i + 1) % 5];
        saveUiPrefs(); render();
      }
      else if (c == 3) { up.font = (up.font + 1) % FONT_TYPES; display.setFont(up.font, up.fsize); saveUiPrefs(); render(); }
      else if (c == 4) { up.fsize = (up.fsize + 1) % 3; display.setFont(up.font, up.fsize); saveUiPrefs(); render(); }
      else if (c == 5) { up.theme = (up.theme + 1) % THEME_COUNT; display.setTheme(up.theme); saveUiPrefs(); render(); }
      break;''')
rep("    loadQuick();\n    loadBlob();", "    loadQuick();\n    sd.begin();                         // optional SD card (needs -D PICO_SD)\n    loadBlob();")
rep("    display.setRotation(up.rot);\n    display.setBrightness(up.bright);\n", "    display.setRotation(up.rot);\n    display.setBrightness(up.bright);\n    display.setFont(up.font, up.fsize);\n    display.setTheme(up.theme);\n")

# ---------------------------------------------------------------- home footer + about lines
rep('      item(9, "About");\n      foot("1-9 or Up/Dn+Enter");', '      item(9, "About");\n      if (strcmp(prefs->node_name, "NONAME") == 0) display.pageFooter("! set name: 5 then 1", TERM_ORANGE);\n      else if (!clockValid()) display.pageFooter("! clock not set: 5>4", TERM_ORANGE);\n      else foot("1-9 or Up/Dn+Enter");')
rep('      snprintf(b, sizeof(b), "Contacts %d", the_mesh.getNumContacts());\n      display.pageLine(b, TERM_WHITE);',
'''      snprintf(b, sizeof(b), "Contacts %d", the_mesh.getNumContacts());
      display.pageLine(b, TERM_WHITE);
      snprintf(b, sizeof(b), "Clock %s", clockValid() ? "ok" : "NOT SET");
      display.pageLine(b, clockValid() ? TERM_WHITE : TERM_ORANGE);
      snprintf(b, sizeof(b), "SD card %s", sd.ok ? "ok" : "none");
      display.pageLine(b, TERM_WHITE);''')

# ---------------------------------------------------------------- simulator hooks at the end
#s += '''
#ifdef UI_SIM
#// Hooks for the desktop simulator (sim/): button gestures and a way to read the current page.
#void ui_sim_button(int k) { ui.key(k); }
#int  ui_sim_page() { return ui.pg; }
#endif'''
#'''
p.write_text(s)

# ---------------------------------------------------------------- UITask.h guard
#p = UI / "UITask.h"; h = p.read_text()
#old = '#include "../AbstractUITask.h"\n#include <helpers/SensorManager.h>\n'
#assert h.count(old) == 1
#p.write_text(h.replace(old, '#ifdef UI_SIM\n  #include "sim/sim_types.h"          // desktop simulator: stand-ins for the firmware types\n#else\n  #include "../AbstractUITask.h"\n  #include <helpers/SensorManager.h>\n#endif\n'))

# ---------------------------------------------------------------- shorter preset names
p = UI / "Presets.h"; t = p.read_text()
for a, b in [('"Australia (Narrow)"', '"Australia Narrow"'), ('"Australia (Mid)"', '"Australia Mid"'), ('"Australia: SA, WA"', '"Australia SA/WA"'),
             ('"Australia: QLD"', '"Australia QLD"'), ('"EU/UK (Narrow)"', '"EU/UK Narrow"'), ('"Czech Republic (Narrow)"', '"Czech Narrow"'),
             ('"EU 433MHz (Long Range)"', '"EU 433 Long Rng"'), ('"New Zealand (Narrow)"', '"NZ Narrow"'), ('"Vietnam (Narrow)"', '"Vietnam Narrow"')]:
    assert t.count(a) == 1, a
    t = t.replace(a, b)
p.write_text(t)

# ---------------------------------------------------------------- platformio.ini: SD variants of both terminal envs
#p = T / "variants/rpi_pico/platformio.ini"; ini = p.read_text()
#ini += '''
#; ---- the same firmware with an SD card (SPI0 shared with the display: CS GP14, MISO GP16) --------------
#; The card keeps the full message archive and the chat cache, so the Pico's own flash is spared.
#[env:Pico_companion_term_sd]
#extends = env:Pico_companion_term
#build_flags = ${env:Pico_companion_term.build_flags}
#  -D PICO_SD
#  -D SD_CS=14
#  -D SD_MISO=16
#lib_deps = ${env:Pico_companion_term.lib_deps}
#  SD

#[env:Pico_companion_term_7796_sd]
#extends = env:Pico_companion_term_7796
#build_flags = ${env:Pico_companion_term_7796.build_flags}
#  -D PICO_SD
#  -D SD_CS=14
#  -D SD_MISO=16
#lib_deps = ${env:Pico_companion_term_7796.lib_deps}
#  SD
#'''
#p.write_text(ini)
print("all edits applied OK")
