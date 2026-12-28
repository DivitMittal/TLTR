#pragma once

// Bootloader configuration
#define RP2040_BOOTLOADER_DOUBLE_TAP_RESET
#define RP2040_BOOTLOADER_DOUBLE_TAP_RESET_TIMEOUT 200U // short, so plug-in power bounce isn't a double tap

// Split keyboard communication
#define SERIAL_USART_FULL_DUPLEX
#define SERIAL_USART_TX_PIN GP0
#define SERIAL_USART_RX_PIN GP1
// 4x default (230400) for lower right-to-left split sync latency
#define SERIAL_USART_SPEED 921600
// Master/slave roles are hardcoded per half (see TLTR_HALF in the keymap's
// rules.mk), so the left half never depends on how fast the host enumerates.

// Caps Word configuration
#define CAPS_WORD_IDLE_TIMEOUT 3000
#define DOUBLE_TAP_SHIFT_TURNS_ON_CAPS_WORD

// Let Repeat Key's weak mods trigger SHIFT_FORK key overrides
#define KEY_OVERRIDE_INCLUDE_WEAK_MODS

// One-shot modifier configuration
#define ONESHOT_TIMEOUT 300

// Tap-dance timeout (matches the physical foot pedals' 150ms multi-tap window)
#define TAPPING_TERM 150

// Debounce configuration
#define DEBOUNCE 5

// USB polling rate & NKRO
#define USB_POLLING_INTERVAL_MS 1
#define NKRO_DEFAULT_ON true

// USB suspend/resume behavior
// #define USB_SUSPEND_WAKEUP_DELAY 200 // 200ms delay after waking from suspend

// Memory optimizations
#define LAYER_STATE_8BIT // Up to 8 layers (4 default + optional layers)

// Disable unused features to save memory and improve performance
#define NO_MUSIC_MODE
