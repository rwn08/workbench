"""
Here's a Python class that implements a dictionary of methods using a class as the key. It also includes an `invoke` method that takes a class as a parameter along with arbitrary extra parameters to invoke the correct method for the class or outputs an error if the class does not have a dictionary entry:
"""
from method_dictionary import MethodDictionary


# Example usage
class MyClass1:
    pass


class MyClass2:
    def __init__(self, *args, **kwargs):
        pass

    def local2(self, name=None):
        return f"Local2 called {name}"


class MyClass3:
    ...


def method1(*args, **kwargs):
    return f"Method1 called with args: {args} and kwargs: {kwargs}"


def method2(*args, **kwargs):
    return f"Method2 called with args: {args} and kwargs: {kwargs}"


class Container():
    def __init__(self):
        pass

    def method3(self, obj, *args, **kwargs):
        return f"Method3 called with {self}, obj: {obj} args: {args} and kwargs: {kwargs}"


if __name__ == "__main__":
    # Create an instance of MethodDictionary
    method_dict = MethodDictionary()

    con = Container()

    # Add methods to the dictionary
    method_dict.add_method(MyClass1, method1)
    method_dict.add_method(MyClass2, MyClass2.local2)
    # method_dict.add_method(MyClass3, partial(Container.method3, con))
    method_dict.add_method(MyClass3, con.method3)

    obj2 = MyClass2()
    obj3 = MyClass3()

    # Invoke methods
    print(method_dict.invoke(MyClass1, 1, 2, 3, key='value'))
    print(method_dict.invoke(obj2, name='John'))
    print(method_dict.invoke(obj3, 1, 2))
