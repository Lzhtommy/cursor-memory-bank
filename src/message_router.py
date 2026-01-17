"""消息路由器模块

负责：
- 消息验证
- 根据method字段路由到对应处理器
- 错误处理
"""

import time
from typing import Dict, Optional, Any, Type

from .handlers.base_handler import BaseHandler, get_handler_registry
from .logger import get_logger

logger = get_logger("message_router")


class ValidationError(Exception):
    """消息验证错误"""
    pass


class MessageRouter:
    """消息路由器
    
    根据消息的method字段路由到对应的处理器。
    """
    
    def __init__(self, gateway_sn: str, state_manager: Optional[Any] = None):
        """初始化路由器
        
        Args:
            gateway_sn: 网关SN
            state_manager: 状态管理器实例
        """
        self.gateway_sn = gateway_sn
        self.state_manager = state_manager
        
        # 处理器实例缓存
        self._handler_instances: Dict[str, BaseHandler] = {}
        
        # 加载处理器注册表
        self._registry = get_handler_registry()
        logger.info(f"已加载 {len(self._registry)} 个处理器")
    
    def route(self, topic: str, message: dict) -> Optional[dict]:
        """路由消息到对应处理器
        
        Args:
            topic: MQTT主题
            message: 消息字典
        
        Returns:
            回复消息，如果不需要回复则返回None
        """
        try:
            # 1. 验证消息
            self._validate_message(message)
            
            # 2. 获取method
            method = message.get("method")
            
            # 3. 查找处理器
            handler = self._get_handler(method)
            
            if handler:
                # 4. 调用处理器
                logger.debug(f"处理消息: {method}")
                return handler.handle(message)
            else:
                # 5. 未知method，返回错误或忽略
                logger.warning(f"未知的method: {method}")
                return self._unknown_method_response(message)
                
        except ValidationError as e:
            logger.warning(f"消息验证失败: {e}")
            return self._error_response(message, -1, str(e))
            
        except Exception as e:
            logger.error(f"消息处理异常: {e}", exc_info=True)
            return self._error_response(message, -2, "Internal error")
    
    def _validate_message(self, message: dict) -> None:
        """验证消息格式
        
        Args:
            message: 消息字典
        
        Raises:
            ValidationError: 验证失败
        """
        # 检查必要字段
        required_fields = ["method"]
        for field in required_fields:
            if field not in message:
                raise ValidationError(f"缺少必要字段: {field}")
        
        # bid和tid对于services消息是必须的，但DRC消息可能没有
        # 这里做宽松检查，缺少时使用空字符串
    
    def _get_handler(self, method: str) -> Optional[BaseHandler]:
        """获取处理器实例
        
        Args:
            method: 方法名
        
        Returns:
            处理器实例，如果不存在返回None
        """
        # 检查缓存
        if method in self._handler_instances:
            return self._handler_instances[method]
        
        # 查找注册表
        handler_class = self._registry.get(method)
        if handler_class:
            # 创建实例并缓存
            instance = handler_class(self.gateway_sn, self.state_manager)
            self._handler_instances[method] = instance
            return instance
        
        return None
    
    def _unknown_method_response(self, message: dict) -> dict:
        """生成未知method的回复
        
        Args:
            message: 原始消息
        
        Returns:
            错误回复
        """
        return {
            "bid": message.get("bid", ""),
            "tid": message.get("tid", ""),
            "timestamp": int(time.time() * 1000),
            "method": message.get("method", ""),
            "gateway": self.gateway_sn,
            "data": {
                "result": -1,
                "error_msg": f"Unknown method: {message.get('method')}",
            }
        }
    
    def _error_response(
        self,
        message: dict,
        result_code: int,
        error_msg: str,
    ) -> dict:
        """生成错误回复
        
        Args:
            message: 原始消息
            result_code: 错误码
            error_msg: 错误信息
        
        Returns:
            错误回复
        """
        return {
            "bid": message.get("bid", ""),
            "tid": message.get("tid", ""),
            "timestamp": int(time.time() * 1000),
            "method": message.get("method", ""),
            "gateway": self.gateway_sn,
            "data": {
                "result": result_code,
                "error_msg": error_msg,
            }
        }
    
    def get_registered_methods(self) -> list:
        """获取所有已注册的method
        
        Returns:
            method列表
        """
        return list(self._registry.keys())
