"""消息路由器测试"""

import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from message_router import MessageRouter, ValidationError


class TestMessageRouter:
    """消息路由器测试"""
    
    @pytest.fixture
    def router(self):
        """路由器fixture"""
        return MessageRouter(gateway_sn="TEST_GATEWAY_SN")
    
    def test_create_router(self, router):
        """测试创建路由器"""
        assert router is not None
        assert router.gateway_sn == "TEST_GATEWAY_SN"
    
    def test_registered_handlers(self, router):
        """TC_RTR_005: 获取所有已注册处理器"""
        methods = router.get_registered_methods()
        assert isinstance(methods, list)
        assert len(methods) > 0
        
        # 验证一些核心处理器已注册
        assert "flighttask_prepare" in methods
        assert "drc_mode_enter" in methods
        assert "camera_photo_take" in methods
    
    def test_route_known_method(self, router):
        """TC_RTR_002: 路由已知method"""
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "timestamp": 1234567890,
            "method": "flighttask_prepare",
            "gateway": "TEST_GATEWAY_SN",
            "data": {
                "flight_id": "test-flight"
            }
        }
        
        response = router.route("thing/product/TEST_GATEWAY_SN/services", message)
        
        assert response is not None
        assert response["data"]["result"] == 0
        assert response["bid"] == "test-bid"
        assert response["tid"] == "test-tid"
    
    def test_route_unknown_method(self, router):
        """TC_RTR_003: 路由未知method"""
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "unknown_method",
            "data": {}
        }
        
        response = router.route("thing/product/TEST_GATEWAY_SN/services", message)
        
        assert response is not None
        assert response["data"]["result"] != 0
        assert "error_msg" in response["data"]
    
    def test_route_missing_method(self, router):
        """路由缺少method的消息"""
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "data": {}
        }
        
        response = router.route("thing/product/TEST_GATEWAY_SN/services", message)
        
        # 应该返回错误
        assert response is not None
        assert response["data"]["result"] != 0


class TestHandlerRegistration:
    """处理器注册测试"""
    
    def test_handler_decorator(self):
        """TC_RTR_001: 处理器注册装饰器测试"""
        from handlers.base_handler import handler, get_handler_registry, BaseHandler
        
        # 注册一个测试处理器
        @handler("test_method_for_registration")
        class TestHandler(BaseHandler):
            def handle(self, message):
                return self.success_response(message)
        
        registry = get_handler_registry()
        assert "test_method_for_registration" in registry
        assert registry["test_method_for_registration"] == TestHandler
