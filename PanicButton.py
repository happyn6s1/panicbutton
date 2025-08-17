# USB Panic Button interface code
# modified from Ken Shirriff https://www.righto.com/2010/04/usb-panic-button-with-linux-and-python.html

""" PanicButton - interface to USB Panic Button

This code requires PyUSB.
"""

import usb.core

class PanicButton:
  def __init__(self):
    # Device is: ID 1130:0202 Tenx Technology, Inc.
    self.dev = usb.core.find(idVendor=0x1130, idProduct=0x0202)
    if not self.dev:
      raise ValueError("Panic Button not found")

    try:
      self.dev.detach_kernel_driver(0) # Get rid of hidraw
      self.dev.detach_kernel_driver(1) # Get rid of hidraw
      print("good")
      print(self.dev)
    except Exception as e:
      pass # already unregistered
  def read2(self):
      # Set configuration
      dev = self.dev
      dev.set_configuration()
      cfg = dev.get_active_configuration()
      print("A"*1000)
      print(dev[0])
      intf = cfg[(0,0)]
      for ep in intf:
        print("Endpoint:", hex(ep.bEndpointAddress),
          "MaxPacket:", ep.wMaxPacketSize,
          "Attributes:", ep.bmAttributes)
        endpoint1 = ep
      intf = cfg[(1,0)]
      for ep in intf:
        print("Endpoint:", hex(ep.bEndpointAddress),
          "MaxPacket:", ep.wMaxPacketSize,
          "Attributes:", ep.bmAttributes)
        endpoint2 = ep
      # Endpoint addresses (from your dump: 0x81 and 0x82)

      print("Reading...")
      while True:
        try:
          print(endpoint1)
          data = dev.read(endpoint1.bEndpointAddress, endpoint1.wMaxPacketSize)
          print("EP1:", data)
        except usb.core.USBError:
          pass

        try:
          data = dev.read(endpoint2.bEndpointAddress, endpoint2.wMaxPacketSize)
          print("EP2:", data)
        except usb.core.USBError:
          pass
  def read(self):
    """ Read the USB port.
    Return 1 if pressed and released, 0 otherwise.
    """
    #Magic numbers are from http://search.cpan.org/~bkendi/Device-USB-PanicButton-0.04/lib/Device/USB/PanicButton.pm
    # changed it to 3 from 0x300
    return self.dev.ctrl_transfer(bmRequestType=0xA1, bRequest=1, wValue=0x3, data_or_wLength=8, timeout=500)[0]

if __name__ == "__main__":
  import time
  button = PanicButton()
  while 1:
    if button.read():
      print ("Pressed")
    time.sleep(.5)
