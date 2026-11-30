# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Prints the CHANGELOG.md section of the current version (used as GitHub release notes)."""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_zip import ROOT, version  # noqa: E402


def main():
    text = open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf8").read()
    m = re.search(r"^## \[%s\][^\n]*\n(.*?)(?=^## \[|\Z)" % re.escape(version()), text, re.S | re.M)
    print(m.group(1).strip() if m else "Release %s" % version())


if __name__ == "__main__":
    main()
