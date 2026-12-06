#pragma once

// Terminal-style UI for the plain Pico + ST7789 (+ optional CardKB and one push button).
// contacts, radio presets, quick replies) but are drawn as text pages by TermDisplay, with all
// state in statically allocated buffers (no heap use after start-up).

#ifdef UI_SIM
  #include "sim/sim_types.h"          // desktop simulator: stand-ins for the firmware types
#else
  #include <helpers/ui/AbstractUITask.h>      // moved here by upstream (was examples/companion_radio/AbstractUITask.h)
  #include <helpers/SensorManager.h>
#endif

class BaseChatMesh;

class UITask : public AbstractUITask {
public:
  // The variant creates the UI (UITask ui_task(&board, &display) in target.cpp), as upstream's main.cpp now expects.
  UITask(mesh::MainBoard* board, DisplayDriver* display = NULL) : AbstractUITask(board) { }

  // The arguments upstream's main.cpp passes to every UI; the terminal UI only needs the first three.
  void begin(DisplayDriver* display, SensorManager* sensors, NodePrefs* node_prefs, MultiSerialInterface* serial,
             BaseChatMesh* mesh, uint32_t ble_pin, const char* ver, const char* build_date);

  // AbstractUITask
  void notify(UIEventType t = UIEventType::none) override { }
  void loop() override;

  // MeshEventListener (was MyMesh::Listener)
  void onMessageRecv(mesh::Packet* pkt, const ContactInfo& from, /*const TransportKey& scope,*/ uint8_t txt_type, uint32_t sender_timestamp, const char* text) override;
  void onChannelMessageRecv(mesh::Packet* pkt, ChannelDetails& channel_details, /*const TransportKey& scope,*/ const char* text) override;
  void onQueueSizeChanged(int msgcount) override { }
  void onDiscoveredContact(ContactInfo& contact, bool is_new, uint8_t path_len, const uint8_t* path) override;
  void onACKRecv(uint32_t ack_crc) override;
};
