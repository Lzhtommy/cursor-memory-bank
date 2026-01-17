"""基类处理器测试"""

import pytest
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "src"))

from handlers.base_handler import BaseHandler, handler


class ConcreteHandler(BaseHandler):
    """用于测试的具体处理器实现"""
    
    def handle(self, message: dict) -> dict:
        return self.success_response(message)


class TestBaseHandler:
    """基类处理器测试"""
    
    @pytest.fixture
    def handler_instance(self):
        """处理器实例fixture"""
        return ConcreteHandler(gateway_sn="TEST_GATEWAY")
    
    def test_create_handler(self, handler_instance):
        """测试创建处理器"""
        assert handler_instance is not None
        assert handler_instance.gateway_sn == "TEST_GATEWAY"
    
    def test_success_response(self, handler_instance):
        """TC_BH_001, TC_BH_002: 创建成功回复"""
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "test_method",
            "data": {}
        }
        
        response = handler_instance.success_response(message)
        
        assert response["data"]["result"] == 0
        assert response["bid"] == "test-bid"
        assert response["tid"] == "test-tid"
        assert response["method"] == "test_method"
        assert response["gateway"] == "TEST_GATEWAY"
        assert "timestamp" in response
    
    def test_error_response(self, handler_instance):
        """TC_BH_003: 创建错误回复"""
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "test_method",
        }
        
        response = handler_instance.error_response(message, result_code=-100)
        
        assert response["data"]["result"] == -100
    
    def test_error_response_with_message(self, handler_instance):
        """错误回复包含错误信息"""
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "test_method",
        }
        
        response = handler_instance.error_response(
            message,
            result_code=-1,
            error_msg="Something went wrong"
        )
        
        assert response["data"]["error_msg"] == "Something went wrong"
    
    def test_success_response_with_output(self, handler_instance):
        """成功回复包含输出数据"""
        message = {
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "test_method",
        }
        
        response = handler_instance.success_response(
            message,
            output={"status": "ok", "data": [1, 2, 3]}
        )
        
        assert response["data"]["output"]["status"] == "ok"
        assert response["data"]["output"]["data"] == [1, 2, 3]
    
    def test_response_preserves_bid(self, handler_instance):
        """TC_BH_004: 回复包含原始bid"""
        message = {"bid": "unique-bid-123", "tid": "tid", "method": "m"}
        response = handler_instance.success_response(message)
        assert response["bid"] == "unique-bid-123"
    
    def test_response_preserves_tid(self, handler_instance):
        """TC_BH_005: 回复包含原始tid"""
        message = {"bid": "bid", "tid": "unique-tid-456", "method": "m"}
        response = handler_instance.success_response(message)
        assert response["tid"] == "unique-tid-456"
    
    def test_drc_response(self, handler_instance):
        """测试DRC回复格式"""
        message = {"method": "drone_control", "data": {"seq": 1}}
        
        response = handler_instance.drc_response(message)
        
        assert response["method"] == "drone_control"
        assert response["data"]["result"] == 0
        # DRC回复不包含bid/tid
        assert "bid" not in response
        assert "tid" not in response
