import datetime
import json


def convert_to_json(raw):
    text = ("[" + raw + "]").replace("}{", "}, {")
    # print(text)
    return json.loads(text)


def load_list(filter_txt):
    # lines = []

    with open(filter_txt) as file:
        lines = file.readlines()

        # lines = filter(lambda x: not(x.startswith('#')), lines)

        # Remove comments (no whitespace tolerance)
        lines = [line for line in lines if not (line[0] == '#')]

        print("Lines: ", len(lines))

    return lines


def dump_list(lst):
    for line in lst:
        print("Line:" + line)


if __name__ == "__main__":

    with open("PA0.LOG") as file:
        raw = file.read()

        js = convert_to_json(raw)

        # print(json.dumps(js, indent=4, sort_keys=False))

        # json.print()

        for event in js:
            print(event["source"])

            print(type(event))
            event_log = event.get("eventLog")  # ["eventLog"]. ["timems"]
            print(event_log)
            if event_log:
                time_ms_txt = event_log[0].get("timems")

                if time_ms_txt:
                    print("timems: ", time_ms_txt)

                    time_ms = int(time_ms_txt)  # 1000
                    print("ms: ", time_ms)
                    try:
                        # ms
                        # dt = datetime.datetime.fromtimestamp(time_ms)
                        dt = datetime.datetime.utcfromtimestamp(time_ms//1000).replace(microsecond=time_ms%1000*1000)
                        print("Datetime: ", dt)
                    except BaseException as err:
                        print(err)

            for key in event:
                print("Key " + key)

        # for node in json.

    lines = load_list("test_filter.txt")

    with open("LOGlastrun.log.real") as file:
        lines = file.readlines()
        poor_format = [line for line in lines if not (line[3] == ':') or not (line[5] == '^')]

        # epoch = datetime.datetime(1970, 1, 1)
        # "timems":"1575914372087"
        #           1575945912.0

        for line in lines:
            # UTC time up to seconds --> 2019:12:09 17:58:30
            time = line[7: 26]
            # Microsec after decimal --> 778899
            try:
                usecs = int(line[38:44])

                utc = datetime.datetime.strptime(time, "%Y:%m:%d %H:%M:%S")
                utc_plus = utc + datetime.timedelta(0, 0, usecs)
                # print("Time: " + time + ">", utc_plus.timestamp(), ">", usecs)
            except BaseException as err:
                print(err)

    dump_list(poor_format)
