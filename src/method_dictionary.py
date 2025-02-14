class MethodDictionary:
    """
    A dictionary of methods indexed by class, that can be invoked on objects or classes.
    A kind of dynamic way of implementing polymorphism/C#-style extension methods.
    This can get you away from using a big, class-based if/elif/else block to determine the method to call.
    """

    def __init__(self):
        self.methods = {}
        self.default_method = None

    def add_method(self, cls: type, method):
        """
        Add a method to the dictionary for the given class.
        The method MUST take the object as the first parameter (after 'self' of the method is a member of an object.
        You also have the option of partial(obj.method, obj).
        @param cls:
        @param method:
        @return:
        """
        self.methods[cls] = method

    def remove_method(self, cls: type):
        if cls in self.methods:
            del self.methods[cls]

    def add_default_method(self, method):
        self.default_method = method

    def remove_default_method(self):
        self.default_method = None

    def invoke(self, obj, *args, **kwargs):
        """
        Invoke the method for the given object or class.
        @param obj: The object or class to invoke the method on
        @param args:
        @param kwargs:
        @return:
        """
        if obj is None:
            return "Error: No object or class provided to invoke"

        include_obj = False

        # If we invoke on a class, use the class itself as the key and don't pass the object
        if isinstance(obj, type):
            cls = obj
            if cls in self.methods:
                return self.methods[cls](*args, **kwargs)
        else:
            cls = type(obj)
            include_obj = True

        method = self.methods.get(cls)
        if not method:
            method = self.default_method

        if method:
            if include_obj:
                return method(obj, *args, **kwargs)
            else:
                return method(*args, **kwargs)

        return f"Error: No method found for class {cls.__name__}"
