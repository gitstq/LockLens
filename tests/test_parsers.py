"""Test suite for LockLens parsers."""

import json
import os
import unittest

from locklens.core.parser import ParserEngine
from locklens.parsers import Dependency, ParseResult


# Path to test fixtures directory
FIXTURES_DIR = os.path.join(os.path.dirname(__file__), "fixtures")


class TestNpmParser(unittest.TestCase):
    """Tests for npm package-lock.json parser."""

    def test_parse_package_lock(self):
        """Test parsing a valid package-lock.json file."""
        path = os.path.join(FIXTURES_DIR, "package-lock.json")
        result = ParserEngine.parse(path)

        self.assertIsInstance(result, ParseResult)
        self.assertEqual(result.lock_file_type, "npm")
        self.assertGreater(result.total_count, 0)

        # Check specific dependencies
        names = [d.name for d in result.dependencies]
        self.assertIn("lodash", names)
        self.assertIn("express", names)
        self.assertIn("debug", names)

    def test_dependency_structure(self):
        """Test that parsed dependencies have correct structure."""
        path = os.path.join(FIXTURES_DIR, "package-lock.json")
        result = ParserEngine.parse(path)

        for dep in result.dependencies:
            self.assertIsInstance(dep, Dependency)
            self.assertIsInstance(dep.name, str)
            self.assertIsInstance(dep.version, str)
            self.assertIsInstance(dep.source, str)
            self.assertIsInstance(dep.dependencies, list)


class TestYarnParser(unittest.TestCase):
    """Tests for Yarn yarn.lock parser."""

    def test_parse_yarn_lock(self):
        """Test parsing a valid yarn.lock file."""
        path = os.path.join(FIXTURES_DIR, "yarn.lock")
        result = ParserEngine.parse(path)

        self.assertIsInstance(result, ParseResult)
        self.assertEqual(result.lock_file_type, "yarn")
        self.assertGreater(result.total_count, 0)

        names = [d.name for d in result.dependencies]
        self.assertIn("lodash", names)
        self.assertIn("express", names)


class TestPipParser(unittest.TestCase):
    """Tests for pip requirements.txt parser."""

    def test_parse_requirements_txt(self):
        """Test parsing a valid requirements.txt file."""
        path = os.path.join(FIXTURES_DIR, "requirements.txt")
        result = ParserEngine.parse(path)

        self.assertIsInstance(result, ParseResult)
        self.assertEqual(result.lock_file_type, "pip")
        self.assertGreater(result.total_count, 0)

        names = [d.name for d in result.dependencies]
        self.assertIn("requests", names)
        self.assertIn("flask", names)
        self.assertIn("numpy", names)
        self.assertIn("pytest", names)

    def test_version_extraction(self):
        """Test that versions are correctly extracted."""
        path = os.path.join(FIXTURES_DIR, "requirements.txt")
        result = ParserEngine.parse(path)

        requests_dep = next(
            (d for d in result.dependencies if d.name == "requests"), None
        )
        self.assertIsNotNone(requests_dep)
        self.assertEqual(requests_dep.version, "2.28.2")


class TestCargoParser(unittest.TestCase):
    """Tests for Cargo.lock parser."""

    def test_parse_cargo_lock(self):
        """Test parsing a valid Cargo.lock file."""
        path = os.path.join(FIXTURES_DIR, "Cargo.lock")
        result = ParserEngine.parse(path)

        self.assertIsInstance(result, ParseResult)
        self.assertEqual(result.lock_file_type, "cargo")
        self.assertGreater(result.total_count, 0)

        names = [d.name for d in result.dependencies]
        self.assertIn("serde", names)
        self.assertIn("tokio", names)
        self.assertIn("proc-macro2", names)

    def test_dependency_chain(self):
        """Test that dependency chains are captured."""
        path = os.path.join(FIXTURES_DIR, "Cargo.lock")
        result = ParserEngine.parse(path)

        serde = next(
            (d for d in result.dependencies if d.name == "serde"), None
        )
        self.assertIsNotNone(serde)
        self.assertIn("serde_derive", serde.dependencies)


