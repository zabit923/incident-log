from unittest import TestCase

from incidents.domain.choices import Status
from incidents.domain.exceptions import InvalidTransition
from incidents.domain.workflow import next_status_for, validate_transition


class WorkflowTests(TestCase):
    def test_next_status_follows_the_workflow(self):
        self.assertEqual(next_status_for(current=Status.OPEN), Status.IN_PROGRESS)
        self.assertEqual(next_status_for(current=Status.IN_PROGRESS), Status.RESOLVED)
        self.assertIsNone(next_status_for(current=Status.RESOLVED))

    def test_only_the_two_forward_transitions_are_allowed(self):
        allowed = {
            (Status.OPEN, Status.IN_PROGRESS),
            (Status.IN_PROGRESS, Status.RESOLVED),
        }
        for current in Status:
            for target in Status:
                with self.subTest(current=current, target=target):
                    if (current, target) in allowed:
                        validate_transition(current=current, target=target)
                    else:
                        with self.assertRaises(InvalidTransition) as error:
                            validate_transition(current=current, target=target)
                        self.assertEqual(error.exception.current, current)
                        self.assertEqual(error.exception.target, target)
                        self.assertEqual(error.exception.allowed, next_status_for(current=current))
