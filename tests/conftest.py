"""pytest配置和fixtures"""

import pytest
from unittest.mock import Mock, AsyncMock

import sys
from pathlib import Path

# 添加src目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))


@pytest.fixture
def mqtt_config():
    """MQTT配置fixture"""
    return {
        "broker": "test.mqtt.com",
        "port": 1883,
        "username": "test_user",
        "password": "test_pass",
        "client_id": "test_client",
        "keepalive": 60,
    }


@pytest.fixture
def device_config():
    """设备配置fixture"""
    return {
        "gateway_sn": "TEST_GATEWAY_SN",
        "drone_sn": "TEST_DRONE_SN",
    }


@pytest.fixture
def sample_service_message():
    """示例服务消息fixture"""
    return {
        "bid": "test-bid-001",
        "tid": "test-tid-001",
        "timestamp": 1715693761421,
        "method": "flighttask_prepare",
        "gateway": "TEST_GATEWAY_SN",
        "data": {
            "flight_id": "test-flight-001",
            "execute_time": "1715693761357",
            "task_type": 0,
            "wayline_type": 0,
            "file": {
                "url": "http://test.com/test.aut",
                "fingerprint": "test-md5"
            },
            "rth_altitude": 100,
            "exit_wayline_when_rc_lost": 0
        }
    }


@pytest.fixture
def sample_drc_message():
    """示例DRC消息fixture"""
    return {
        "bid": "test-bid-002",
        "tid": "test-tid-002",
        "timestamp": 1654070968655,
        "method": "drc_mode_enter",
        "gateway": "TEST_GATEWAY_SN",
        "data": {
            "osd_frequency": 10,
            "hsi_frequency": 1,
            "mqtt_broker": {
                "address": "mqtt.test.com:8883",
                "client_id": "test_client",
                "enable_tls": True,
                "expire_time": 1672744922,
                "password": "test_password",
                "username": "test_username"
            }
        }
    }


@pytest.fixture
def mock_mqtt_client():
    """Mock MQTT客户端fixture"""
    client = Mock()
    client.connect = Mock()
    client.subscribe = Mock()
    client.publish = Mock()
    client.disconnect = Mock()
    client.loop_start = Mock()
    client.loop_stop = Mock()
    return client


@pytest.fixture
def mock_state_manager():
    """Mock状态管理器fixture"""
    from state_manager import DockState, DroneState
    
    manager = Mock()
    manager.gateway_sn = "TEST_GATEWAY_SN"
    manager.get_dock_state = Mock(return_value=DockState())
    manager.get_drone_state = Mock(return_value=DroneState())
    manager.update_dock_state = Mock()
    manager.update_drone_state = Mock()
    manager.set_flight_task_step = Mock()
    manager.set_drc_mode = Mock()
    manager.set_drone_position = Mock()
    manager.set_gimbal_angle = Mock()
    return manager
