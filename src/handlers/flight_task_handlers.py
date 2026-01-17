"""航线管理指令处理器

处理航线相关的所有指令：
- flighttask_prepare: 下发任务
- flighttask_execute: 执行任务
- return_home: 一键返航
- flighttask_pause: 航线暂停
- flighttask_recovery: 航线恢复
- flighttask_undo: 取消任务
- return_home_cancel: 取消返航
- flight_task_poi: 兴趣点任务
- cancel_flight_task_poi: 取消兴趣点任务
"""

from .base_handler import BaseHandler, handler
from ..logger import get_logger

logger = get_logger("handlers.flight_task")


@handler("flighttask_prepare")
class FlighttaskPrepareHandler(BaseHandler):
    """下发任务处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        flight_id = data.get("flight_id", "")
        
        logger.info(f"收到航线任务准备指令: flight_id={flight_id}")
        
        # 更新状态：进入准备状态
        if self.state_manager:
            self.state_manager.set_flight_task_step(5)  # 准备状态
        
        return self.success_response(message)


@handler("flighttask_execute")
class FlighttaskExecuteHandler(BaseHandler):
    """执行任务处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        flight_id = data.get("flight_id", "")
        
        logger.info(f"收到航线任务执行指令: flight_id={flight_id}")
        
        # 更新状态：开始执行
        if self.state_manager:
            self.state_manager.set_flight_task_step(20)  # 触发执行航线
            self.state_manager.set_cover_state(True)  # 开盖
            self.state_manager.set_drone_in_dock(False)  # 无人机离巢
        
        return self.success_response(message)


@handler("return_home")
class ReturnHomeHandler(BaseHandler):
    """一键返航处理器"""
    
    def handle(self, message: dict) -> dict:
        logger.info("收到一键返航指令")
        
        # 更新状态
        if self.state_manager:
            self.state_manager.set_flight_task_step(22)  # 返航
        
        return self.success_response(
            message,
            output={"status": "in_progress"}
        )


@handler("flighttask_pause")
class FlighttaskPauseHandler(BaseHandler):
    """航线暂停处理器"""
    
    def handle(self, message: dict) -> dict:
        logger.info("收到航线暂停指令")
        
        return self.success_response(message)


@handler("flighttask_recovery")
class FlighttaskRecoveryHandler(BaseHandler):
    """航线恢复处理器"""
    
    def handle(self, message: dict) -> dict:
        logger.info("收到航线恢复指令")
        
        return self.success_response(message)


@handler("flighttask_undo")
class FlighttaskUndoHandler(BaseHandler):
    """取消任务处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        flight_ids = data.get("flight_ids", [])
        
        logger.info(f"收到取消任务指令: flight_ids={flight_ids}")
        
        # 更新状态：回到空闲
        if self.state_manager:
            self.state_manager.set_flight_task_step(5)  # 准备状态
        
        return self.success_response(message)


@handler("return_home_cancel")
class ReturnHomeCancelHandler(BaseHandler):
    """取消返航处理器"""
    
    def handle(self, message: dict) -> dict:
        logger.info("收到取消返航指令")
        
        # 更新状态：悬停
        if self.state_manager:
            self.state_manager.set_flight_task_step(21)  # 航线执行中（悬停）
        
        return self.success_response(message)


@handler("flight_task_poi")
class FlightTaskPoiHandler(BaseHandler):
    """兴趣点任务处理器"""
    
    def handle(self, message: dict) -> dict:
        data = message.get("data", {})
        poi_id = data.get("id", 0)
        poi_type = data.get("type", 1)
        lat = data.get("lat", 0)
        lon = data.get("lon", 0)
        alt = data.get("alt", 0)
        
        logger.info(f"收到兴趣点任务指令: id={poi_id}, type={poi_type}, lat={lat}, lon={lon}")
        
        return self.success_response(message)


@handler("cancel_flight_task_poi")
class CancelFlightTaskPoiHandler(BaseHandler):
    """取消兴趣点任务处理器"""
    
    def handle(self, message: dict) -> dict:
        logger.info("收到取消兴趣点任务指令")
        
        return self.success_response(message)
