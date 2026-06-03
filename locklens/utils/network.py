"""HTTP utilities for registry API checks.

Provides lightweight HTTP client functionality using only the Python standard library.
Used for checking latest package versions and security vulnerability data.
"""

import json
import ssl
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, Optional


# Default timeout for HTTP requests (seconds)
DEFAULT_TIMEOUT = 10

# User-Agent header for all requests
USER_AGENT = "LockLens/1.0.0 (https://github.com/locklens)"


def _create_ssl_context() -> ssl.SSLContext:
    """Create a default SSL context for HTTPS connections.

    Returns:
        SSL context with default system CA certificates.
    """
    try:
        ctx = ssl.create_default_context()
        return ctx
    except Exception:
        # Fallback for systems without proper CA certificates
        ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        return ctx


def http_get(
    url: str,
    params: Optional[Dict[str, str]] = None,
    headers: Optional[Dict[str, str]] = None,
    timeout: int = DEFAULT_TIMEOUT,
) -> Optional[Dict[str, Any]]:
    """Perform an HTTP GET request and return parsed JSON response.

    Args:
        url: The URL to request.
        params: Optional query parameters.
        headers: Optional additional headers.
        timeout: Request timeout in seconds.

    Returns:
        Parsed JSON response as dict, or None if request failed.
    """
    if params:
        query_string = urllib.parse.urlencode(params)
        url = f"{url}?{query_string}"

    req_headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/json",
    }
    if headers:
        req_headers.update(headers)

    req = urllib.request.Request(url, headers=req_headers, method="GET")

    try:
        ctx = _create_ssl_context()
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            body = resp.read().decode("utf-8")
            if body:
                return json.loads(body)
            return None
    except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError, OSError, ValueError):
        return None


def http_get_text(
    url: str,
    headers: Optional[Dict[str, str]] = None,
    timeout: int = DEFAULT_TIMEOUT,
) -> Optional[str]:
    """Perform an HTTP GET request and return raw text response.

    Args:
        url: The URL to request.
        headers: Optional additional headers.
        timeout: Request timeout in seconds.

    Returns:
        Raw response text, or None if request failed.
    """
    req_headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/plain",
    }
    if headers:
        req_headers.update(headers)

    req = urllib.request.Request(url, headers=req_headers, method="GET")

    try:
        ctx = _create_ssl_context()
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            return resp.read().decode("utf-8")
    except (urllib.error.URLError, urllib.error.HTTPError, OSError, ValueError):
        return None


def fetch_npm_latest(pkg_name: str) -> Optional[str]:
    """Fetch the latest version of an npm package from the npm registry.

    Args:
        pkg_name: The npm package name.

    Returns:
        Latest version string, or None if unavailable.
    """
    data = http_get(f"https://registry.npmjs.org/{pkg_name}/latest")
    if data and "version" in data:
        return str(data["version"])
    return None


def fetch_pypi_latest(pkg_name: str) -> Optional[str]:
    """Fetch the latest version of a PyPI package.

    Args:
        pkg_name: The PyPI package name.

    Returns:
        Latest version string, or None if unavailable.
    """
    data = http_get(f"https://pypi.org/pypi/{pkg_name}/json")
    if data and "info" in data and "version" in data["info"]:
        return str(data["info"]["version"])
    return None


def fetch_rubygems_latest(gem_name: str) -> Optional[str]:
    """Fetch the latest version of a RubyGem.

    Args:
        gem_name: The gem name.

    Returns:
        Latest version string, or None if unavailable.
    """
    data = http_get(f"https://rubygems.org/api/v1/gems/{gem_name}.json")
    if data and "version" in data:
        return str(data["version"])
    return None


def fetch_crate_latest(crate_name: str) -> Optional[str]:
    """Fetch the latest version of a Rust crate from crates.io.

    Args:
        crate_name: The crate name.

    Returns:
        Latest version string, or None if unavailable.
    """
    data = http_get(f"https://crates.io/api/v1/crates/{crate_name}")
    if data and "crate" in data and "max_version" in data["crate"]:
        return str(data["crate"]["max_version"])
    return None


def fetch_go_latest(module_path: str) -> Optional[str]:
    """Fetch the latest version of a Go module from the Go proxy.

    Args:
        module_path: The Go module path.

    Returns:
        Latest version string, or None if unavailable.
    """
    text = http_get_text(f"https://proxy.golang.org/{module_path}/@latest")
    if text:
        try:
            info = json.loads(text)
            return str(info.get("Version", ""))
        except (json.JSONDecodeError, KeyError):
            pass
    return None


