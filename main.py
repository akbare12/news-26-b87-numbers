#!/usr/bin/env python3
"""Copy the pre-rendered entry image into the grader output directory.

Stdlib only: os, hashlib, shutil, sys. This file never renders anything
and never imports Pillow; the image is rendered at build time by gen.py
and committed as entry.png next to this file. The grader runs this file
from a different working directory with MAKEFUN_OUTPUT_DIR pointing at
an empty directory, so every path here is resolved relative to this
file, never relative to the current working directory.
"""
import hashlib
import os
import shutil
import sys

ENTRY = "entry.png"
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
MIN_BYTES = 1024


def repo_dir():
    """Directory holding this file (and entry.png)."""
    return os.path.dirname(os.path.abspath(__file__))


def source_path():
    """Absolute path of the committed entry image."""
    return os.path.join(repo_dir(), ENTRY)


def output_dir():
    """Grader output dir, or 'out' when the variable is unset."""
    value = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    if not value:
        return "out"
    return value


def output_path(outdir):
    """Absolute path of the image inside the output directory."""
    return os.path.join(outdir, ENTRY)


def sha256_hex(data):
    """Hex digest of bytes, used for the copy verification log."""
    return hashlib.sha256(data).hexdigest()


def read_source(path):
    """Read the committed image, failing loudly when it is absent."""
    if not os.path.isfile(path):
        raise FileNotFoundError("missing entry image: %s" % path)
    with open(path, "rb") as handle:
        return handle.read()


def check_png(data, path):
    """Refuse anything that is not a plausible PNG image."""
    if len(data) < MIN_BYTES:
        raise ValueError("entry image too small (%d bytes): %s" % (len(data), path))
    if not data.startswith(PNG_MAGIC):
        raise ValueError("entry image is not a PNG file: %s" % path)


def write_atomic(dst, data):
    """Write via a temp file in the same directory, then rename."""
    tmp = dst + ".tmp"
    with open(tmp, "wb") as handle:
        handle.write(data)
    os.replace(tmp, dst)


def copy_entry(verbose=True):
    """Copy entry.png to MAKEFUN_OUTPUT_DIR/entry.png and verify it.

    The copy is atomic (temp file + rename) and is read back and
    compared by digest, so a partial write can never pass silently.
    """
    src = source_path()
    data = read_source(src)
    check_png(data, src)
    outdir = output_dir()
    os.makedirs(outdir, exist_ok=True)
    dst = output_path(outdir)
    write_atomic(dst, data)
    with open(dst, "rb") as handle:
        copied = handle.read()
    if sha256_hex(copied) != sha256_hex(data):
        raise ValueError("copied image digest mismatch: %s" % dst)
    if verbose:
        print("wrote %s (%d bytes, sha256=%s)" % (dst, len(data), sha256_hex(data)))
    return dst


def fail(message, code=1):
    """Print an error to stderr and return the exit code."""
    print("main.py: %s" % message, file=sys.stderr)
    return code


def main(argv):
    """Entry point: copy the image, exit non-zero on any failure."""
    if len(argv) > 1 and argv[1] in ("-h", "--help"):
        print("usage: main.py  (copies entry.png to $MAKEFUN_OUTPUT_DIR)")
        return 0
    try:
        copy_entry()
    except (FileNotFoundError, ValueError, OSError) as exc:
        return fail(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
