"""其他指令处理器

处理目标识别、直播等其他指令：
- target_detect_open: 开启目标识别
- target_detect_close: 关闭目标识别
- select_tracking_target: 选择锁定目标
- target_tracking_close: 退出目标锁定
- live_start_push: 开始直播
- live_stop_push: 停止直播
"""

from .base_handler import BaseHandler, handler
from ..logger import get_logger

logger = get_logger("handlers.other")


@handler("target_detect_open")
class TargetDetectOpenHandler(BaseHandler):
    """开启目标识别处理器"""
    
    AI_LENS_TYPES = {
        0: "可见光",
        1: "红外",
        2: "夜视",
    }
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        ai_lens_type = data.get("ai_lens_type", 0)
        scene_type = data.get("scene_type", 0)
        target_type_list = data.get("target_type_list", [])
        
        lens_name = self.AI_LENS_TYPES.get(ai_lens_type, "未知")
        logger.info(
            f"收到开启目标识别指令: lens={lens_name}, "
            f"scene_type={scene_type}, targets={target_type_list}"
        )
        
        return self.success_response(message)


@handler("target_detect_close")
class TargetDetectCloseHandler(BaseHandler):
    """关闭目标识别处理器"""
    
    def handle(self, message: dict) -> dict:
        logger.info("收到关闭目标识别指令")
        
        return self.success_response(message)


@handler("select_tracking_target")
class SelectTrackingTargetHandler(BaseHandler):
    """选择锁定目标处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        start_x = data.get("start_x", 0)
        start_y = data.get("start_y", 0)
        width = data.get("width", 0)
        height = data.get("height", 0)
        locked = data.get("locked", False)
        tracker_id = data.get("tracker_id", 0)
        
        logger.info(
            f"收到选择锁定目标指令: tracker_id={tracker_id}, "
            f"pos=({start_x}, {start_y}), size=({width}, {height}), locked={locked}"
        )
        
        return self.success_response(message)


@handler("target_tracking_close")
class TargetTrackingCloseHandler(BaseHandler):
    """退出目标锁定处理器"""
    
    def handle(self, message: dict) -> dict:
        logger.info("收到退出目标锁定指令")
        
        return self.success_response(message)


@handler("live_start_push")
class LiveStartPushHandler(BaseHandler):
    """开始直播处理器"""
    
    URL_TYPES = {
        1: "RTMP",
        2: "RTSP",
        3: "GB28181",
        4: "WHIP",
    }
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        url_type = data.get("url_type", 1)
        url = data.get("url", "")
        video_id = data.get("video_id", "")
        video_quality = data.get("video_quality", 2)
        video_type = data.get("video_type", "normal")
        
        type_name = self.URL_TYPES.get(url_type, "未知")
        logger.info(
            f"收到开始直播指令: type={type_name}, "
            f"video_id={video_id}, quality={video_quality}, video_type={video_type}"
        )
        
        return self.success_response(message)


@handler("live_stop_push")
class LiveStopPushHandler(BaseHandler):
    """停止直播处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        video_id = data.get("video_id", "")
        
        logger.info(f"收到停止直播指令: video_id={video_id}")
        
        return self.success_response(message)
