# boot.py - Configures USB HID devices at startup
# Must run before code.py to register custom HID descriptors

import usb_hid

# Absolute Mouse (Digitizer) HID Report Descriptor
# Reports: buttons (1 byte) + X absolute (2 bytes) + Y absolute (2 bytes)
# Coordinates range: 0-32767 (mapped to screen resolution)
ABSOLUTE_MOUSE_REPORT_DESCRIPTOR = bytes([
    0x05, 0x01,        # Usage Page (Generic Desktop)
    0x09, 0x02,        # Usage (Mouse)
    0xA1, 0x01,        # Collection (Application)
    0x09, 0x01,        #   Usage (Pointer)
    0xA1, 0x00,        #   Collection (Physical)
    0x85, 0x01,        #     Report ID (1)
    
    # Buttons (3 buttons, 1 byte with 5 bits padding)
    0x05, 0x09,        #     Usage Page (Buttons)
    0x19, 0x01,        #     Usage Minimum (Button 1)
    0x29, 0x03,        #     Usage Maximum (Button 3)
    0x15, 0x00,        #     Logical Minimum (0)
    0x25, 0x01,        #     Logical Maximum (1)
    0x95, 0x03,        #     Report Count (3)
    0x75, 0x01,        #     Report Size (1)
    0x81, 0x02,        #     Input (Data, Variable, Absolute)
    0x95, 0x01,        #     Report Count (1)
    0x75, 0x05,        #     Report Size (5) - padding
    0x81, 0x03,        #     Input (Constant)
    
    # X Coordinate (Absolute, 0-32767)
    0x05, 0x01,        #     Usage Page (Generic Desktop)
    0x09, 0x30,        #     Usage (X)
    0x15, 0x00,        #     Logical Minimum (0)
    0x26, 0xFF, 0x7F,  #     Logical Maximum (32767)
    0x75, 0x10,        #     Report Size (16)
    0x95, 0x01,        #     Report Count (1)
    0x81, 0x02,        #     Input (Data, Variable, Absolute)
    
    # Y Coordinate (Absolute, 0-32767)
    0x09, 0x31,        #     Usage (Y)
    0x15, 0x00,        #     Logical Minimum (0)
    0x26, 0xFF, 0x7F,  #     Logical Maximum (32767)
    0x75, 0x10,        #     Report Size (16)
    0x95, 0x01,        #     Report Count (1)
    0x81, 0x02,        #     Input (Data, Variable, Absolute)
    
    0xC0,              #   End Collection (Physical)
    0xC0,              # End Collection (Application)
])

# Create the absolute mouse device
absolute_mouse = usb_hid.Device(
    report_descriptor=ABSOLUTE_MOUSE_REPORT_DESCRIPTOR,
    usage_page=0x01,           # Generic Desktop
    usage=0x02,                # Mouse
    report_ids=(1,),           # Report ID 1
    in_report_lengths=(5,),    # 1 byte buttons + 2 bytes X + 2 bytes Y
    out_report_lengths=(0,),   # No output reports
)

# Enable keyboard (default) + our absolute mouse
usb_hid.enable((usb_hid.Device.KEYBOARD, absolute_mouse))

print("boot.py: HID devices configured (Keyboard + Absolute Mouse)")
