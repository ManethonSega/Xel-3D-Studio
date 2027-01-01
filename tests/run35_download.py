"""Offline regression for first-run Blender setup on Linux."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "packaging"))
import install

BLENDER = next(p for p in install.PACKAGES if p[0].startswith("blender-"))


class Installer(unittest.TestCase):
    def fetch(self, package, failures, content=b"release"):
        name, url, _ = package
        self.urls = []

        def retrieve(source, target):
            self.urls.append(source)
            if len(self.urls) <= failures:
                raise HTTPError(source, 403, "Forbidden", {}, None)
            target.write_bytes(content)

        with tempfile.TemporaryDirectory() as tmp, patch("urllib.request.urlretrieve", retrieve):
            install.download(name, url, hashlib.sha256(b"release").hexdigest(), Path(tmp)/"artifact")

    def test_primary(self):
        self.fetch(BLENDER, 0)
        self.assertEqual(self.urls, [BLENDER[1]])

    def test_same_release_on_mirrors(self):
        self.fetch(BLENDER, 2)
        self.assertEqual(len(self.urls), 3)
        for url in self.urls[1:]:
            self.assertTrue(url.endswith("/blender/release/" + BLENDER[1].split("/release/")[1]))

    def test_integrity(self):
        for failures in range(3):
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                self.fetch(BLENDER, failures, b"wrong bytes")
            self.assertEqual(len(self.urls), failures+1)

    def test_propagate_outage(self):
        with self.assertRaises(HTTPError):
            self.fetch(BLENDER, 3)
        with self.assertRaises(HTTPError):
            self.fetch(install.PYTHON, 1)
        self.assertEqual(self.urls, [install.PYTHON[1]])

    def test_runtime(self):
        self.fetch(next(p for p in install.PACKAGES if p[0] == "runtime"), 1)
        self.assertTrue(self.urls[-1].startswith("https://snapshot.debian.org/"))


if __name__ == "__main__":
    unittest.main()
