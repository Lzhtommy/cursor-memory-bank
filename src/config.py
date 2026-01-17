"""配置管理模块

负责加载和管理配置，支持：
- YAML配置文件
- 环境变量覆盖
"""

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml


@dataclass
class MQTTConfig:
    """MQTT连接配置"""
    broker: str = "localhost"
    port: int = 1883
    username: str = ""
    password: str = ""
    client_id: str = "mock-nest"
    keepalive: int = 60
    reconnect_delay: int = 5
    max_reconnect_attempts: int = 10


@dataclass
class DeviceConfig:
    """设备配置"""
    gateway_sn: str = "NM1923371002"
    drone_sn: str = "1748FEV3HMB923551024"


@dataclass
class OSDConfig:
    """OSD上报配置"""
    frequency: int = 1
    initial_latitude: float = 23.035792
    initial_longitude: float = 114.230220
    initial_height: float = 13.46


@dataclass
class LoggingConfig:
    """日志配置"""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file: Optional[str] = None


@dataclass
class Config:
    """主配置类"""
    mqtt: MQTTConfig = field(default_factory=MQTTConfig)
    device: DeviceConfig = field(default_factory=DeviceConfig)
    osd: OSDConfig = field(default_factory=OSDConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)


def _apply_env_overrides(config: Config) -> None:
    """应用环境变量覆盖配置
    
    支持的环境变量：
    - MQTT_BROKER
    - MQTT_PORT
    - MQTT_USERNAME
    - MQTT_PASSWORD
    - MQTT_CLIENT_ID
    - DEVICE_GATEWAY_SN
    - DEVICE_DRONE_SN
    - OSD_FREQUENCY
    - LOG_LEVEL
    """
    # MQTT配置
    if broker := os.environ.get("MQTT_BROKER"):
        config.mqtt.broker = broker
    if port := os.environ.get("MQTT_PORT"):
        config.mqtt.port = int(port)
    if username := os.environ.get("MQTT_USERNAME"):
        config.mqtt.username = username
    if password := os.environ.get("MQTT_PASSWORD"):
        config.mqtt.password = password
    if client_id := os.environ.get("MQTT_CLIENT_ID"):
        config.mqtt.client_id = client_id
    
    # 设备配置
    if gateway_sn := os.environ.get("DEVICE_GATEWAY_SN"):
        config.device.gateway_sn = gateway_sn
    if drone_sn := os.environ.get("DEVICE_DRONE_SN"):
        config.device.drone_sn = drone_sn
    
    # OSD配置
    if frequency := os.environ.get("OSD_FREQUENCY"):
        config.osd.frequency = int(frequency)
    
    # 日志配置
    if log_level := os.environ.get("LOG_LEVEL"):
        config.logging.level = log_level


def load_config(config_path: Optional[str] = None) -> Config:
    """加载配置
    
    Args:
        config_path: 配置文件路径，如果不指定则按以下顺序查找：
                    1. config/config.yaml
                    2. config.yaml
                    3. 使用默认配置
    
    Returns:
        Config: 配置对象
    
    Raises:
        FileNotFoundError: 指定的配置文件不存在
        yaml.YAMLError: 配置文件格式错误
    """
    config = Config()
    
    # 确定配置文件路径
    if config_path:
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"配置文件不存在: {config_path}")
    else:
        # 按优先级查找配置文件
        possible_paths = [
            Path("config/config.yaml"),
            Path("config.yaml"),
        ]
        path = None
        for p in possible_paths:
            if p.exists():
                path = p
                break
    
    # 如果找到配置文件，加载它
    if path and path.exists():
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        
        if data:
            # 解析MQTT配置
            if mqtt_data := data.get("mqtt"):
                config.mqtt = MQTTConfig(
                    broker=mqtt_data.get("broker", config.mqtt.broker),
                    port=mqtt_data.get("port", config.mqtt.port),
                    username=mqtt_data.get("username", config.mqtt.username),
                    password=mqtt_data.get("password", config.mqtt.password),
                    client_id=mqtt_data.get("client_id", config.mqtt.client_id),
                    keepalive=mqtt_data.get("keepalive", config.mqtt.keepalive),
                    reconnect_delay=mqtt_data.get("reconnect_delay", config.mqtt.reconnect_delay),
                    max_reconnect_attempts=mqtt_data.get("max_reconnect_attempts", config.mqtt.max_reconnect_attempts),
                )
            
            # 解析设备配置
            if device_data := data.get("device"):
                config.device = DeviceConfig(
                    gateway_sn=device_data.get("gateway_sn", config.device.gateway_sn),
                    drone_sn=device_data.get("drone_sn", config.device.drone_sn),
                )
            
            # 解析OSD配置
            if osd_data := data.get("osd"):
                config.osd = OSDConfig(
                    frequency=osd_data.get("frequency", config.osd.frequency),
                    initial_latitude=osd_data.get("initial_latitude", config.osd.initial_latitude),
                    initial_longitude=osd_data.get("initial_longitude", config.osd.initial_longitude),
                    initial_height=osd_data.get("initial_height", config.osd.initial_height),
                )
            
            # 解析日志配置
            if logging_data := data.get("logging"):
                config.logging = LoggingConfig(
                    level=logging_data.get("level", config.logging.level),
                    format=logging_data.get("format", config.logging.format),
                    file=logging_data.get("file", config.logging.file),
                )
    
    # 应用环境变量覆盖
    _apply_env_overrides(config)
    
    return config


# 全局配置实例（懒加载）
_config: Optional[Config] = None


def get_config() -> Config:
    """获取全局配置实例
    
    Returns:
        Config: 配置对象
    """
    global _config
    if _config is None:
        _config = load_config()
    return _config


def reset_config() -> None:
    """重置全局配置（主要用于测试）"""
    global _config
    _config = None
