# Script to monitor AS api websockets. With timestamps.

FIXME: Revise and convert to use in Glass_UI
THIS MODULE HAS BEEN LIFTED FROM David Parkin's original monitor-websocket.py script... and HACKED as part of HACKWEEK

## Description

This script can be used to monitor the AS api websocket interfaces. It also adds a timestamp to each websocket update. Useful
to add websocket logs to JIRA etc.
The information is very similar to that shown in ASDA. But it is easier to get the results into a text file.

## Pre-requisites
This requires
1. python3
1. pip3 install websockets

## Usage
./monitor-websocket.py <ip-address> <AS-api>

Exit by \<ctrl-c\>

### Example - Linux
./monitor-websocket.py 10.18.21.38 as/players/1/status

### Example Windows (Cmd prompt), OSX
python3 monitor-websocket.py 10.18.21.38 as/players/1/status

## Sample output
```
./monitor-websocket.py 10.55.13.214 as/players/1/status
ws://10.55.13.214:9005/as/players/1/status
2023-01-06 14:06:31.013370
{
    "audioenabled": true,
    "markerversion": 1,
    "ps": "IDLE",
    "vwid": "1"
}
2023-01-06 14:06:44.119405
{
    "atrack": "0xFFFFFFFF",
    "audioenabled": true,
    "lcn": "",
    "markerversion": 1,
    "media": "LIVE",
    "ps": "PENDING",
    "sid": "5224666563250046117",
    "uristream": "{proto}://lin017-{region}-s8-prd-{cdn}.cdn01.skycdp.com/v1/frag/{frag}/enc/{enc}/t/BBC1LDH_HD_SU_SKYUK_3000_0_6517595676440545163.{fmt}",
    "vtrack": "0xFFFFFFFF",
    "vwid": "1"
}
2023-01-06 14:06:45.113970
{
    "atrack": "0xFFFFFFFF",
    "audioenabled": true,
    "lcn": "",
    "markerversion": 1,
    "media": "LIVE",
    "ps": "PENDING",
    "sid": "5224666563250046117",
    "uristream": "{proto}://lin017-{region}-s8-prd-{cdn}.cdn01.skycdp.com/v1/frag/{frag}/enc/{enc}/t/BBC1LDH_HD_SU_SKYUK_3000_0_6517595676440545163.{fmt}",
    "vtrack": "0xFFFFFFFF",
    "vwid": "1"
}
```
