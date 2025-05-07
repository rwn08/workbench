from unittest import TestCase
from list_utils import find_first_matching, get_items_matching, get_values_set_for_attribute


class Trivial:
    def __init__(self, name, number):
        self.name = name
        self.number = number


class Test(TestCase):
    item1 = Trivial("Rich", 123)
    item2 = Trivial("Jimmy", 456)
    item3 = Trivial("Noddy", 789)
    item4 = Trivial("Arthur", 123)

    items = [item1, item2, item3, item4]

    def test_find_first_matching(self):
        self.assertEqual(find_first_matching(Test.items, "name", "Jimmy"), Test.item2)
        self.assertEqual(find_first_matching(Test.items, "number", 123), Test.item1)
        self.assertEqual(find_first_matching(Test.items, "anything", 123), None)
        self.assertEqual(find_first_matching(Test.items, "number", 99), None)

    def test_get_items_matching(self):
        self.assertEqual(get_items_matching(Test.items, "name", "Jimmy"), [Test.item2])
        self.assertEqual(get_items_matching(Test.items, "number", 123), [Test.item1, Test.item4])
        self.assertEqual(get_items_matching(Test.items, "number", 789), [Test.item3])
        self.assertEqual(get_items_matching(Test.items, "anything", 789), [])

    def test_get_values_set_for_attribute(self):
        self.assertEqual(get_values_set_for_attribute(Test.items, "name"), {"Rich", "Jimmy", "Noddy", "Arthur"})
        self.assertEqual(get_values_set_for_attribute(Test.items, "anything"), set())
        self.assertEqual(get_values_set_for_attribute(Test.items, "number"), {123, 456, 789})
