"""MQTT客户端模块

负责：
- MQTT连接管理
- 主题订阅和消息接收
- 消息发布
- 自动重连机制
"""

import json
import time
from typing import Callable, Optional, Dict, Any

import paho.mqtt.client as mqtt

from .config import MQTTConfig, DeviceConfig
from .logger import get_logger

logger = get_logger("mqtt_client")


class MQTTClient:
    """MQTT客户端
    
    管理与MQTT Broker的连接，处理消息的订阅和发布。
    """
    
    def __init__(
        self,
        mqtt_config: MQTTConfig,
        device_config: DeviceConfig,
        on_message_callback: Optional[Callable[[str, dict], Optional[dict]]] = None,
    ):
        """初始化MQTT客户端
        
        Args:
            mqtt_config: MQTT配置
            device_config: 设备配置
            on_message_callback: 消息处理回调，接收(topic, payload)，返回回复消息或None
        """
        self.mqtt_config = mqtt_config
        self.device_config = device_config
        self.on_message_callback = on_message_callback
        
        self._client: Optional[mqtt.Client] = None
        self._connected = False
        self._reconnect_count = 0
        
        # 构建主题
        gateway_sn = device_config.gateway_sn
        self._topics = {
            # 订阅的下行主题
            "services": f"thing/product/{gateway_sn}/services",
            "drc_down": f"thing/product/{gateway_sn}/drc/down",
            # 发布的上行主题
            "services_reply": f"thing/product/{gateway_sn}/services_reply",
            "drc_up": f"thing/product/{gateway_sn}/drc/up",
            "events": f"thing/product/{gateway_sn}/events",
        }
    
    @property
    def is_connected(self) -> bool:
        """是否已连接"""
        return self._connected
    
    @property
    def topics(self) -> Dict[str, str]:
        """获取主题映射"""
        return self._topics.copy()
    
    def connect(self) -> bool:
        """连接到MQTT Broker
        
        Returns:
            bool: 是否连接成功
        """
        try:
            # 创建客户端（使用 MQTTv5 协议）
            self._client = mqtt.Client(
                callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
                client_id=self.mqtt_config.client_id,
                protocol=mqtt.MQTTv5,
            )
            
            # 设置认证
            if self.mqtt_config.username:
                self._client.username_pw_set(
                    self.mqtt_config.username,
                    self.mqtt_config.password,
                )
            
            # 设置回调
            self._client.on_connect = self._on_connect
            self._client.on_disconnect = self._on_disconnect
            self._client.on_message = self._on_message
            
            # 连接
            logger.info(
                f"正在连接到 MQTT Broker: {self.mqtt_config.broker}:{self.mqtt_config.port}"
            )
            self._client.connect(
                self.mqtt_config.broker,
                self.mqtt_config.port,
                self.mqtt_config.keepalive,
            )
            
            # 启动网络循环
            self._client.loop_start()
            
            # 等待连接完成
            timeout = 10
            start = time.time()
            while not self._connected and time.time() - start < timeout:
                time.sleep(0.1)
            
            if self._connected:
                logger.info("MQTT连接成功")
                return True
            else:
                logger.error("MQTT连接超时")
                return False
                
        except Exception as e:
            logger.error(f"MQTT连接失败: {e}")
            return False
    
    def disconnect(self) -> None:
        """断开MQTT连接"""
        if self._client:
            logger.info("正在断开MQTT连接...")
            self._client.loop_stop()
            self._client.disconnect()
            self._client = None
            self._connected = False
            logger.info("MQTT已断开")
    
    def publish(self, topic: str, payload: dict) -> bool:
        """发布消息
        
        Args:
            topic: 主题
            payload: 消息内容（字典，将被转为JSON）
        
        Returns:
            bool: 是否发布成功
        """
        if not self._connected or not self._client:
            logger.warning("MQTT未连接，无法发布消息")
            return False
        
        try:
            message = json.dumps(payload, ensure_ascii=False)
            result = self._client.publish(topic, message)
            
            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                logger.debug(f"消息已发布到 {topic}")
                return True
            else:
                logger.error(f"消息发布失败: {result.rc}")
                return False
                
        except Exception as e:
            logger.error(f"消息发布异常: {e}")
            return False
    
    def publish_reply(self, original_topic: str, response: dict) -> bool:
        """发布回复消息
        
        根据原始主题自动确定回复主题。
        
        Args:
            original_topic: 原始消息的主题
            response: 回复内容
        
        Returns:
            bool: 是否发布成功
        """
        # 确定回复主题
        if "services" in original_topic and "reply" not in original_topic:
            reply_topic = self._topics["services_reply"]
        elif "drc/down" in original_topic:
            reply_topic = self._topics["drc_up"]
        else:
            logger.warning(f"无法确定回复主题: {original_topic}")
            return False
        
        return self.publish(reply_topic, response)
    
    def publish_event(self, event: dict) -> bool:
        """发布事件消息（如OSD）
        
        Args:
            event: 事件内容
        
        Returns:
            bool: 是否发布成功
        """
        return self.publish(self._topics["events"], event)
    
    def _on_connect(
        self,
        client: mqtt.Client,
        userdata: Any,
        flags: mqtt.ConnectFlags,
        reason_code: mqtt.ReasonCode,
        properties: Optional[mqtt.Properties] = None,
    ) -> None:
        """连接成功回调"""
        if reason_code == mqtt.MQTT_ERR_SUCCESS:
            self._connected = True
            self._reconnect_count = 0
            logger.info(f"已连接到MQTT Broker")
            
            # 订阅主题
            self._subscribe_topics()
        else:
            logger.error(f"MQTT连接失败: {reason_code}")
    
    def _on_disconnect(
        self,
        client: mqtt.Client,
        userdata: Any,
        disconnect_flags: mqtt.DisconnectFlags,
        reason_code: mqtt.ReasonCode,
        properties: Optional[mqtt.Properties] = None,
    ) -> None:
        """断开连接回调"""
        self._connected = False
        logger.warning(f"MQTT连接断开: {reason_code}")
        
        # 尝试重连
        if self._reconnect_count < self.mqtt_config.max_reconnect_attempts:
            self._reconnect_count += 1
            logger.info(
                f"尝试重连 ({self._reconnect_count}/{self.mqtt_config.max_reconnect_attempts})..."
            )
    
    def _on_message(
        self,
        client: mqtt.Client,
        userdata: Any,
        message: mqtt.MQTTMessage,
    ) -> None:
        """消息接收回调"""
        topic = message.topic
        
        try:
            # 解析JSON消息
            payload = json.loads(message.payload.decode("utf-8"))
            logger.debug(f"收到消息 [{topic}]: method={payload.get('method', 'unknown')}")
            
            # 调用消息处理回调
            if self.on_message_callback:
                response = self.on_message_callback(topic, payload)
                
                # 如果有回复，发布回复消息
                if response:
                    self.publish_reply(topic, response)
                    
        except json.JSONDecodeError as e:
            logger.error(f"JSON解析失败: {e}")
        except Exception as e:
            logger.error(f"消息处理异常: {e}")
    
    def _subscribe_topics(self) -> None:
        """订阅下行主题"""
        topics = [
            self._topics["services"],
            self._topics["drc_down"],
        ]
        
        for topic in topics:
            result = self._client.subscribe(topic)
            if result[0] == mqtt.MQTT_ERR_SUCCESS:
                logger.info(f"已订阅主题: {topic}")
            else:
                logger.error(f"订阅主题失败: {topic}")
