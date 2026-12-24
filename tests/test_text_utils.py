
import unittest

from src.text_utils import clean_text, category_key


class TestTextUtils(unittest.TestCase):

    # ==================================
    # 1. clean_text Tests
    # ==================================

    def test_clean_text(self):
        self.assertEqual(
            clean_text("  Food  "),
            "Food"
        )

    def test_clean_text_without_whitespace(self):
        self.assertEqual(
            clean_text("Food"),
            "Food"
        )

    def test_clean_empty_text(self):
        self.assertEqual(
            clean_text("   "),
            ""
        )

    def test_clean_text_keeps_inner_whitespace(self):
        self.assertEqual(
            clean_text("  Part  time  "),
            "Part  time"
        )

    def test_clean_text_preserves_capitalization(self):
        self.assertEqual(
            clean_text("  FOOD "),
            "FOOD"
        )

    # ==================================
    # 2. category_key Tests
    # ==================================

    def test_category_key_case_insensitive(self):
        self.assertEqual(
            category_key("FOOD"),
            category_key("food")
        )

    def test_category_key_whitespace(self):
        self.assertEqual(
            category_key("  FOOD "),
            category_key("food")
        )

    def test_category_key_unicode(self):
        composed = "\u0102"
        decomposed = "\u0041\u0306"

        self.assertNotEqual(
            composed,
            decomposed
        )

        self.assertEqual(
            category_key(composed),
            category_key(decomposed)
        )

    def test_category_key_vietnamese(self):
        self.assertEqual(
            category_key("Tiền Ăn"),
            category_key("TIỀN ĂN")
        )

    def test_category_key_different_categories_differ(self):
        self.assertNotEqual(
            category_key("Food"),
            category_key("Foods")
        )

    def test_category_key_multiple_combining_marks(self):
        composed = "\u1ED8"
        decomposed = "\u004F\u0302\u0323"

        self.assertEqual(
            category_key(composed),
            category_key(decomposed)
        )


if __name__ == "__main__":
    unittest.main()
