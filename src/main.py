#!/usr/bin/env python
"""Mock Nest 主程序

模拟无人机机巢MQTT设备，支持：
- 接收和回复所有Cloud API定义的指令
- 定时上报OSD数据
"""

import argparse
import signal
import sys
import time
from typing import Optional

from .config import load_config, Config
from .logger import setup_logging, get_logger
from .mqtt_client import MQTTClient
from .message_router import MessageRouter
from .state_manager import StateManager
from .osd_generator import OSDGenerator
from .scheduler import SyncOSDScheduler

# 导入处理器以触发注册
from . import handlers

logger = get_logger("main")


class MockNest:
    """Mock Nest 主应用类"""
    
    def __init__(self, config: Config):
        """初始化Mock Nest
        
        Args:
            config: 配置对象
        """
        self.config = config
        
        # 初始化状态管理器
        self.state_manager = StateManager(
            gateway_sn=config.device.gateway_sn,
            drone_sn=config.device.drone_sn,
        )
        
        # 初始化消息路由器
        self.router = MessageRouter(
            gateway_sn=config.device.gateway_sn,
            state_manager=self.state_manager,
        )
        
        # 初始化MQTT客户端
        self.mqtt_client = MQTTClient(
            mqtt_config=config.mqtt,
            device_config=config.device,
            on_message_callback=self.router.route,
        )
        
        # 初始化OSD生成器和调度器
        self.osd_generator = OSDGenerator(
            state_manager=self.state_manager,
            gateway_sn=config.device.gateway_sn,
        )
        
        self.scheduler = SyncOSDScheduler(
            osd_generator=self.osd_generator,
            publish_callback=self.mqtt_client.publish_event,
            frequency=config.osd.frequency,
        )
        
        self._running = False
    
    def start(self) -> bool:
        """启动Mock Nest
        
        Returns:
            bool: 是否启动成功
        """
        logger.info("=" * 60)
        logger.info("Mock Nest 启动中...")
        logger.info("=" * 60)
        
        # 显示配置信息
        logger.info(f"MQTT Broker: {self.config.mqtt.broker}:{self.config.mqtt.port}")
        logger.info(f"Gateway SN: {self.config.device.gateway_sn}")
        logger.info(f"Drone SN: {self.config.device.drone_sn}")
        logger.info(f"OSD频率: {self.config.osd.frequency}Hz")
        logger.info(f"已注册处理器: {len(self.router.get_registered_methods())}个")
        
        # 连接MQTT
        if not self.mqtt_client.connect():
            logger.error("MQTT连接失败，无法启动")
            return False
        
        # 启动OSD调度器
        self.scheduler.start()
        
        self._running = True
        logger.info("Mock Nest 已启动")
        logger.info("=" * 60)
        
        return True
    
    def stop(self) -> None:
        """停止Mock Nest"""
        if not self._running:
            return
        
        logger.info("Mock Nest 正在停止...")
        
        # 停止OSD调度器
        self.scheduler.stop()
        
        # 断开MQTT
        self.mqtt_client.disconnect()
        
        self._running = False
        logger.info("Mock Nest 已停止")
    
    def run_forever(self) -> None:
        """运行直到收到停止信号"""
        try:
            while self._running:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("收到中断信号")
        finally:
            self.stop()


def main() -> int:
    """主入口函数
    
    Returns:
        int: 退出码
    """
    # 解析命令行参数
    parser = argparse.ArgumentParser(
        description="Mock Nest - 无人机机巢MQTT Mock",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "-c", "--config",
        type=str,
        help="配置文件路径（默认: config/config.yaml）",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="启用详细日志",
    )
    parser.add_argument(
        "--list-handlers",
        action="store_true",
        help="列出所有已注册的处理器",
    )
    
    args = parser.parse_args()
    
    # 加载配置
    try:
        config = load_config(args.config)
    except FileNotFoundError as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"配置加载失败: {e}", file=sys.stderr)
        return 1
    
    # 如果启用详细日志，覆盖配置
    if args.verbose:
        config.logging.level = "DEBUG"
    
    # 设置日志
    setup_logging(config.logging)
    
    # 如果只是列出处理器
    if args.list_handlers:
        from .handlers import get_registered_methods
        methods = get_registered_methods()
        print(f"已注册 {len(methods)} 个处理器:")
        for method in sorted(methods):
            print(f"  - {method}")
        return 0
    
    # 创建并启动应用
    app = MockNest(config)
    
    # 设置信号处理
    def signal_handler(sig, frame):
        logger.info(f"收到信号 {sig}")
        app.stop()
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # 启动
    if not app.start():
        return 1
    
    # 运行
    app.run_forever()
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
