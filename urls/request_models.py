from pydantic import BaseModel, field_validator
from typing import List


class TrafficLightDurationRequest(BaseModel):
    traffic_id: int
    color: str  # 接受中文或英文，会自动转换为英文
    left_time: int
    
    @field_validator('color')
    @classmethod
    def validate_and_convert_color(cls, v: str) -> str:
        """验证并转换颜色为英文
        
        接受：红灯/绿灯/黄灯/red/green/yellow
        返回：red/green/yellow
        """
        # 中文到英文的映射
        color_map = {
            "红灯": "red",
            "红": "red",
            "绿灯": "green",
            "绿": "green",
            "黄灯": "yellow",
            "黄": "yellow",
            "red": "red",
            "green": "green",
            "yellow": "yellow"
        }
        
        v_lower = v.lower().strip()
        if v_lower in color_map.values():
            return v_lower
        
        if v in color_map:
            return color_map[v]
        
        raise ValueError(
            f"无效的颜色: {v}，必须是'红灯'/'绿灯'/'黄灯'或'red'/'green'/'yellow'"
        )
    
    @field_validator('traffic_id')
    @classmethod
    def validate_traffic_id(cls, v: int) -> int:
        """验证红绿灯ID"""
        if v < 0 or v > 4:
            raise ValueError("红绿灯ID必须在0-4之间")
        return v


class StreetLightControlRequest(BaseModel):
    light_id: int  # 路灯ID，100表示所有路灯
    status: int  # 0=关闭, 1=开启
    
    @field_validator('status')
    @classmethod
    def validate_status(cls, v: int) -> int:
        """验证状态值"""
        if v not in [0, 1]:
            raise ValueError("状态必须是0(关闭)或1(开启)")
        return v


class StripLightControlRequest(BaseModel):
    strip_id: int  # 灯带ID，100表示所有灯带
    rgb: List[int]  # RGB值，例如 [255, 0, 0]
    
    @field_validator('rgb')
    @classmethod
    def validate_rgb(cls, v: List[int]) -> List[int]:
        """验证RGB值"""
        if len(v) != 3:
            raise ValueError("RGB值必须是3个元素的列表")
        
        for val in v:
            if not 0 <= val <= 255:
                raise ValueError("RGB值必须在0-255之间")
        
        return v
