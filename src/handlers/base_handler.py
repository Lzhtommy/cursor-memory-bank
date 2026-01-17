"""处理器基类模块

定义指令处理器的统一接口和装饰器注册机制。
"""

import time
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, Callable, Type

from ..logger import get_logger

logger = get_logger("handlers")


# 全局处理器注册表
_handler_registry: Dict[str, Type["BaseHandler"]] = {}


def handler(method: str) -> Callable:
    """处理器注册装饰器
    
    使用此装饰器将处理器类注册到指定的method。
    
    Args:
        method: MQTT消息的method字段值
    
    Returns:
        装饰器函数
    
    Example:
        @handler("flighttask_prepare")
        class FlighttaskPrepareHandler(BaseHandler):
            def handle(self, message: dict) -> dict:
                return self.success_response(message)
    """
    def decorator(cls: Type["BaseHandler"]) -> Type["BaseHandler"]:
        if method in _handler_registry:
            logger.warning(f"处理器 {method} 已存在，将被覆盖")
        _handler_registry[method] = cls
        cls._method = method
        logger.debug(f"注册处理器: {method} -> {cls.__name__}")
        return cls
    return decorator


def get_handler_registry() -> Dict[str, Type["BaseHandler"]]:
    """获取处理器注册表
    
    Returns:
        处理器注册表的副本
    """
    return _handler_registry.copy()


def get_registered_methods() -> list:
    """获取所有已注册的method列表
    
    Returns:
        已注册的method列表
    """
    return list(_handler_registry.keys())


class BaseHandler(ABC):
    """处理器基类
    
    所有指令处理器必须继承此类并实现handle方法。
    """
    
    _method: str = ""  # 由装饰器设置
    
    def __init__(self, gateway_sn: str, state_manager: Optional[Any] = None):
        """初始化处理器
        
        Args:
            gateway_sn: 网关SN（机巢SN）
            state_manager: 状态管理器实例（可选）
        """
        self.gateway_sn = gateway_sn
        self.state_manager = state_manager
    
    @abstractmethod
    def handle(self, message: dict) -> dict:
        """处理消息
        
        Args:
            message: MQTT消息字典，包含bid, tid, method, data等字段
        
        Returns:
            回复消息字典
        """
        pass
    
    def success_response(
        self,
        message: dict,
        output: Optional[dict] = None,
    ) -> dict:
        """生成成功回复
        
        Args:
            message: 原始消息
            output: 可选的输出数据
        
        Returns:
            标准格式的成功回复
        """
        response = {
            "bid": message.get("bid", ""),
            "tid": message.get("tid", ""),
            "timestamp": int(time.time() * 1000),
            "method": message.get("method", ""),
            "gateway": self.gateway_sn,
            "data": {
                "result": 0,
            }
        }
        
        if output:
            response["data"]["output"] = output
        
        return response
    
    def error_response(
        self,
        message: dict,
        result_code: int = -1,
        error_msg: Optional[str] = None,
    ) -> dict:
        """生成错误回复
        
        Args:
            message: 原始消息
            result_code: 错误码（非0）
            error_msg: 错误信息
        
        Returns:
            标准格式的错误回复
        """
        response = {
            "bid": message.get("bid", ""),
            "tid": message.get("tid", ""),
            "timestamp": int(time.time() * 1000),
            "method": message.get("method", ""),
            "gateway": self.gateway_sn,
            "data": {
                "result": result_code,
            }
        }
        
        if error_msg:
            response["data"]["error_msg"] = error_msg
        
        return response
    
    def drc_response(
        self,
        message: dict,
        output: Optional[dict] = None,
    ) -> dict:
        """生成DRC回复（不含bid/tid）
        
        DRC消息格式略有不同，主要用于drone_control等实时控制指令。
        
        Args:
            message: 原始消息
            output: 可选的输出数据
        
        Returns:
            DRC格式的回复
        """
        response = {
            "method": message.get("method", ""),
            "data": {
                "result": 0,
            }
        }
        
        if output:
            response["data"]["output"] = output
        
        return response
