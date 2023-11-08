# A script to send keypress simulations to the Glass "Remote Frame Buffer" aka. 'VNC' port.

## Example1: Send the GUIDE key to a Glass at ip address 10.209.60.6

```
./glass_vnc_key.py 10.209.60.6 GUIDE
```

## Example2: Send the GUIDE key, Send BACK key, Select channel 719
```
./glass_vnc_key.py 10.209.60.6    GUIDE BACK 7,1,9

                                   ^     ^    ^
Single keys (seperated by spaces) -'-----'    |
Key groups (commas, no spaces) ---------------'
```

## Example3: Send the GUIDE key, Send BACK key, Select channel 719, repeating 10 times
```
./glass_vnc_key.py --iterations=10 10.209.60.6    GUIDE BACK 7,1,9

                                   ^     ^    ^
Single keys (seperated by spaces) -'-----'    |
Key groups (commas, no spaces) ---------------'
```

## Example4:  for help on all parameters
This shows you how to change the delay between keys and key groups

```
./glass_vnc_key.py -h
```

## Useful links:
* Remote FrameBuffer protocol: https://datatracker.ietf.org/doc/html/rfc6143
* Key mapping page: https://www.stb.bskyb.com/confluence/display/2016/Sky+RCU+key+mapping
* Ben Gray's VNC page: https://www.stb.bskyb.com/confluence/pages/viewpage.action?pageId=82514673


## Key Names

### Power Control
    STANDBY or POWER

### Cursor
    UP
    DOWN
    LEFT
    SELECT
    RIGHT
    CHANNEL_UP
    CHANNEL_DOWN

_note UP/DOWN does not work for channel change, use CHANNEL_UP/DOWN instead_

### Navigation
    BACK       
    GUIDE or HOME
    RGYB or MULTICOLOUR or MULTICOLOR 
    QAM
    MYLIST

### Playback
    PLAY
    FF
    REW

### Volume
    VOLPLUS 
    VOLMINUS
    MUTE


### Numbers
    1,2,3,4,5,6,7,8,9,0

### Keys from the special remote sent to customers who unsubscribe
    YOUTUBE
    NETFLIX
	
### Psuedo keys
    RCUBATTERYLOW

### Unsupported keys
    MIC 
    REMOTERAISED 
    