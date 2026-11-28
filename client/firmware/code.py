import sys
import usb_hid
from adafruit_hid.keyboard import Keyboard
import select
import time
import struct

# Find our custom absolute mouse device (Report ID 1, 5 bytes input)
abs_mouse_device = None
for device in usb_hid.devices:
    if device.usage_page == 0x01 and device.usage == 0x02 and hasattr(device, 'send_report'):
        # Check if it's our absolute mouse (5 byte reports)
        if len(device._in_report_lengths) > 0 and device._in_report_lengths[0] == 5:
            abs_mouse_device = device
            break

if abs_mouse_device is None:
    print("ERROR: Absolute mouse device not found. Check boot.py")

keyboard = Keyboard(usb_hid.devices)

CLICK_HOLD_TIME = 0.08
DOUBLE_CLICK_DELAY = 0.05
KEY_HOLD_TIME = 0.05

def send_absolute_mouse(buttons, x, y):
    """Send absolute mouse report: buttons(1) + X(2) + Y(2)"""
    report = struct.pack('<BHH', buttons, x, y)
    abs_mouse_device.send_report(report, 1)

print("Pico HID ready (Absolute Mouse Mode). Waiting for commands...")

# Track last absolute position for clicks
last_abs_x = 0
last_abs_y = 0

while True:
    if select.select([sys.stdin], [], [], 0.0)[0]:
        command = sys.stdin.readline().strip()
        
        if not command:
            continue
        
        parts = command.split(",")
        cmd_type = parts[0]
        
        try:
            # Absolute move: M,abs_x,abs_y (values 0-32767)
            if cmd_type == "M" and len(parts) == 3:
                last_abs_x = int(parts[1])
                last_abs_y = int(parts[2])
                last_abs_x = max(0, min(32767, last_abs_x))
                last_abs_y = max(0, min(32767, last_abs_y))
                send_absolute_mouse(0, last_abs_x, last_abs_y)
            
            # Click at current position: C,button
            elif cmd_type == "C" and len(parts) == 2:
                button = int(parts[1])
                # Press at last known position
                send_absolute_mouse(button, last_abs_x, last_abs_y)
                time.sleep(CLICK_HOLD_TIME)
                # Release
                send_absolute_mouse(0, last_abs_x, last_abs_y)
            
            # Double click: D,button
            elif cmd_type == "D" and len(parts) == 2:
                button = int(parts[1])
                send_absolute_mouse(button, last_abs_x, last_abs_y)
                time.sleep(CLICK_HOLD_TIME)
                send_absolute_mouse(0, last_abs_x, last_abs_y)
                time.sleep(DOUBLE_CLICK_DELAY)
                send_absolute_mouse(button, last_abs_x, last_abs_y)
                time.sleep(CLICK_HOLD_TIME)
                send_absolute_mouse(0, last_abs_x, last_abs_y)
            
            # Press button: P,button
            elif cmd_type == "P" and len(parts) == 2:
                button = int(parts[1])
                send_absolute_mouse(button, last_abs_x, last_abs_y)
            
            # Release button: R,button
            elif cmd_type == "R" and len(parts) == 2:
                send_absolute_mouse(0, last_abs_x, last_abs_y)
            
            elif cmd_type == "K" and len(parts) >= 2:
                keycode = int(parts[1])
                keyboard.press(keycode)
                time.sleep(KEY_HOLD_TIME)
                keyboard.release(keycode)

            elif cmd_type == "Z" and len(parts) >= 3:
                modifier = int(parts[1])
                keycode = int(parts[2])
                keyboard.press(modifier, keycode)
                time.sleep(KEY_HOLD_TIME)
                keyboard.release_all()
            
        except (ValueError, IndexError):
            pass