"""指令飞行控制处理器

处理DRC相关的所有指令：
- drc_mode_enter: 进入指令飞行控制模式
- drc_mode_exit: 退出指令飞行控制模式
- takeoff_to_point: 一键起飞
- fly_to_point: 飞向目标点
- fly_to_point_stop: 结束飞向目标点
- flight_authority_grab: 飞行控制权抢夺
- payload_authority_grab: 负载控制权抢夺
- drone_control: DRC飞行控制
- drone_emergency_stop: 无人机急停
- heart_beat: DRC心跳
- joystick_invalid_notify: Joystick控制无效通知
"""

import time

from .base_handler import BaseHandler, handler
from ..logger import get_logger

logger = get_logger("handlers.drc")


@handler("drc_mode_enter")
class DrcModeEnterHandler(BaseHandler):
    """进入指令飞行控制模式处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        osd_frequency = data.get("osd_frequency", 1)
        hsi_frequency = data.get("hsi_frequency", 1)
        
        logger.info(f"收到进入DRC模式指令: osd_frequency={osd_frequency}, hsi_frequency={hsi_frequency}")
        
        # 更新状态
        if self.state_manager:
            self.state_manager.set_drc_mode(True)
        
        return self.success_response(message)


@handler("drc_mode_exit")
class DrcModeExitHandler(BaseHandler):
    """退出指令飞行控制模式处理器"""
    
    def handle(self, message: dict) -> dict:
        logger.info("收到退出DRC模式指令")
        
        # 更新状态
        if self.state_manager:
            self.state_manager.set_drc_mode(False)
        
        return self.success_response(message)


@handler("takeoff_to_point")
class TakeoffToPointHandler(BaseHandler):
    """一键起飞处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        flight_id = data.get("flight_id", "")
        target_lat = data.get("target_latitude", 0)
        target_lon = data.get("target_longitude", 0)
        target_height = data.get("target_height", 0)
        max_speed = data.get("max_speed", 12)
        
        logger.info(
            f"收到一键起飞指令: flight_id={flight_id}, "
            f"target=({target_lat}, {target_lon}, {target_height})"
        )
        
        # 更新状态
        if self.state_manager:
            self.state_manager.set_drone_flying(True)
            self.state_manager.set_cover_state(True)
            self.state_manager.set_drone_in_dock(False)
        
        return self.success_response(message)


@handler("fly_to_point")
class FlyToPointHandler(BaseHandler):
    """飞向目标点处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        fly_to_id = data.get("fly_to_id", "")
        max_speed = data.get("max_speed", 12)
        points = data.get("points", [])
        
        if points:
            point = points[0]
            logger.info(
                f"收到飞向目标点指令: fly_to_id={fly_to_id}, "
                f"target=({point.get('latitude')}, {point.get('longitude')}, {point.get('height')})"
            )
        
        return self.success_response(message)


@handler("fly_to_point_stop")
class FlyToPointStopHandler(BaseHandler):
    """结束飞向目标点处理器"""
    
    def handle(self, message: dict) -> dict:
        logger.info("收到结束飞向目标点指令")
        
        return self.success_response(message)


@handler("flight_authority_grab")
class FlightAuthorityGrabHandler(BaseHandler):
    """飞行控制权抢夺处理器"""
    
    def handle(self, message: dict) -> dict:
        logger.info("收到飞行控制权抢夺指令")
        
        return self.success_response(message)


@handler("payload_authority_grab")
class PayloadAuthorityGrabHandler(BaseHandler):
    """负载控制权抢夺处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        payload_index = data.get("payload_index", "")
        
        logger.info(f"收到负载控制权抢夺指令: payload_index={payload_index}")
        
        return self.success_response(message)


@handler("drone_control")
class DroneControlHandler(BaseHandler):
    """DRC飞行控制处理器
    
    处理实时飞行控制指令，包含速度和方向控制。
    """
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        seq = data.get("seq", 0)
        x = data.get("x", 0)  # 前后速度
        y = data.get("y", 0)  # 左右速度
        h = data.get("h", 0)  # 上下速度
        w = data.get("w", 0)  # 角速度
        
        logger.debug(f"收到飞行控制指令: seq={seq}, x={x}, y={y}, h={h}, w={w}")
        
        # DRC消息使用简化格式
        return {
            "method": "drone_control",
            "data": {
                "result": 0,
                "output": {
                    "seq": seq
                }
            }
        }


@handler("drone_emergency_stop")
class DroneEmergencyStopHandler(BaseHandler):
    """无人机急停处理器"""
    
    def handle(self, message: dict) -> dict:
        logger.warning("收到无人机急停指令！")
        
        # 更新状态：停止飞行
        if self.state_manager:
            self.state_manager.update_drone_state(
                horizontal_speed=0,
                vertical_speed=0,
            )
        
        # DRC消息使用简化格式
        return {
            "method": "drone_emergency_stop",
            "data": {
                "result": 0
            }
        }


@handler("heart_beat")
class HeartBeatHandler(BaseHandler):
    """DRC心跳处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        seq = data.get("seq", 0)
        timestamp = data.get("timestamp", int(time.time() * 1000))
        
        logger.debug(f"收到心跳: seq={seq}")
        
        # 心跳回复
        return {
            "method": "heart_beat",
            "data": {
                "seq": seq,
                "timestamp": timestamp
            }
        }


@handler("joystick_invalid_notify")
class JoystickInvalidNotifyHandler(BaseHandler):
    """Joystick控制无效通知处理器
    
    这是一个事件通知，通常不需要回复，但我们仍然处理它。
    """
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        reason = data.get("reason", 0)
        
        reason_map = {
            0: "遥控器失联",
            1: "低电量返航",
            2: "低电量降落",
            3: "靠近限飞区",
            4: "遥控器夺权",
        }
        
        logger.warning(f"Joystick控制无效: {reason_map.get(reason, '未知原因')}")
        
        # 通知类消息可能不需要回复，返回None或简单确认
        return self.success_response(message)