class TestGoModParser(unittest.TestCase):
    """Tests for go.sum parser."""

    def test_parse_go_sum(self):
        """Test parsing a valid go.sum file."""
        path = os.path.join(FIXTURES_DIR, "go.sum")
        result = ParserEngine.parse(path)

        self.assertIsInstance(result, ParseResult)
        self.assertEqual(result.lock_file_type, "gomod")
        self.assertGreater(result.total_count, 0)

        names = [d.name for d in result.dependencies]
        self.assertIn("github.com/gin-gonic/gin", names)
        self.assertIn("golang.org/x/net", names)


class TestParserEngine(unittest.TestCase):
    """Tests for the main ParserEngine."""

    def test_supported_formats(self):
        """Test that all expected formats are supported."""
        formats = ParserEngine.supported_formats()
        self.assertIn("package-lock.json", formats)
        self.assertIn("yarn.lock", formats)
        self.assertIn("pnpm-lock.yaml", formats)
        self.assertIn("requirements.txt", formats)
        self.assertIn("pipfile.lock", formats)
        self.assertIn("poetry.lock", formats)
        self.assertIn("gemfile.lock", formats)
        self.assertIn("cargo.lock", formats)
        self.assertIn("go.sum", formats)
        self.assertIn("composer.lock", formats)
        self.assertIn("pom.xml", formats)
        self.assertIn("build.gradle", formats)

    def test_unsupported_format(self):
        """Test that unsupported formats raise ValueError."""
        with self.assertRaises(ValueError) as ctx:
            ParserEngine.parse("/tmp/nonexistent.lock")
        self.assertIn("Unsupported", str(ctx.exception))

    def test_file_not_found(self):
        """Test that missing files raise FileNotFoundError."""
        with self.assertRaises(FileNotFoundError):
            ParserEngine.parse("/nonexistent/path/package-lock.json")

    def test_scan_directory(self):
        """Test scanning a directory for lock files."""
        results = ParserEngine.scan_directory(FIXTURES_DIR)
        self.assertGreater(len(results), 0)

        types = {r.lock_file_type for r in results}
        self.assertIn("npm", types)
        self.assertIn("yarn", types)
        self.assertIn("pip", types)
        self.assertIn("cargo", types)
        self.assertIn("gomod", types)


class TestDependency(unittest.TestCase):
    """Tests for the Dependency dataclass."""

    def test_to_dict(self):
        """Test Dependency to_dict conversion."""
        dep = Dependency(
            name="test-pkg",
            version="1.0.0",
            source="npm",
            license="MIT",
            dependencies=["child1", "child2"],
            is_direct=True,
            is_dev=False,
        )

        d = dep.to_dict()
        self.assertEqual(d["name"], "test-pkg")
        self.assertEqual(d["version"], "1.0.0")
        self.assertEqual(d["source"], "npm")
        self.assertEqual(d["license"], "MIT")
        self.assertEqual(d["dependencies"], ["child1", "child2"])
        self.assertTrue(d["is_direct"])
        self.assertFalse(d["is_dev"])


class TestParseResult(unittest.TestCase):
    """Tests for the ParseResult dataclass."""

    def test_to_dict(self):
        """Test ParseResult to_dict conversion."""
        result = ParseResult(
            lock_file_type="npm",
            lock_file_path="/test/package-lock.json",
            metadata={"lockfileVersion": "3"},
            dependencies=[
                Dependency(name="lodash", version="4.17.21", source="npm"),
            ],
        )

        d = result.to_dict()
        self.assertEqual(d["lock_file_type"], "npm")
        self.assertEqual(len(d["dependencies"]), 1)

    def test_counts(self):
        """Test dependency count properties."""
        result = ParseResult(
            dependencies=[
                Dependency(name="a", version="1.0", is_direct=True, is_dev=False),
                Dependency(name="b", version="1.0", is_direct=False, is_dev=True),
                Dependency(name="c", version="1.0", is_direct=False, is_dev=False),
            ],
        )

        self.assertEqual(result.total_count, 3)
        self.assertEqual(result.direct_count, 1)
        self.assertEqual(result.dev_count, 1)


if __name__ == "__main__":
    unittest.main()
