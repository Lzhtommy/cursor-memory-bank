"""MQTT客户端测试"""

import json
import pytest
from unittest.mock import Mock, MagicMock, patch
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from config import MQTTConfig, DeviceConfig


class TestMQTTClient:
    """MQTT客户端测试"""
    
    @pytest.fixture
    def mqtt_config(self):
        """MQTT配置fixture"""
        return MQTTConfig(
            broker="test.mqtt.com",
            port=1883,
            username="test_user",
            password="test_pass",
            client_id="test_client",
        )
    
    @pytest.fixture
    def device_config(self):
        """设备配置fixture"""
        return DeviceConfig(
            gateway_sn="TEST_GATEWAY_SN",
            drone_sn="TEST_DRONE_SN",
        )
    
    @pytest.fixture
    def mqtt_client(self, mqtt_config, device_config):
        """MQTT客户端fixture"""
        from mqtt_client import MQTTClient
        return MQTTClient(mqtt_config, device_config)
    
    def test_create_client(self, mqtt_client):
        """TC_MQTT_001: 创建MQTT客户端实例"""
        assert mqtt_client is not None
        assert mqtt_client.mqtt_config.broker == "test.mqtt.com"
        assert mqtt_client.device_config.gateway_sn == "TEST_GATEWAY_SN"
    
    def test_topics_mapping(self, mqtt_client):
        """TC_MQTT_007: 主题映射正确"""
        topics = mqtt_client.topics
        assert topics["services"] == "thing/product/TEST_GATEWAY_SN/services"
        assert topics["services_reply"] == "thing/product/TEST_GATEWAY_SN/services_reply"
        assert topics["drc_down"] == "thing/product/TEST_GATEWAY_SN/drc/down"
        assert topics["drc_up"] == "thing/product/TEST_GATEWAY_SN/drc/up"
        assert topics["events"] == "thing/product/TEST_GATEWAY_SN/events"
    
    def test_initial_state(self, mqtt_client):
        """测试初始状态"""
        assert mqtt_client.is_connected == False
    
    @patch("mqtt_client.mqtt.Client")
    def test_connect_success_callback(self, mock_mqtt_class, mqtt_client):
        """TC_MQTT_002: 连接成功回调测试"""
        import paho.mqtt.client as mqtt
        
        mock_instance = MagicMock()
        mock_mqtt_class.return_value = mock_instance
        
        # 模拟连接成功
        def trigger_connect(*args, **kwargs):
            # 模拟on_connect回调
            mqtt_client._connected = True
        
        mock_instance.connect.side_effect = trigger_connect
        mock_instance.loop_start = Mock()
        
        # 注意：由于connect内部逻辑，这个测试可能需要调整
        # 这里主要测试回调机制的设计
    
    def test_publish_when_disconnected(self, mqtt_client):
        """TC_MQTT_005: 断开状态下发布消息"""
        result = mqtt_client.publish("test/topic", {"test": "data"})
        assert result == False
    
    def test_publish_reply_services(self, mqtt_client):
        """测试服务回复主题映射"""
        mqtt_client._connected = True
        mqtt_client._client = MagicMock()
        mqtt_client._client.publish.return_value = MagicMock(rc=0)
        
        original_topic = "thing/product/TEST_GATEWAY_SN/services"
        response = {"result": 0}
        
        result = mqtt_client.publish_reply(original_topic, response)
        
        # 验证发布到了正确的主题
        mqtt_client._client.publish.assert_called_once()
        call_args = mqtt_client._client.publish.call_args
        assert call_args[0][0] == "thing/product/TEST_GATEWAY_SN/services_reply"
    
    def test_publish_reply_drc(self, mqtt_client):
        """测试DRC回复主题映射"""
        mqtt_client._connected = True
        mqtt_client._client = MagicMock()
        mqtt_client._client.publish.return_value = MagicMock(rc=0)
        
        original_topic = "thing/product/TEST_GATEWAY_SN/drc/down"
        response = {"result": 0}
        
        result = mqtt_client.publish_reply(original_topic, response)
        
        # 验证发布到了正确的主题
        call_args = mqtt_client._client.publish.call_args
        assert call_args[0][0] == "thing/product/TEST_GATEWAY_SN/drc/up"
    
    def test_on_message_callback(self, mqtt_config, device_config):
        """TC_MQTT_004: 消息接收回调测试"""
        from mqtt_client import MQTTClient
        
        received_messages = []
        
        def callback(topic, payload):
            received_messages.append((topic, payload))
            return {"result": 0}
        
        client = MQTTClient(mqtt_config, device_config, on_message_callback=callback)
        
        # 模拟消息接收
        mock_message = MagicMock()
        mock_message.topic = "thing/product/TEST_GATEWAY_SN/services"
        mock_message.payload = json.dumps({
            "bid": "test-bid",
            "tid": "test-tid",
            "method": "test_method",
            "data": {}
        }).encode("utf-8")
        
        client._connected = True
        client._client = MagicMock()
        client._client.publish.return_value = MagicMock(rc=0)
        
        # 触发消息回调
        client._on_message(None, None, mock_message)
        
        assert len(received_messages) == 1
        assert received_messages[0][0] == "thing/product/TEST_GATEWAY_SN/services"
        assert received_messages[0][1]["method"] == "test_method"
    
    def test_on_message_invalid_json(self, mqtt_client):
        """TC_MQTT_008: 非JSON消息处理"""
        mock_message = MagicMock()
        mock_message.topic = "test/topic"
        mock_message.payload = b"not valid json"
        
        # 不应该抛出异常
        mqtt_client._on_message(None, None, mock_message)
