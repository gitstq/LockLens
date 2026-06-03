"""Parser for Maven pom.xml files.

Handles the Maven POM XML format.
pom.xml files define project dependencies using XML structure.
This parser extracts dependency information from the XML.
"""

import re
from typing import Dict, List, Optional, Tuple
from xml.etree import ElementTree as ET

from locklens.parsers import BaseParser, Dependency, ParseResult


class MavenParser(BaseParser):
    """Parser for Maven pom.xml files.

    Handles the XML-based POM format with dependency management,
    profiles, and properties.
    """

    file_type = "maven"
    file_patterns = ["pom.xml"]

    def parse(self, file_path: str) -> ParseResult:
        """Parse a Maven pom.xml file.

        Args:
            file_path: Path to the pom.xml file.

        Returns:
            ParseResult with extracted dependencies.
        """
        content = self._read_file(file_path)
        result = ParseResult(
            lock_file_type=self.file_type,
            lock_file_path=file_path,
        )

        try:
            root = ET.fromstring(content)
        except ET.ParseError as e:
            result.errors.append(f"Invalid XML: {e}")
            return result

        # Handle namespace
        ns = ""
        m = re.match(r'\{(.+)\}', root.tag)
        if m:
            ns = "{" + m.group(1) + "}"

        # Extract metadata
        group_id = self._find_text(root, f"{ns}groupId")
        artifact_id = self._find_text(root, f"{ns}artifactId")
        version = self._find_text(root, f"{ns}version")
        result.metadata["groupId"] = group_id or ""
        result.metadata["artifactId"] = artifact_id or ""
        result.metadata["version"] = version or ""

        # Extract properties for variable substitution
        properties = self._extract_properties(root, ns)

        # Parse dependencies
        deps_section = root.find(f"{ns}dependencies")
        if deps_section is not None:
            for dep_elem in deps_section.findall(f"{ns}dependency"):
                dep = self._parse_dependency(dep_elem, ns, properties, is_dev=False)
                if dep:
                    result.dependencies.append(dep)

        # Parse dependency management
        dep_mgmt = root.find(f"{ns}dependencyManagement")
        if dep_mgmt is not None:
            mgmt_deps = dep_mgmt.find(f"{ns}dependencies")
            if mgmt_deps is not None:
                for dep_elem in mgmt_deps.findall(f"{ns}dependency"):
                    dep = self._parse_dependency(dep_elem, ns, properties, is_dev=False)
                    if dep:
                        dep.extras["managed"] = "true"
                        result.dependencies.append(dep)

        # Parse profiles
        profiles = root.find(f"{ns}profiles")
        if profiles is not None:
            for profile in profiles.findall(f"{ns}profile"):
                profile_deps = profile.find(f"{ns}dependencies")
                if profile_deps is not None:
                    for dep_elem in profile_deps.findall(f"{ns}dependency"):
                        dep = self._parse_dependency(dep_elem, ns, properties, is_dev=False)
                        if dep:
                            dep.extras["profile"] = self._find_text(profile, f"{ns}id") or ""
                            result.dependencies.append(dep)

        return result

    def _find_text(self, elem: ET.Element, tag: str) -> Optional[str]:
        """Find text content of a child element.

        Args:
            elem: Parent XML element.
            tag: Child element tag name.

        Returns:
            Text content or None.
        """
        child = elem.find(tag)
        if child is not None and child.text:
            return child.text.strip()
        return None

    def _extract_properties(self, root: ET.Element, ns: str) -> Dict[str, str]:
        """Extract Maven properties for variable substitution.

        Args:
            root: Root XML element.
            ns: XML namespace prefix.

        Returns:
            Dict mapping property names to values.
        """
        props: Dict[str, str] = {}
        props_section = root.find(f"{ns}properties")
        if props_section is not None:
            for child in props_section:
                tag = child.tag.replace(ns, "")
                if child.text:
                    props[tag] = child.text.strip()
        return props

    def _substitute_properties(self, value: str, properties: Dict[str, str]) -> str:
        """Substitute Maven property references in a string.

        Replaces ${property.name} with the actual value.

        Args:
            value: String possibly containing property references.
            properties: Dict of property values.

        Returns:
            String with properties substituted.
        """
        def replacer(match):
            prop_name = match.group(1)
            return properties.get(prop_name, match.group(0))

        return re.sub(r'\$\{([^}]+)\}', replacer, value)

    def _parse_dependency(
        self, elem: ET.Element, ns: str, properties: Dict[str, str], is_dev: bool
    ) -> Optional[Dependency]:
        """Parse a single dependency XML element.

        Args:
            elem: Dependency XML element.
            ns: XML namespace prefix.
            properties: Maven properties dict.
            is_dev: Whether this is a dev dependency.

        Returns:
            Dependency object or None.
        """
        group_id = self._find_text(elem, f"{ns}groupId") or ""
        artifact_id = self._find_text(elem, f"{ns}artifactId") or ""
        version = self._find_text(elem, f"{ns}version") or ""
        scope = self._find_text(elem, f"{ns}scope") or ""
        optional = self._find_text(elem, f"{ns}optional") or ""

        if not artifact_id:
            return None

        # Substitute properties
        group_id = self._substitute_properties(group_id, properties)
        artifact_id = self._substitute_properties(artifact_id, properties)
        version = self._substitute_properties(version, properties)

        # Determine name format
        name = f"{group_id}:{artifact_id}" if group_id else artifact_id

        dep = Dependency(
            name=name,
            version=version,
            source="maven central",
            is_direct=True,
            is_dev=(scope == "test" or scope == "provided"),
        )

        if scope:
            dep.extras["scope"] = scope
        if optional and optional.lower() == "true":
            dep.extras["optional"] = "true"

        # Parse exclusions
        exclusions = elem.find(f"{ns}exclusions")
        if exclusions is not None:
            excl_list = []
            for excl in exclusions.findall(f"{ns}exclusion"):
                excl_gid = self._find_text(excl, f"{ns}groupId") or ""
                excl_aid = self._find_text(excl, f"{ns}artifactId") or ""
                excl_list.append(f"{excl_gid}:{excl_aid}")
            dep.extras["exclusions"] = ", ".join(excl_list)

        return dep
