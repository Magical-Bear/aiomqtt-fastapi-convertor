from pydantic import BaseModel, field_validator
from typing import Optional, List, Dict


class CarPositionInfo(BaseModel):
    """单个车辆位置信息"""
    car_id: str
    road_name: str
    near_building: str
    position: Dict[str, float]  # {"x": float, "y": float}


class CarInWhichRoadResponse(BaseModel):
    """所有车辆位置信息响应（嵌套JSON格式）"""
    cars: List[CarPositionInfo]
    total: int
    status: str


class TemperatureResponse(BaseModel):
    temperature: Optional[str]
    status: str


class HumidityResponse(BaseModel):
    humidity: Optional[str]
    status: str


class TrafficLightResponse(BaseModel):
    traffic_id: int
    color: Optional[str]  # "red", "green", "yellow"
    left_time: Optional[int]  # 剩余秒数
    status: str
    
    @field_validator('color', mode='before')
    @classmethod
    def convert_color_code(cls, v):
        """将颜色代码转换为英文字符串"""
        if v is None:
            return None
        if isinstance(v, str):
            return v
        color_map = {
            0: "red",
            1: "green",
            2: "yellow"
        }
        return color_map.get(int(v), "unknown")


class AllTrafficLightsResponse(BaseModel):
    traffic_lights: List[dict]
    status: str


class ControlResponse(BaseModel):
    message: str
    status: str