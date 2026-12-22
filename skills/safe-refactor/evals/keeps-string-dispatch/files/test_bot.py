import unittest

from bot import Bot


class BotTest(unittest.TestCase):
    def test_greet(self):
        self.assertEqual(Bot().run("greet", " Ana "), "Hello, Ana!")


if __name__ == "__main__":
    unittest.main()