def fetch_packagist_latest(pkg_name: str) -> Optional[str]:
    """Fetch the latest version of a PHP Composer package from Packagist.

    Args:
        pkg_name: The Composer package name (vendor/package format).

    Returns:
        Latest version string, or None if unavailable.
    """
    data = http_get(f"https://repo.packagist.org/p/{pkg_name}.json")
    if data and "package" in data and "versions" in data["package"]:
        versions = list(data["package"]["versions"].keys())
        # Filter out dev versions
        stable = [v for v in versions if not any(
            tag in v.lower() for tag in ["dev", "alpha", "beta", "rc"]
        )]
        if stable:
            return stable[-1]
        if versions:
            return versions[-1]
    return None


def fetch_maven_latest(group_id: str, artifact_id: str) -> Optional[str]:
    """Fetch the latest version of a Maven artifact from Maven Central.

    Args:
        group_id: The Maven group ID.
        artifact_id: The Maven artifact ID.

    Returns:
        Latest version string, or None if unavailable.
    """
    data = http_get(
        f"https://search.maven.org/solrsearch/select",
        params={
            "q": f"g:{group_id} AND a:{artifact_id}",
            "rows": "1",
            "wt": "json",
        },
    )
    if data and "response" in data:
        docs = data["response"].get("docs", [])
        if docs and "latestVersion" in docs[0]:
            return str(docs[0]["latestVersion"])
    return None


def check_npm_audit(pkg_name: str, version: str) -> list:
    """Check npm package for known vulnerabilities via npm audit API.

    Args:
        pkg_name: The npm package name.
        version: The package version.

    Returns:
        List of vulnerability dicts with keys: id, severity, title, url.
    """
    data = http_get(
        "https://registry.npmjs.org/-/npm/v1/security/advisories/bulk",
        timeout=15,
    )
    vulns = []
    if data:
        for adv_id, adv in data.items():
            if not isinstance(adv, dict):
                continue
            affected = adv.get("affected_versions", "")
            if pkg_name in adv.get("module_name", ""):
                vulns.append({
                    "id": adv_id,
                    "severity": adv.get("severity", "unknown"),
                    "title": adv.get("title", "Unknown vulnerability"),
                    "url": adv.get("url", ""),
                })
    return vulns


def check_osv_vulnerability(pkg_name: str, version: str, ecosystem: str) -> list:
    """Check package for known vulnerabilities via OSV.dev API.

    Args:
        pkg_name: The package name.
        version: The package version.
        ecosystem: The ecosystem (npm, pypi, rubygems, crates, etc.).

    Returns:
        List of vulnerability dicts with keys: id, severity, summary, url.
    """
    payload = {
        "version": version,
        "package": {
            "name": pkg_name,
            "ecosystem": ecosystem,
        },
    }
    req_data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        "https://api.osv.dev/v1/query",
        data=req_data,
        headers={
            "User-Agent": USER_AGENT,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        ctx = _create_ssl_context()
        with urllib.request.urlopen(req, timeout=DEFAULT_TIMEOUT, context=ctx) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, json.JSONDecodeError, OSError, ValueError):
        return []

    vulns = []
    for vuln in data.get("vulns", []):
        severity = "unknown"
        if vuln.get("severity"):
            for s in vuln["severity"]:
                severity = s.get("score", "unknown")
                break
        vulns.append({
            "id": vuln.get("id", ""),
            "severity": severity,
            "summary": vuln.get("summary", "Unknown vulnerability"),
            "url": vuln.get("details", ""),
        })
    return vulns


def fetch_npm_license(pkg_name: str, version: str) -> Optional[str]:
    """Fetch the license of an npm package.

    Args:
        pkg_name: The npm package name.
        version: The package version.

    Returns:
        License string or None.
    """
    data = http_get(f"https://registry.npmjs.org/{pkg_name}/{version}")
    if data and "license" in data:
        lic = data["license"]
        if isinstance(lic, dict):
            return lic.get("type", "Unknown")
        return str(lic)
    return None


def fetch_pypi_license(pkg_name: str) -> Optional[str]:
    """Fetch the license of a PyPI package.

    Args:
        pkg_name: The PyPI package name.

    Returns:
        License string or None.
    """
    data = http_get(f"https://pypi.org/pypi/{pkg_name}/json")
    if data and "info" in data:
        return data["info"].get("license") or data["info"].get("license_expression")
    return None


def fetch_rubygems_license(gem_name: str) -> Optional[str]:
    """Fetch the license of a RubyGem.

    Args:
        gem_name: The gem name.

    Returns:
        License string or None.
    """
    data = http_get(f"https://rubygems.org/api/v1/gems/{gem_name}.json")
    if data and "licenses" in data:
        licenses = data["licenses"]
        if isinstance(licenses, list):
            return ", ".join(licenses)
        return str(licenses)
    return None


def fetch_crate_license(crate_name: str) -> Optional[str]:
    """Fetch the license of a Rust crate.

    Args:
        crate_name: The crate name.

    Returns:
        License string or None.
    """
    data = http_get(f"https://crates.io/api/v1/crates/{crate_name}")
    if data and "crate" in data:
        return data["crate"].get("license")
    return None
