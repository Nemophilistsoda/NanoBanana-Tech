#!/usr/bin/env python
"""
NanoBanana Tech Web - 启动脚本
"""

import sys
from pathlib import Path

# 添加项目路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root))

def main():
    import uvicorn

    print("=" * 50)
    print("  NanoBanana Tech Web - AI论文图生成器")
    print("=" * 50)
    print()
    print("  启动中...")
    print()

    # 设置环境变量，确保Python能找到模块
    import os
    os.environ['PYTHONPATH'] = str(project_root) + os.pathsep + os.environ.get('PYTHONPATH', '')

    uvicorn.run(
        "web.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        reload_dirs=[str(project_root / "web"), str(project_root / "src")],
    )


if __name__ == "__main__":
    main()
