"""为 audiotools 库打兼容性补丁，修复 torch.distributed.ReduceOp 缺失问题。

用法:
    python patch_venv.py
"""
import os
import sys

# 定位 audiotools 的安装路径
try:
    import audiotools
    target = os.path.join(os.path.dirname(audiotools.__file__), "ml", "decorators.py")
except ImportError:
    print("❌ audiotools 未安装，跳过补丁")
    sys.exit(0)

with open(target, "r", encoding="utf-8") as f:
    content = f.read()

old = "import torch\nimport torch.distributed as dist"
new = """import torch
try:
    import torch.distributed as dist
    _dist_available = hasattr(dist, 'ReduceOp')
except (ImportError, AttributeError):
    import torch.distributed as dist
    _dist_available = False

if not _dist_available:
    class _ReduceOp:
        AVG = "average"
        SUM = "sum"
    dist.ReduceOp = _ReduceOp"""

if old in content and "dist.ReduceOp = _ReduceOp" not in content:
    content = content.replace(old, new, 1)
    with open(target, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"✅ 补丁已应用到: {target}")
else:
    print("ℹ️  补丁已存在或文件不匹配，跳过")
