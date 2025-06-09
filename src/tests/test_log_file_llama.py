import unittest

from log_entry_llama import LogEntryLlama


class TestDateConversion(unittest.TestCase):

    def test_sub_types(self):
        lines = [
            ["2022-08-10 09:13:59.021268",
             "2022 Aug 10 09:13:59.021268 audio_server[4803]:  AudioALSADeviceParser/D (4803/4803):"],
            ["2022-10-13 09:29:26.829368", "2022-10-13:09:29:26:829368:CHK Check RFC"],
            ["2022-10-13 08:32:23", "2022-10-13 08:32:23 /media/apps/etc/certs does not exist"],
            ["2022-10-13 09:29:37.053000",
             "221013-09:29:37.053 WEBCONFIG: generated uuid is f98e81bc-fb66-4517-816e-674c6dfae3f7"],
            ["2024-10-13 08:29:26.280190", "Oct 13 08:29:26.280190 : udhcpc : deconfig,wlan0:0,,,,DNS=,"],
            ["2022-10-13 08:32:20",
             "13.10.2022_08:32.20: /lib/rdk/swupdate_utility.sh: cdl_flashed_file_name file not found !!!"],
            ["2022-10-13 09:32:26.428191", "[101322-09:32:26:428191296] [pid=15664] DOWNLOAD_APP_MODULE = notowoff2"],
            ["2022-10-13 08:30:10",
             "Thu Oct 13 08:30:10 UTC 2022:Arguments - 1st:check-entry, 2nd:vm_cpu_temp-check.sh, 3rd:"],
            ["2022-10-13 08:37:00", "10-13-22-08-37AM-core_log.txt"],
            ["2023-08-10 14:26:17",
             "10.08.2023_14:26:17: /lib/rdk/swupdate_utility.sh: Looks like previous upgrade failed but flashed image status is showing success"],
            ["2025-04-04 13:49:32.295000",
             "2025-04-04T13:49:32.295Z com.sky.as.player[16515]:  M LinchpinClientManager.cpp:RequestPowerModeChange:446 T:8a8b989 Requesting power mode change to 'DEEP_SLEEP'"]
        ]

        """
        We did have this in our test cases, but we now seen to have only 3 digit microsecond times.
        ["2022-10-13 09:29:37.053375",
         "221013-09:29:37.053375 WEBCONFIG: generated uuid is f98e81bc-fb66-4517-816e-674c6dfae3f7"],

        """

        for line in lines:
            plain_time = line[0]
            db_line = line[1]
            sub_type = LogEntryLlama.get_canonical_sub_type(db_line)

            dt = LogEntryLlama.get_date_microsecond_time(db_line, sub_type)
            print(f"SubType: {sub_type} => {dt}")
            # print(dt)

            self.assertEqual(str(dt), plain_time)


if __name__ == '__main__':
    unittest.main()
