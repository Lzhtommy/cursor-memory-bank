"""负载控制处理器

处理相机和云台相关的所有指令：
- camera_photo_take: 单拍
- camera_recording_start: 开始录像
- camera_recording_stop: 停止录像
- camera_screen_drag: 画面拖动控制
- camera_focal_length_set: 变焦
- gimbal_reset: 重置云台
- photo_storage_set: 照片存储设置
- video_storage_set: 视频存储设置
- camera_look_at: Look At
- gimbal_rotate_angle: 云台角度控制
- intelligent_point: 图传打点
"""

from .base_handler import BaseHandler, handler
from ..logger import get_logger

logger = get_logger("handlers.payload")


@handler("camera_photo_take")
class CameraPhotoTakeHandler(BaseHandler):
    """单拍处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        payload_index = data.get("payload_index", "")
        
        logger.info(f"收到拍照指令: payload_index={payload_index}")
        
        # 更新状态
        if self.state_manager:
            self.state_manager.update_drone_state(photo_state=1)
        
        return self.success_response(message)


@handler("camera_recording_start")
class CameraRecordingStartHandler(BaseHandler):
    """开始录像处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        payload_index = data.get("payload_index", "")
        
        logger.info(f"收到开始录像指令: payload_index={payload_index}")
        
        # 更新状态
        if self.state_manager:
            self.state_manager.set_camera_recording(True)
        
        return self.success_response(message)


@handler("camera_recording_stop")
class CameraRecordingStopHandler(BaseHandler):
    """停止录像处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        payload_index = data.get("payload_index", "")
        
        logger.info(f"收到停止录像指令: payload_index={payload_index}")
        
        # 更新状态
        if self.state_manager:
            self.state_manager.set_camera_recording(False)
        
        return self.success_response(message)


@handler("camera_screen_drag")
class CameraScreenDragHandler(BaseHandler):
    """画面拖动控制处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        payload_index = data.get("payload_index", "")
        locked = data.get("locked", False)
        pitch_speed = data.get("pitch_speed", 0)
        yaw_speed = data.get("yaw_speed", 0)
        
        logger.debug(
            f"收到画面拖动指令: payload_index={payload_index}, "
            f"locked={locked}, pitch_speed={pitch_speed}, yaw_speed={yaw_speed}"
        )
        
        return self.success_response(message)


@handler("camera_focal_length_set")
class CameraFocalLengthSetHandler(BaseHandler):
    """变焦处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        payload_index = data.get("payload_index", "")
        camera_type = data.get("camera_type", "zoom")
        zoom_factor = data.get("zoom_factor", 1)
        
        logger.info(
            f"收到变焦指令: payload_index={payload_index}, "
            f"camera_type={camera_type}, zoom_factor={zoom_factor}"
        )
        
        # 更新状态
        if self.state_manager:
            self.state_manager.update_drone_state(zoom_factor=zoom_factor)
        
        return self.success_response(message)


@handler("gimbal_reset")
class GimbalResetHandler(BaseHandler):
    """重置云台处理器"""
    
    # 重置模式映射
    RESET_MODES = {
        0: ("回中", 0, None),      # pitch=0
        1: ("向下", -90, None),    # pitch=-90
        2: ("偏航回中", None, 0),  # yaw=0
        3: ("向下45度", -45, None),
        101: ("向上30度", 30, None),
        102: ("向上45度", 45, None),
        103: ("向上90度", 90, None),
    }
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        payload_index = data.get("payload_index", "")
        reset_mode = data.get("reset_mode", 0)
        
        mode_info = self.RESET_MODES.get(reset_mode, ("未知", 0, 0))
        logger.info(f"收到云台重置指令: reset_mode={reset_mode}({mode_info[0]})")
        
        # 更新状态
        if self.state_manager:
            pitch, yaw = mode_info[1], mode_info[2]
            if pitch is not None:
                self.state_manager.set_gimbal_angle(pitch=pitch)
            if yaw is not None:
                self.state_manager.set_gimbal_angle(yaw=yaw)
        
        return self.success_response(message)


@handler("photo_storage_set")
class PhotoStorageSetHandler(BaseHandler):
    """照片存储设置处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        payload_index = data.get("payload_index", "")
        settings = data.get("photo_storage_settings", [])
        
        logger.info(f"收到照片存储设置指令: settings={settings}")
        
        return self.success_response(message)


@handler("video_storage_set")
class VideoStorageSetHandler(BaseHandler):
    """视频存储设置处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        payload_index = data.get("payload_index", "")
        settings = data.get("video_storage_settings", [])
        
        logger.info(f"收到视频存储设置指令: settings={settings}")
        
        return self.success_response(message)


@handler("camera_look_at")
class CameraLookAtHandler(BaseHandler):
    """Look At处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        latitude = data.get("latitude", 0)
        longitude = data.get("longitude", 0)
        height = data.get("height", 0)
        
        logger.info(f"收到LookAt指令: target=({latitude}, {longitude}, {height})")
        
        return self.success_response(message)


@handler("gimbal_rotate_angle")
class GimbalRotateAngleHandler(BaseHandler):
    """云台角度控制处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        payload_index = data.get("payload_index", "")
        pitch_angle = data.get("pitch_angle", 0)
        
        logger.info(f"收到云台角度控制指令: pitch_angle={pitch_angle}")
        
        # 更新状态
        if self.state_manager:
            self.state_manager.set_gimbal_angle(pitch=pitch_angle)
        
        return self.success_response(message)


@handler("intelligent_point")
class IntelligentPointHandler(BaseHandler):
    """图传打点处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        x = data.get("x", 0.5)
        y = data.get("y", 0.5)
        width = data.get("width", 1920)
        height = data.get("height", 1080)
        lens_type = data.get("lens_type", 0)
        req_id = data.get("req_id", 0)
        
        logger.info(
            f"收到图传打点指令: x={x}, y={y}, "
            f"resolution={width}x{height}, req_id={req_id}"
        )
        
        return self.success_response(message)
