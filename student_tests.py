"""Student tests for section 5 of the project."""
import copy
import unittest

import submission as s


def make_instance(num_slots, rooms, allowed, original):
    """Small instance: exams share nothing except rooms."""
    every_slot = list(range(1, num_slots + 1))
    return {
        'id': 'test',
        'num_slots': num_slots,
        'rooms': [{'id': r, 'capacity': 50, 'features': [], 'available_slots': every_slot}
                  for r in rooms],
        'instructors': [{'id': 'P' + x, 'available_slots': every_slot} for x in allowed],
        'exams': [{'id': x, 'students': 20, 'duration': 1, 'instructor': 'P' + x,
                   'groups': [], 'required_features': [], 'allowed_slots': slots}
                  for x, slots in allowed.items()],
        'original_schedule': original,
        'closures': [],
        'min_gaps': [],
        'precedence': [],
    }


class DomainRestoreTests(unittest.TestCase):
    def test_partial_pruning_does_not_leak_to_parent(self):
        I = make_instance(2, ['R1'], {'A': [1, 2], 'B': [1, 2], 'C': [1]},
                          {'A': [1, 'R1'], 'B': [2, 'R1'], 'C': [1, 'R1']})
        domains = s.build_domains(I)
        before = copy.deepcopy(domains)
        self.assertIsNone(s.forward_check(I, {'A': [1, 'R1']}, domains, 'A'))
        self.assertEqual(domains, before)

    def test_next_branch_sees_restored_domains(self):
        I = make_instance(2, ['R1'], {'A': [1, 2], 'B': [1]},
                          {'A': [2, 'R1'], 'B': [1, 'R1']})
        result = s.solve(I, 'bt_fc', {'trace': True})
        checks = [e for e in result['trace'] if e['event'] == 'forward_check']
        self.assertIsNone(checks[0]['after'])
        self.assertEqual(checks[1]['before'], s.build_domains(I))
        self.assertEqual(result['assignment'], {'A': [2, 'R1'], 'B': [1, 'R1']})


class MoveCostTests(unittest.TestCase):
    def setUp(self):
        self.I = make_instance(1, ['R1', 'R2'], {'A': [1], 'B': [1]},
                               {'A': [1, 'R1'], 'B': [1, 'R2']})

    def check_move(self, state, new_value, expected):
        before = copy.deepcopy(state)
        actual = s.evaluate_move(self.I, state, 'B', new_value, s.evaluate(self.I, state))
        self.assertEqual(actual, expected)
        self.assertEqual(actual, s.evaluate(self.I, dict(state, B=new_value)))
        self.assertEqual(state, before)

    def test_move_that_creates_a_conflict(self):
        self.check_move({'A': [1, 'R1'], 'B': [1, 'R2']}, [1, 'R1'],
                        {'hard_violations': 1, 'changed_exams': 1, 'cost': 4})

    def test_move_that_removes_a_conflict(self):
        self.check_move({'A': [1, 'R1'], 'B': [1, 'R1']}, [1, 'R2'],
                        {'hard_violations': 0, 'changed_exams': 0, 'cost': 0})


if __name__ == '__main__':
    unittest.main()
