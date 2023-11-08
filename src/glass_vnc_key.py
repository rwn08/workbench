#!/usr/bin/env python3

'''
A script to send keypress simulations to the Glass "Remote Frame Buffer" aka. 'VNC' port.

Example1: Send the GUIDE key to a Glass at ip address 10.209.60.6

./glass_vnc_key.py 10.209.60.6 GUIDE

Example2: Send the GUIDE key, Send BACK key, Select channel 719

./vncscript_key.py 10.209.60.6    GUIDE BACK 7,1,9

                                   ^     ^    ^
Single keys (seperated by spaces) -'-----'    |
Key groups (commas, no spaces) ---------------'


Example3:  for help on all parameters
 This shows you how to change the delay between keys and key groups
 Also how to repeat your whole key press sequence

./vncscript_key.py -h

Note:
  KEY names can be seen from the variable "key_map" below

Useful links:
  Remote FrameBuffer protocol: https://datatracker.ietf.org/doc/html/rfc6143
  Key mapping page: https://www.stb.bskyb.com/confluence/display/2016/Sky+RCU+key+mapping
  Ben Gray's VNC page: https://www.stb.bskyb.com/confluence/pages/viewpage.action?pageId=82514673

'''

import time
import argparse

from glass_vnc import GlassVnc


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('hostname', help='hostname')
    parser.add_argument('--iterations', help="repeat the whole sequence 'n' times", type=int, default=1)
    parser.add_argument('--loopdelay', help='delay (s) between iterations', type=float, default=10.0)
    parser.add_argument('--groupdelay', help='delay (s) between key groups', type=float, default=5.0)
    parser.add_argument('--keydelay', help='delay (s) between keys', type=float, default=0.1)
    parser.add_argument('--debug', help='show VNC port traffic', type=bool, default=False)
    parser.add_argument('--verbose', help='verbose', type=bool, default=False)
    parser.add_argument('keynames', metavar='keynames', type=str, nargs='+',
                        help='a list of keys')
    args = parser.parse_args()

    ip = args.hostname
    keynames = args.keynames
    iterations = args.iterations
    loopdelay = args.loopdelay
    groupdelay = args.groupdelay
    keydelay = args.keydelay
    debugmode = args.debug
    vbose = args.verbose

    key_press_sequence = list()
    for key in keynames:
        key_group = key.split(',')
        key_press_sequence.append(key_group)

    glass = GlassVnc(ip)

    # If the socket connection was OK, then send the key groups
    print("Sending key sequence %s" % (key_press_sequence))
    if glass.connected:
        for i in range(iterations):
            print("Iteration %d of %d" % (i + 1, iterations))
            for j in range(len(key_press_sequence)):
                print("Key group: %s" % (key_press_sequence[j]))
                for k in range(len(key_press_sequence[j])):
                    if vbose: print("Send key %s" % (key_press_sequence[j][k]))
                    glass.send_key(key_press_sequence[j][k])
                    if k < len(key_press_sequence[j]) - 1:
                        if vbose: print("Delay %f" % (keydelay))
                        time.sleep(keydelay)
                if j < len(key_press_sequence) - 1:
                    if vbose: print("Delay %f" % (groupdelay))
                    time.sleep(groupdelay)
            if i < iterations - 1:
                if vbose: print("Delay %f" % (loopdelay))
                time.sleep(loopdelay)
    else:
        print("Error in connection Not sending any Key")

    time.sleep(2)  # Wait for all socket traffic to complete before closing
