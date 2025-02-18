import abc
from abc import abstractmethod


class ITimeoutDelegate(abc.ABC):
    @abstractmethod
    def check_timeout(self) -> bool:
        pass
