import datetime


class Stopwatch:
    """

    Running duration
    Cumulative duration
    """
    def __init__(self):
        self.start_time = None  # NOT-None = running
        self.last_duration = datetime.timedelta()
        self.cumulative_duration = datetime.timedelta()  # The total duration of all but last run

    def start(self):
        # Flush any 'current'
        self.cumulative_duration += self.duration()
        self.last_duration = datetime.timedelta()

        self.start_time = datetime.datetime.now()

    def stop(self):
        self.last_duration = self.duration()
        self.start_time = None

    def reset(self):
        """
        Reset of all times. And stop.
        @return:
        """
        self.cumulative_duration = datetime.timedelta()
        self.last_duration = datetime.timedelta()
        self.start_time = None

    def is_running(self):
        if self.start_time:
            return True
        return False

    def duration(self) -> datetime.timedelta:
        """
        The running (or last) duration.
        If running this is the current time - start time
        If stopped this is the last duration
        @return: timedelta
        """
        if self.start_time:
            time_now = datetime.datetime.now()
            return time_now - self.start_time
        return self.last_duration

    def total_duration(self) -> datetime.timedelta:
        """
        The accumulated duration
        @return:
        """
        return self.duration() + self.cumulative_duration

    def __str__(self):
        return str(self.duration())
