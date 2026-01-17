"""OSD数据生成模块

负责生成机巢和无人机的OSD数据，供定时上报使用。
采用状态驱动 + 轻微随机波动的策略。
"""

import random
import time
import uuid
from typing import Dict, Any

from .state_manager import StateManager, DockState, DroneState
from .logger import get_logger

logger = get_logger("osd_generator")


class OSDGenerator:
    """OSD数据生成器
    
    根据StateManager中的状态生成OSD数据。
    """
    
    def __init__(self, state_manager: StateManager, gateway_sn: str):
        """初始化OSD生成器
        
        Args:
            state_manager: 状态管理器实例
            gateway_sn: 网关SN
        """
        self.state_manager = state_manager
        self.gateway_sn = gateway_sn
    
    def generate_dock_osd(self) -> Dict[str, Any]:
        """生成机巢OSD数据
        
        Returns:
            机巢OSD消息字典
        """
        state = self.state_manager.get_dock_state()
        
        return {
            "bid": str(uuid.uuid4()),
            "tid": str(uuid.uuid4()),
            "timestamp": int(time.time() * 1000),
            "gateway": self.gateway_sn,
            "method": "osd",
            "data": {
                # 基础状态
                "cover_state": state.cover_state,
                "drone_in_dock": state.drone_in_dock,
                "putter_state": state.putter_state,
                "emergency_stop_state": state.emergency_stop_state,
                "scram_status": state.scram_status,
                
                # 任务状态
                "flighttask_step_code": state.flighttask_step_code,
                "mode_code": state.mode_code,
                "drc_state": state.drc_state,
                "state": state.state,
                
                # 无人机充电状态
                "drone_charge_state": {
                    "capacity_percent": state.drone_charge_capacity,
                    "state": state.drone_charge_state
                },
                
                # 环境数据（带轻微波动）
                "environment_temperature": self._with_jitter(state.environment_temperature, 0.5),
                "environment_humidity": self._with_jitter(state.environment_humidity, 2.0),
                "temperature": self._with_jitter(state.temperature, 0.5),
                "humidity": int(self._with_jitter(state.humidity, 2.0)),
                "wind_speed": max(0, self._with_jitter(state.wind_speed, 0.3)),
                "rainfall": state.rainfall,
                "pressure": state.pressure,
                
                # 位置
                "latitude": state.latitude,
                "longitude": state.longitude,
                "height": state.height,
                
                # 高度设置
                "rth_altitude": state.rth_altitude,
                "takeoff_altitude": state.takeoff_altitude,
                
                # 备降点
                "alternate_land_point": state.alternate_land_point,
                
                # 固件和网络
                "firmware_version": state.firmware_version,
                "dock_ip_addr": state.dock_ip_addr,
                
                # 空调状态
                "air_conditioner": {
                    "air_conditioner_state": 0
                },
                
                # 备用电池
                "backup_battery": {
                    "remain_cap": 100,
                    "temperature": self._with_jitter(29.0, 1.0),
                    "voltage": 2462,
                    "switch": 1
                },
                
                # 网络状态
                "network_state": {
                    "quality": 1,
                    "rate": self._with_jitter(28.0, 5.0),
                    "type": 2
                },
                
                # 位置状态
                "position_state": {
                    "is_fixed": 2,
                    "is_calibration": 1
                },
                
                # 存储
                "storage": {
                    "current_used": 1,
                    "storage_type": 1,
                    "total": 27498348,
                    "used": 18712696
                },
                
                # 子设备（无人机）信息
                "sub_device": {
                    "device_online_status": 1 if state.drone_in_dock else 0,
                    "device_paired": 1,
                    "firmware_version": "1.9.4.22"
                },
                
                # 其他状态
                "nest_camera_connect_state": 1,
                "nest_rtk_fix_status": 0,
                "nest_rtk_work_mode": 1,
                "supplement_light_state": 0,
                "airspeed_calibrate_status": 0,
                "alarm_state": 0,
                
                # 直播状态
                "live_status": [
                    {
                        "error_status": 0,
                        "status": 1,
                        "video_id": f"{self.gateway_sn}/10165-0-0/normal-0",
                        "video_quality": 0,
                        "video_type": "normal"
                    }
                ],
                
                # 直播能力
                "live_capacity": {
                    "available_video_number": 1,
                    "coexist_video_number_max": 1,
                    "device_list": [
                        {
                            "available_video_number": 1,
                            "coexist_video_number_max": 1,
                            "sn": self.gateway_sn,
                            "camera_list": [
                                {
                                    "availabe_camera_positions": [0],
                                    "available_video_number": 1,
                                    "camera_index": "10165-0-0",
                                    "camera_position": 1,
                                    "coexist_video_number_max": 1,
                                    "video_list": [
                                        {
                                            "switchable_video_types": ["normal"],
                                            "video_index": "normal-0",
                                            "video_type": "normal"
                                        }
                                    ]
                                }
                            ]
                        }
                    ]
                },
                
                # 无线链路
                "wireless_link": {
                    "fourth_link_error_msg": "Login Success",
                    "link_workmode": 1,
                    "sdr_link_state": 0,
                    "sdr_quality": 0,
                    "cellular_uav_server_state": 1,
                    "4g_sdr_fusion_state": 1
                },
                
                # 媒体文件
                "media_file_detail": {
                    "remain_upload": 0
                },
                
                # 维护状态
                "maintain_status": {
                    "maintain_status_array": [
                        {
                            "last_maintain_flight_sorties": 0,
                            "last_maintain_time": int(time.time() * 1000),
                            "last_maintain_type": 17,
                            "state": 0
                        }
                    ]
                },
                
                # RID配置
                "rid_config": {
                    "region": 0
                },
            }
        }
    
    def generate_drone_osd(self) -> Dict[str, Any]:
        """生成无人机OSD数据
        
        Returns:
            无人机OSD消息字典
        """
        state = self.state_manager.get_drone_state()
        
        return {
            "bid": str(uuid.uuid4()),
            "tid": str(uuid.uuid4()),
            "timestamp": int(time.time() * 1000),
            "gateway": self.gateway_sn,
            "method": "osd",
            "data": {
                # SN
                "sn": state.sn,
                
                # 位置
                "latitude": state.latitude,
                "longitude": state.longitude,
                "height": state.height,
                "elevation": state.elevation,
                
                # 姿态（带轻微波动）
                "attitude_head": self._with_jitter(state.attitude_head, 0.5),
                "attitude_pitch": self._with_jitter(state.attitude_pitch, 0.2),
                "attitude_roll": self._with_jitter(state.attitude_roll, 0.2),
                
                # 速度
                "horizontal_speed": state.horizontal_speed,
                "vertical_speed": state.vertical_speed,
                
                # 电池
                "battery": {
                    "capacity_percent": state.battery_percent
                },
                
                # 飞行状态
                "mode_code": state.mode_code,
                "fly_state": state.fly_state,
                "main_mode": state.main_mode,
                
                # 相机
                "cameras": [
                    {
                        "camera_mode": state.camera_mode,
                        "ir_zoom_factor": 1,
                        "payload_index": "10865-0-0",
                        "photo_state": state.photo_state,
                        "photo_storage_settings": [],
                        "record_time": 0,
                        "recording_state": state.recording_state,
                        "remain_photo_num": 1000,
                        "remain_record_duration": 1000,
                        "screen_split_enable": 0,
                        "video_storage_settings": [],
                        "zoom_factor": state.zoom_factor,
                        "ir_metering_mode": 0
                    }
                ],
                
                # 云台
                "10865-0-0": {
                    "gimbal_pitch": self._with_jitter(state.gimbal_pitch, 0.1),
                    "gimbal_roll": self._with_jitter(state.gimbal_roll, 0.1),
                    "gimbal_yaw": self._with_jitter(state.gimbal_yaw, 0.1),
                    "payload_index": "10865-0-0",
                    "zoom_factor": state.zoom_factor,
                    "measure_target_error_state": 1,
                    "thermal_current_palette_style": 0,
                    "thermal_supported_palette_styles": [30, 31, 34, 32, 33, 35, 36, 37, 38, 39]
                },
                
                # 返航相关
                "home_distance": state.home_distance,
                "rth_altitude": state.rth_altitude,
                "height_limit": state.height_limit,
                "rc_lost_action": state.rc_lost_action,
                
                # 避障
                "obstacle_avoidance": {
                    "downside": state.obstacle_avoidance_downside,
                    "horizon": state.obstacle_avoidance_horizon,
                    "upside": state.obstacle_avoidance_upside
                },
                
                # 总飞行时间
                "total_flight_time": state.total_flight_time,
                
                # 位置状态
                "position_state": {
                    "calibration": 0,
                    "coordinate_sys": 0,
                    "fix_sta": 0,
                    "gps_number": 39,
                    "quality": 0,
                    "rtk_number": 0,
                    "rtk_hgt": 0,
                    "rtk_inpos": 0,
                    "rtk_lat": 0,
                    "rtk_lon": 0,
                    "rtk_used": 0
                },
                
                # 存储
                "storage": {
                    "current_used": 1,
                    "storage_type": 1,
                    "total": 67988480,
                    "used": 3674112
                },
                
                # 距离限制
                "distance_limit_status": {
                    "distance_limit": 100000,
                    "state": 0,
                    "is_near_distance_limit": 0
                },
                
                # 其他状态
                "compatible_status": 0,
                "country": "CN",
                "exit_wayline_when_rc_lost": 0,
                "manual_ctrl_gimbal": 0,
                "night_lights_state": 0,
                "rid_state": 1,
                "airspeed_calibrate_status": 0,
                "alarm_status": 0,
                "gear_level": 2,
                "gimbal_angle_follow_toggle": 0,
                "hae": self._with_jitter(25.59, 0.1),
                "infrared_palette_mode": 0,
                "ntrip_status": "error",
                "out_of_control_action": 2,
                "pos_type": "null",
                "remain_distance": 0,
                "remote_id_status": 1,
                "total_armed_time": 0,
                "is_near_area_limit": 0,
                "is_near_height_limit": 0,
                
                # 风速（带波动）
                "wind_speed": max(0, self._with_jitter(0.61, 0.2)),
                
                # NED速度
                "vel_ned_x": 0,
                "vel_ned_y": 0,
                "vel_ned_z": 0,
                
                # NED位置
                "ned_altitude": 0,
                "ned_latitude": 0,
                "ned_longitude": 0,
                
                # 无线链路
                "wireless_link": {
                    "4g_uav_quality": 3
                },
                
                # 激活时间
                "activation_time": int(time.time() * 1000),
                
                # AI功能
                "ai_enable_func": 0,
                
                # 红外相机数据
                "infrared_camera_temp_data": {
                    "average_temp": 196,
                    "camera_id": 1,
                    "center_temp": 193,
                    "cold_temp": 186,
                    "cold_x": 0,
                    "cold_y": 0,
                    "hot_temp": 204,
                    "hot_x": 0,
                    "hot_y": 0,
                    "touch_temp": 193,
                    "zoom_value": 100
                },
                
                # 激光测距
                "laser_distance_data": {
                    "laser_distance": 320,
                    "laser_distance_is_valid": 0
                },
                
                # 直播帧率统计
                "live_fps_stats": {
                    "recv_frame_stats": [
                        {"fps_video_type": "ir", "lag_count": 0, "fps_count": 31},
                        {"fps_video_type": "NightVision", "lag_count": 0, "fps_count": 16}
                    ],
                    "send_frame_stats": [
                        {"fps_video_type": "NightVision", "lag_count": 0, "fps_count": 16}
                    ]
                },
            }
        }
    
    def _with_jitter(self, value: float, max_delta: float) -> float:
        """添加随机波动
        
        Args:
            value: 基础值
            max_delta: 最大波动范围（±）
        
        Returns:
            添加波动后的值
        """
        return round(value + random.uniform(-max_delta, max_delta), 2)
