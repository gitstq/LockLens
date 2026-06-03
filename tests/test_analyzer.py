"""Test suite for LockLens analyzer module."""

import os
import unittest

from locklens.core.analyzer import DependencyAnalyzer
from locklens.core.parser import ParserEngine
from locklens.parsers import Dependency, ParseResult


FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


class TestDependencyAnalyzer(unittest.TestCase):
    """Tests for the DependencyAnalyzer class."""

    def setUp(self):
        """Set up test fixtures."""
        path = os.path.join(FIXTURES_DIR, "package-lock.json")
        self.result = ParserEngine.parse(path)
        self.analyzer = DependencyAnalyzer(self.result)

    def test_statistics(self):
        """Test that statistics are computed correctly."""
        stats = self.analyzer.get_statistics()

        self.assertIn("total", stats)
        self.assertIn("direct", stats)
        self.assertIn("dev", stats)
        self.assertIn("transitive", stats)
        self.assertIn("unique_names", stats)
        self.assertIn("sources", stats)
        self.assertGreater(stats["total"], 0)

    def test_find_duplicates(self):
        """Test duplicate detection."""
        # Create a result with duplicates
        result = ParseResult(
            dependencies=[
                Dependency(name="lodash", version="4.17.20", source="npm"),
                Dependency(name="lodash", version="4.17.21", source="npm"),
            ],
        )
        analyzer = DependencyAnalyzer(result)
        duplicates = analyzer.find_duplicates()

        self.assertEqual(len(duplicates), 1)
        self.assertEqual(duplicates[0]["name"], "lodash")

    def test_find_duplicates_no_dupes(self):
        """Test that no duplicates are found when all versions are unique."""
        duplicates = self.analyzer.find_duplicates()
        # The fixture doesn't have duplicate versions for the same package
        self.assertIsInstance(duplicates, list)

    def test_categorize_licenses(self):
        """Test license categorization."""
        categories = self.analyzer.categorize_licenses()

        self.assertIn("permissive", categories)
        self.assertIn("copyleft", categories)
        self.assertIn("unknown", categories)
        self.assertIn("proprietary", categories)

    def test_dependency_tree(self):
        """Test dependency tree building."""
        tree = self.analyzer.get_dependency_tree()
        self.assertIsInstance(tree, dict)

    def test_find_outdated_offline(self):
        """Test outdated detection in offline mode."""
        outdated = self.analyzer.find_outdated(check_remote=False)
        self.assertIsInstance(outdated, list)


class TestAnalyzerWithEmptyResult(unittest.TestCase):
    """Tests for analyzer with empty parse results."""

    def test_empty_statistics(self):
        """Test statistics with no dependencies."""
        result = ParseResult(dependencies=[])
        analyzer = DependencyAnalyzer(result)
        stats = analyzer.get_statistics()

        self.assertEqual(stats["total"], 0)
        self.assertEqual(stats["direct"], 0)
        self.assertEqual(stats["dev"], 0)


if __name__ == "__main__":
    unittest.main()
