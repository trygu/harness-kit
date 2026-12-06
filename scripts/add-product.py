#!/usr/bin/env python3
"""Add a product repo as a submodule under repos/, handling the file-transport opt-in.

git >= 2.38 blocks the file transport for submodules by default (a security
default), so a local-path product fails with "transport 'file' not allowed".
This wrapper adds -c protocol.file.allow=always only when the URL is local,
derives the product name from the URL when none is given, validates the name,
and reminds you to declare the product afterward.

Usage:
    scripts/add-product.py <product-url> [name] [--root DIR]

<product-url> is an https/git/ssh URL or a local path. [name] defaults to the
URL's basename minus a .git suffix. The submodule lands at repos/<name>. After
it is added, declare it in harness.json (product.paths) and fill AGENTS.md
section 5 with the product's proof — the checker does not do that for you.
"""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def needs_file_transport(url):
    """True when the URL uses git's file transport (a local path)."""
    return (url.startswith("file://") or url.startswith("/")
            or url.startswith("./") or url.startswith("../"))


def product_name(url):
    """The product name from a URL or path: the last component, minus .git."""
    cut = max(url.rfind("/"), url.rfind(":"))
    name = url[cut + 1:].rstrip("/")
    if name.endswith(".git"):
        name = name[:-4]
    return name


def validate_name(name):
    """Reject names that are not a single, safe path component."""
    if (not name.strip() or name in (".", "..") or "/" in name
            or "\\" in name or ".." in name or name.startswith("-")):
        raise ValueError(f"unsafe product name: {name!r}")
    return name


def submodule_command(url, name):
    """The git argv to add the product, with the opt-in only when needed."""
    cmd = ["git"]
    if needs_file_transport(url):
        cmd += ["-c", "protocol.file.allow=always"]
    cmd += ["submodule", "add", url, f"repos/{name}"]
    return cmd


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("url", help="product repo URL or local path")
    parser.add_argument("name", nargs="?", default=None,
                        help="product name (default: derived from the URL)")
    parser.add_argument("--root", default=None,
                        help="superproject root the submodule lands under")
    args = parser.parse_args(argv)
    root = Path(args.root) if args.root else ROOT
    if not root.is_dir():
        print(f"superproject root not found: {root}", file=sys.stderr)
        return 1
    name = args.name or product_name(args.url)
    try:
        validate_name(name)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 2
    result = subprocess.run(submodule_command(args.url, name), cwd=root)
    if result.returncode != 0:
        return result.returncode
    print(f"\nAdded repos/{name} as a submodule.")
    print("Next: declare it in harness.json (product.paths), fill AGENTS.md "
          "section 5 with the product's proof, then re-run ./init.sh.")
    return 0


if __name__ == "__main__":
    sys.exit(main())