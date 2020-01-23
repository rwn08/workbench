import datetime


def convert_ms_time(time_ms_txt):
    result = None

    if time_ms_txt:
        # TODO: Sanity check on first and last digits
        try:
            time_ms = int(time_ms_txt)  # 1000
            # print("ms: ", time_ms)

            result = datetime.datetime.utcfromtimestamp(time_ms // 1000).replace(
                microsecond=time_ms % 1000 * 1000)
            # print("Datetime: ", result)
        except BaseException as err:
            print(err)

    return result
