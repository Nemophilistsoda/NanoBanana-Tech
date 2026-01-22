#!/usr/bin/env python3
"""NanoBanana Tech CLI 入口脚本"""

import sys
from pathlib import Path

# 添加 src 到路径
src_path = Path(__file__).parent.parent / "src"
sys.path.insert(0, str(src_path))

from nanobanana_tech.cli import cli

if __name__ == "__main__":
    cli()
