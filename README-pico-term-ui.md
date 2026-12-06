# Pico terminal UI for MeshCore (modelled on MeshCore-mishmesh)

Text-page UI for the plain Pico + Waveshare SX1262 HAT + ST7789 240x240, running on MeshCore's own
companion firmware. Screens and flows follow burakcan/MeshCore-mishmesh (onboarding, messages with
delivery status, contacts, region presets, quick replies); the drawing is a small terminal-style
renderer written for the RP2040. The USB port still speaks the normal companion protocol, so the
MeshCore app, web client and meshcore-cli work again.

Status: compiled in a host-side syntax check against the real headers of your fork (commit 81dbae5),
including the companion main.cpp with this UI plugged in, with the hardware libraries stubbed.
NOT built with PlatformIO and NOT run on hardware.

## Install (new files only, nothing existing is changed)

    git apply pico-term-ui.patch
    pio run -e Pico_companion_term
    # flash .pio/build/Pico_companion_term/firmware.uf2 (BOOTSEL), wiring unchanged

Intended for a fresh checkout of the fork (it has no variants/rpi_pico). If you apply it on your old
tree, delete the old variants/rpi_pico first. Other envs: Pico_companion_usb (no screen, for the app)
and Pico_repeater.

## Controls

Digits pick an item, 0 or Esc goes back, Up/Down + Enter also work, 7/8 = previous/next page of a list.
CardKB (optional) types text directly. One button on GP6:

    click = next     long press = select     double click = back     triple click = previous

Without a CardKB, text entry uses an on-screen keypad: click moves to the next key, triple click to the
previous, long press types the key, the SPC / DEL / Aa# / OK / ESC keys are at the end.

## Menus

    1 Set radio      region preset, frequency, bandwidth, SF, CR, TX power; changes are staged and applied together
    2 Advert         flood or local-only
    3 Messages       chats (direct and channel); thread view, reply, quick replies, resend, clear
                     direct messages show Sent / Retry n/5 / Delivered / FAILED and retry automatically
    4 Contacts       People, Repeaters, Rooms, Favourites; message, favourite, reset route, remove
    5 Settings       name, radio, display (rotation, brightness, sleep), time, time zone, quick replies,
                     channels, about, reboot
    6 Channels       list, new private channel (random key shown to share), join with a key, delete
    7 Heard nearby   recently heard adverts
    8 Airtime        TX / RX airtime, duty cycle, packet counts
    9 About          id, radio, free memory, temperature, battery

First boot runs a short setup: name, region (17 community presets including three Australian ones),
time. The region preset applies as soon as you pick it.

## Built for the RP2040

- No heap use after start-up: fixed buffers for chats (40 messages, 16 chats), retries, quick replies.
  About 17 KB of RAM for the UI in total (my estimate), out of 264 KB.
- The screen is drawn one changed text row at a time through a 240x16 pixel buffer, not a full frame
  buffer (which would be 112 KB).
- Messages are written to flash at most once every 2 minutes after a change (and on Reboot), so busy
  channels do not wear the flash. Up to 2 minutes of messages can be lost on a power cut.
- Contact lists are indexed once and cached; messages are found by sequence number, not by searching.
- Backlight uses PWM and can sleep after a timeout; any key (or a new message) wakes it.

## Things to know

- There is no real-time clock on the Pico, so the time resets at every boot. Set it from Settings, or let
  the MeshCore app/CLI sync it, or add a DS3231 (auto-detected on the same I2C pins).
- If the radio does not start, the screen shows RADIO INIT FAILED and the LED blinks fast (stock firmware
  just halts silently).
- Battery: GP26 is read with a multiplier of 10230 taken from the old Pico W variant. Not verified for the
  HAT; the About screen shows the raw millivolts so you can check it.
- Flood adverts are sent unscoped (the app's default transport scope, if you set one, is not applied).

## Not included from mishmesh

Repeater administration, clock/alarm/timer apps, games, lock screen, sound, GPS, QR sharing, telemetry,
ping, and active node discovery (this MeshCore tree has no network-wide discovery request, only
"Heard nearby").

## Not verified

Everything on real hardware: screen speed, keypad feel, retries and delivery marks, preset values,
flash saving. The Picoda/MeshCore-Pico repository asked for credentials when I tried to clone it a
second time (it worked the first time), so I checked the patch against that first copy.
