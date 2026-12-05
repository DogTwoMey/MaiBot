"""实例相对路径存取工具，兼容单实例与 MAIBOT_INSTANCE_DIR 多实例部署。"""

from pathlib import Path
from typing import Optional, Union

from src.common.paths import SOURCE_ROOT, get_instance_root

PROJECT_ROOT: Path = SOURCE_ROOT


def to_stored_path(path: Union[str, Path]) -> str:
    """将实例根目录内的路径转为 POSIX 相对路径存入数据库。"""
    instance_root = get_instance_root()
    p = Path(path)
    p = (instance_root / p).resolve() if not p.is_absolute() else p.resolve()
    try:
        return p.relative_to(instance_root).as_posix()
    except ValueError:
        return str(p)


def resolve_stored_path(value: Optional[Union[str, Path]]) -> Path:
    """将数据库中存储的相对路径按当前实例根目录解析为绝对路径。"""
    instance_root = get_instance_root()
    if not value:
        return instance_root / "__missing__"
    p = Path(value)
    if not p.is_absolute():
        p = instance_root / p
    return p.resolve()
