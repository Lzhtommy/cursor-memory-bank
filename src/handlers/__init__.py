"""指令处理器模块

导入所有处理器以触发装饰器注册。
"""

from .base_handler import BaseHandler, handler, get_handler_registry, get_registered_methods

# 导入所有处理器模块以触发注册
from . import flight_task_handlers
from . import drc_handlers
from . import payload_handlers
from . import other_handlers

__all__ = [
    "BaseHandler",
    "handler",
    "get_handler_registry",
    "get_registered_methods",
]
