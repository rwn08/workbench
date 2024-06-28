from abc import ABC, abstractmethod


class StateObserver(ABC):
    @abstractmethod
    def on_state_change(self, key, value, trigger):
        ...

    def on_
