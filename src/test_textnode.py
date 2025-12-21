import unittest

from textnode import TextNode, TextType


class TestTextNode(unittest.TestCase):
    def test_eq(self):
        node = TextNode("This is a text node", TextType.BOLD)
        node2 = TextNode("This is a text node", TextType.BOLD)
        self.assertEqual(node, node2)

    def test_not_equal_different_text(self):
        """Test inequality when text differs."""
        node1 = TextNode("Text 1", TextType.BOLD)
        node2 = TextNode("Text 2", TextType.BOLD)
        self.assertNotEqual(node1, node2)

    def test_not_equal_different_type(self):
        """Test inequality when text_type differs."""
        node1 = TextNode("Same text", TextType.BOLD)
        node2 = TextNode("Same text", TextType.TEXT)
        self.assertNotEqual(node1, node2)

    def test_not_equal_url_none_vs_some(self):
        """Test inequality when url is None vs not None."""
        node1 = TextNode("Same text", TextType.BOLD)
        node2 = TextNode("Same text", TextType.BOLD, "https://example.com")
        self.assertNotEqual(node1, node2)

    def test_equal_both_url_none(self):
        """Test equality when both have url=None (default)."""
        node1 = TextNode("Same text", TextType.BOLD)
        node2 = TextNode("Same text", TextType.BOLD)
        self.assertEqual(node1, node2)


if __name__ == "__main__":
    unittest.main()