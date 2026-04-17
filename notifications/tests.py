from django.test import TestCase


class SimpleTest(TestCase):
    """Простой тест для проверки работоспособности."""

    def test_example(self):
        """Пример теста."""
        self.assertEqual(1, 1)
