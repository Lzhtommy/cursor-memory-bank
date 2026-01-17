"""配置模块测试"""

import os
import pytest
import tempfile
from pathlib import Path

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from config import (
    Config,
    MQTTConfig,
    DeviceConfig,
    OSDConfig,
    LoggingConfig,
    load_config,
    get_config,
    reset_config,
)


class TestMQTTConfig:
    """MQTT配置测试"""
    
    def test_default_values(self):
        """TC_CFG_001: 测试默认配置值"""
        config = MQTTConfig()
        assert config.broker == "localhost"
        assert config.port == 1883
        assert config.username == ""
        assert config.password == ""
        assert config.client_id == "mock-nest"
        assert config.keepalive == 60
    
    def test_custom_values(self):
        """测试自定义配置值"""
        config = MQTTConfig(
            broker="mqtt.test.com",
            port=8883,
            username="user",
            password="pass",
        )
        assert config.broker == "mqtt.test.com"
        assert config.port == 8883
        assert config.username == "user"
        assert config.password == "pass"


class TestLoadConfig:
    """配置加载测试"""
    
    def test_load_default_config(self):
        """TC_CFG_001: 加载默认配置"""
        reset_config()
        config = load_config()
        assert isinstance(config, Config)
        assert isinstance(config.mqtt, MQTTConfig)
        assert isinstance(config.device, DeviceConfig)
        assert isinstance(config.osd, OSDConfig)
        assert isinstance(config.logging, LoggingConfig)
    
    def test_load_nonexistent_file(self):
        """TC_CFG_002: 加载不存在的配置文件"""
        with pytest.raises(FileNotFoundError):
            load_config("/nonexistent/path/config.yaml")
    
    def test_load_yaml_config(self):
        """测试加载YAML配置文件"""
        yaml_content = """
mqtt:
  broker: test-broker.com
  port: 8883
  username: test_user
  password: test_pass
device:
  gateway_sn: TEST_GATEWAY
  drone_sn: TEST_DRONE
osd:
  frequency: 5
logging:
  level: DEBUG
"""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", delete=False
        ) as f:
            f.write(yaml_content)
            f.flush()
            
            try:
                config = load_config(f.name)
                assert config.mqtt.broker == "test-broker.com"
                assert config.mqtt.port == 8883
                assert config.mqtt.username == "test_user"
                assert config.device.gateway_sn == "TEST_GATEWAY"
                assert config.osd.frequency == 5
                assert config.logging.level == "DEBUG"
            finally:
                os.unlink(f.name)
    
    def test_env_override(self, monkeypatch):
        """TC_CFG_003: 环境变量覆盖配置"""
        monkeypatch.setenv("MQTT_BROKER", "env-broker.com")
        monkeypatch.setenv("MQTT_PORT", "9999")
        monkeypatch.setenv("DEVICE_GATEWAY_SN", "ENV_GATEWAY")
        monkeypatch.setenv("OSD_FREQUENCY", "10")
        monkeypatch.setenv("LOG_LEVEL", "ERROR")
        
        reset_config()
        config = load_config()
        
        assert config.mqtt.broker == "env-broker.com"
        assert config.mqtt.port == 9999
        assert config.device.gateway_sn == "ENV_GATEWAY"
        assert config.osd.frequency == 10
        assert config.logging.level == "ERROR"
    
    def test_get_mqtt_config(self):
        """TC_CFG_004: 获取MQTT配置"""
        reset_config()
        config = get_config()
        
        assert config.mqtt.broker is not None
        assert config.mqtt.port > 0
        assert config.mqtt.keepalive > 0
    
    def test_get_osd_frequency(self):
        """TC_CFG_005: 获取OSD上报频率配置"""
        reset_config()
        config = get_config()
        
        assert config.osd.frequency >= 1
        assert config.osd.frequency <= 30


class TestGetConfig:
    """获取全局配置测试"""
    
    def test_singleton_pattern(self):
        """测试单例模式"""
        reset_config()
        config1 = get_config()
        config2 = get_config()
        assert config1 is config2
    
    def test_reset_config(self):
        """测试配置重置"""
        config1 = get_config()
        reset_config()
        config2 = get_config()
        # 重置后应该是新的实例
        assert config1 is not config2
