"""状态管理模块

维护机巢和无人机的状态，供指令处理器更新和OSD生成器读取。
采用dataclass封装状态，线程安全。
"""

import copy
import threading
from dataclasses import dataclass, field
from typing import Dict, Optional

from .logger import get_logger

logger = get_logger("state_manager")


@dataclass
class DockState:
    """机巢状态"""
    
    # 基础状态
    cover_state: int = 0           # 舱盖: 0=关闭, 1=开启
    drone_in_dock: int = 1         # 无人机在巢: 0=否, 1=是
    putter_state: int = 0          # 推杆状态
    emergency_stop_state: int = 0  # 急停状态
    scram_status: int = 0          # 急停按钮状态
    
    # 任务状态
    flighttask_step_code: int = 5  # 航线任务步骤码
    mode_code: int = 0             # 机巢模式
    drc_state: int = 0             # DRC状态: 0=未进入, 1=已进入
    state: int = 121               # 机巢整体状态
    
    # 无人机充电状态
    drone_charge_capacity: int = 100
    drone_charge_state: int = 0    # 0=未充电, 1=充电中
    
    # 环境数据
    environment_temperature: float = 25.0
    environment_humidity: float = 60.0
    temperature: float = 25.0
    humidity: int = 60
    wind_speed: float = 2.0
    rainfall: int = 0
    pressure: float = 0.0
    
    # 位置
    latitude: float = 23.035792
    longitude: float = 114.230220
    height: float = 13.46
    
    # 返航和起飞高度
    rth_altitude: int = 114
    takeoff_altitude: int = 110
    
    # 备降点
    alternate_land_point: Dict = field(default_factory=lambda: {
        "latitude": 23.035883,
        "longitude": 114.2304301,
        "safe_land_height": 6.6,
        "is_configured": 1
    })
    
    # 固件版本
    firmware_version: str = "1.6.0.154"
    
    # 网络信息
    dock_ip_addr: str = "192.168.10.96"


@dataclass
class DroneState:
    """无人机状态"""
    
    # SN
    sn: str = "1748FEV3HMB923551024"
    
    # 位置
    latitude: float = 23.035841
    longitude: float = 114.230255
    height: float = 27.656
    elevation: float = 0.0
    
    # 姿态
    attitude_head: float = 0.0
    attitude_pitch: float = 0.0
    attitude_roll: float = 0.0
    
    # 速度
    horizontal_speed: float = 0.0
    vertical_speed: float = 0.0
    
    # 电池
    battery_percent: int = 100
    
    # 飞行状态
    mode_code: int = 0     # 0=待机, 1=起飞中, 2=飞行中, etc.
    fly_state: int = 0     # 飞行子状态
    main_mode: int = 2
    
    # 云台
    gimbal_pitch: float = 0.0
    gimbal_roll: float = 0.0
    gimbal_yaw: float = 0.0
    
    # 相机
    camera_mode: int = 101
    recording_state: int = 0
    photo_state: int = 0
    zoom_factor: float = 1.0
    
    # 返航相关
    home_distance: float = 0.0
    rth_altitude: int = 120
    height_limit: int = 120
    rc_lost_action: int = 2
    
    # 避障
    obstacle_avoidance_downside: int = 1
    obstacle_avoidance_horizon: int = 1
    obstacle_avoidance_upside: int = 1
    
    # 固件版本
    firmware_version: str = "1.9.4.22"
    
    # 飞行时间
    total_flight_time: int = 21976


