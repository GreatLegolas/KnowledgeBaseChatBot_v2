# app/utils/file_utils.py
# Purpose: File utilities for scanning directories and validating extensions.

import os
from typing import List, Set

def list_files(directory: str, allowed_exts: Set[str]) -> List[str]:
    files = []
    for root, _, filenames in os.walk(directory):
        for name in filenames:
            ext = os.path.splitext(name)[1].lower()
            if ext in allowed_exts:
                files.append(os.path.join(root, name))
    files.sort()
    return files

def ensure_dirs(*dirs: str):
    for d in dirs:
        os.makedirs(d, exist_ok=True)