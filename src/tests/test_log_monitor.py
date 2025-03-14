# Test cases for the LogMonitor class and its methods
import unittest
from log_monitor import StateTrigger, LogMonitor


class TestStateTrigger(unittest.TestCase):

    def test_matches_simple_text(self):
        trigger = StateTrigger(find="error")
        self.assertTrue(trigger.is_match("This is an error message"))
        self.assertFalse(trigger.is_match("This is a warning message"))

    def test_matches_regex_pattern(self):
        trigger = StateTrigger(find=r"error \d+", is_regex=True)
        self.assertTrue(trigger.is_match("This is an error 404 message"))
        self.assertFalse(trigger.is_match("This is an error message"))

        trigger2 = StateTrigger(find=r"SecurityManagerService.*using (.*) in DB\/AV connection", is_regex=True)
        self.assertTrue(trigger2.is_match(
            "250113-11:31:26.710 1049 1134 [mod=SecurityManagerService,lvl= WARN] <getCertificate:623>: using StaticXpki in DB/AV connection"))
        self.assertFalse(trigger2.is_match("This is an error message"))

        trigger3 = StateTrigger(find=r"SecurityManagerService.*using (?P<conn_type>.*) in DB\/AV connection",
                                is_regex=True)
        self.assertTrue(trigger3.is_match(
            "250113-11:31:26.710 1049 1134 [mod=SecurityManagerService,lvl= WARN] <getCertificate:623>: using StaticXpki in DB/AV connection"))
        self.assertFalse(trigger3.is_match("This is an error message"))

    def test_stores_matched_text(self):
        trigger = StateTrigger(find="error")
        trigger.is_match("This is an error message")
        self.assertEqual(trigger.get_matched_text(), "This is an error message")

    def test_stores_matched_regex_groups(self):
        trigger = StateTrigger(find=r"error (?P<code>\d+)", is_regex=True)
        trigger.is_match("This is an error 404 message")
        self.assertEqual(trigger.get_matched_regex_dict(), {"code": "404"})

    def test_resets_match(self):
        trigger = StateTrigger(find="error")
        trigger.is_match("This is an error message")
        trigger.reset_match()
        self.assertIsNone(trigger.get_matched_text())

    def test_validates_trigger(self):
        trigger = StateTrigger(find="error", state_key="status", state_value="failed")
        self.assertTrue(trigger.is_valid())
        trigger = StateTrigger(find="", state_key="status", state_value="failed")
        self.assertFalse(trigger.is_valid())


class TestLogMonitor(unittest.TestCase):
    # FIXME: Broken test cases - needs llama object populated
    def test_adds_state_trigger(self):
        monitor = LogMonitor()
        trigger = StateTrigger(find="error")
        key = monitor.add_state_trigger(trigger)
        self.assertIn(key, monitor.state_triggers)

    def test_deletes_state_trigger(self):
        monitor = LogMonitor()
        trigger = StateTrigger(find="error")
        key = monitor.add_state_trigger(trigger)
        monitor.delete_state_trigger(trigger)
        self.assertNotIn(key, monitor.state_triggers)

    def test_sets_state_entry(self):
        monitor = LogMonitor()
        monitor.set_state_entry("status", "failed")
        self.assertEqual(monitor.states["status"], "failed")

    def test_resets_states(self):
        monitor = LogMonitor()
        trigger = StateTrigger(find="error")
        monitor.add_state_trigger(trigger)
        monitor.set_state_entry("status", "failed")
        monitor.reset_states()
        self.assertEqual(monitor.states, {})
        self.assertIsNone(trigger.get_matched_text())

    def test_handles_line_with_trigger_hit(self):
        monitor = LogMonitor()
        trigger = StateTrigger(find="error", state_key="status", state_value="failed")
        monitor.add_state_trigger(trigger)
        monitor.handle_line("This is an error message")
        self.assertEqual(monitor.states["status"], "failed")

    def test_handles_line_with_trigger_miss(self):
        monitor = LogMonitor()
        trigger = StateTrigger(find="error", state_key="status", state_value="failed")
        monitor.add_state_trigger(trigger)
        monitor.handle_line("This is a warning message")
        self.assertNotIn("status", monitor.states)


if __name__ == '__main__':
    unittest.main()