class StateManager:
    """状态管理器
    
    单例模式，维护机巢和无人机状态。
    """
    
    _instance: Optional["StateManager"] = None
    _lock = threading.Lock()
    
    def __new__(cls, gateway_sn: str = "NM1923371002", drone_sn: str = "1748FEV3HMB923551024"):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._initialized = False
                    cls._instance = instance
        return cls._instance
    
    def __init__(self, gateway_sn: str = "NM1923371002", drone_sn: str = "1748FEV3HMB923551024"):
        if self._initialized:
            return
        
        self.gateway_sn = gateway_sn
        self.drone_sn = drone_sn
        self._dock_state = DockState()
        self._drone_state = DroneState(sn=drone_sn)
        self._state_lock = threading.RLock()
        self._initialized = True
        
        logger.info(f"状态管理器初始化: gateway_sn={gateway_sn}, drone_sn={drone_sn}")
    
    # ===== 读取方法 =====
    
    def get_dock_state(self) -> DockState:
        """获取机巢状态副本（线程安全）"""
        with self._state_lock:
            return copy.deepcopy(self._dock_state)
    
    def get_drone_state(self) -> DroneState:
        """获取无人机状态副本（线程安全）"""
        with self._state_lock:
            return copy.deepcopy(self._drone_state)
    
    # ===== 通用更新方法 =====
    
    def update_dock_state(self, **kwargs) -> None:
        """更新机巢状态"""
        with self._state_lock:
            for key, value in kwargs.items():
                if hasattr(self._dock_state, key):
                    setattr(self._dock_state, key, value)
                    logger.debug(f"更新机巢状态: {key}={value}")
    
    def update_drone_state(self, **kwargs) -> None:
        """更新无人机状态"""
        with self._state_lock:
            for key, value in kwargs.items():
                if hasattr(self._drone_state, key):
                    setattr(self._drone_state, key, value)
                    logger.debug(f"更新无人机状态: {key}={value}")
    
    # ===== 便捷更新方法 =====
    
    def set_flight_task_step(self, step_code: int) -> None:
        """设置航线任务步骤"""
        self.update_dock_state(flighttask_step_code=step_code)
    
    def set_drone_in_dock(self, in_dock: bool) -> None:
        """设置无人机在巢状态"""
        self.update_dock_state(drone_in_dock=1 if in_dock else 0)
    
    def set_cover_state(self, is_open: bool) -> None:
        """设置舱盖状态"""
        self.update_dock_state(cover_state=1 if is_open else 0)
    
    def set_drc_mode(self, enabled: bool) -> None:
        """设置DRC模式"""
        self.update_dock_state(drc_state=1 if enabled else 0)
    
    def set_drone_position(
        self,
        latitude: float,
        longitude: float,
        height: float
    ) -> None:
        """设置无人机位置"""
        self.update_drone_state(
            latitude=latitude,
            longitude=longitude,
            height=height
        )
    
    def set_drone_flying(self, is_flying: bool) -> None:
        """设置无人机飞行状态"""
        self.update_drone_state(
            mode_code=2 if is_flying else 0,
            fly_state=1 if is_flying else 0
        )
    
    def set_drone_battery(self, percent: int) -> None:
        """设置无人机电量"""
        self.update_drone_state(battery_percent=percent)
    
    def set_gimbal_angle(
        self,
        pitch: Optional[float] = None,
        roll: Optional[float] = None,
        yaw: Optional[float] = None
    ) -> None:
        """设置云台角度"""
        updates = {}
        if pitch is not None:
            updates['gimbal_pitch'] = pitch
        if roll is not None:
            updates['gimbal_roll'] = roll
        if yaw is not None:
            updates['gimbal_yaw'] = yaw
        if updates:
            self.update_drone_state(**updates)
    
    def set_camera_recording(self, is_recording: bool) -> None:
        """设置录像状态"""
        self.update_drone_state(recording_state=1 if is_recording else 0)
    
    # ===== 状态重置 =====
    
    def reset_to_idle(self) -> None:
        """重置到空闲状态"""
        with self._state_lock:
            self._dock_state = DockState()
            self._drone_state = DroneState(sn=self.drone_sn)
        logger.info("状态已重置到空闲")
    
    @classmethod
    def reset_instance(cls) -> None:
        """重置单例实例（主要用于测试）"""
        with cls._lock:
            cls._instance = None
