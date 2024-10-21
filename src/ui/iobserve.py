class IObserver:
    def on_observable_notify(self, observable: "IObservable", state=None):
        print("IObserver: on_observable_state_set not implemented for: " + str(self))
        print(f"  Observable {str(observable)}: str({state}")


class IObservable:
    def __init__(self):
        self.observers: ["IObserver"] = []

    def add_observer(self, observer):
        if observer not in self.observers:
            self.observers.append(observer)

    def remove_observer(self, observer):
        if observer in self.observers:
            self.observers.remove(observer)

    def clear_observers(self):
        self.observers.clear()

    def notify_observers(self):
        for observer in self.observers:  # type: IObserver
            observer.on_observable_notify(self)

    def get_state(self):
        print("IObservable: get_state not implemented for: " + str(self))
        return None

    def set_state(self, state):
        print("IObservable: set_state not implemented for: " + str(self))
