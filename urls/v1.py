import asyncio
import tomllib
from fastapi import APIRouter, HTTPException, Request
from urls.response_models import (
    CarInWhichRoadResponse,
    TemperatureResponse,
    HumidityResponse,
    TrafficLightResponse,
    AllTrafficLightsResponse,
    ControlResponse
)
from urls.request_models import (
    TrafficLightDurationRequest,
    StreetLightControlRequest,
    StripLightControlRequest
)
from utils.position_semantic import PositionSemantic

v1_router = APIRouter(prefix="/v1")

# 加载灯带配置
with open("configs/coordinate_configs.toml", "rb") as f:
    coordinate_configs = tomllib.load(f)
    RGB_LAMP_BEADS = coordinate_configs.get("rgb_lamp_beads", {}).get("lamp_number", [60, 60, 60, 60, 60, 60])
    STREET_LAMP_NUMBER = coordinate_configs.get("street_lamp", {}).get("number", 7)

# 初始化位置语义化工具（直接传入配置字典）
position_semantic = PositionSemantic(coordinate_configs)

# ==================== GET 路由（查询） ====================

@v1_router.get("/car-in-which-road", tags=["查询车辆在哪条道路"], response_model=CarInWhichRoadResponse)
async def car_in_which_road(request: Request):
    """获取所有车辆在哪条道路（嵌套JSON格式）
    
    返回格式:
    {
        "cars": [
            {
                "car_id": "0",
                "road_name": "广严大道",
                "near_building": "图书馆",
                "position": {"x": 500.0, "y": 350.0}
            },
            ...
        ],
        "total": 2,
        "status": "success"
    }
    
    MQTT数据格式示例:
    {
        "0": [[[450.0, 300.0], [550.0, 300.0], [550.0, 400.0], [450.0, 400.0]]],
        "1": [[[600.0, 600.0], [700.0, 650.0], [650.0, 750.0], [550.0, 700.0]]]
    }
    """
    try:
        # 从MQTT队列获取车辆位置数据
        car_pos_data = await request.app.state.mqtt_async_queue.pop("car_pos")
        
        if not car_pos_data:
            return CarInWhichRoadResponse(
                cars=[],
                total=0,
                status="no_data"
            )
        
        # 使用位置语义化工具分析车辆位置
        car_positions = position_semantic.analyze_car_positions(car_pos_data)
        
        return CarInWhichRoadResponse(
            cars=car_positions,
            total=len(car_positions),
            status="success"
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@v1_router.get("/temperature", tags=["查询温度"], response_model=TemperatureResponse)
async def get_temperature(request: Request):
    """获取温度"""
    temp = await request.app.state.mqtt_async_queue.pop("temperature")
    return TemperatureResponse(
        temperature=temp,
        status="success" if temp else "failed"
    )


@v1_router.get("/humidity", tags=["查询湿度"], response_model=HumidityResponse)
async def get_humidity(request: Request):
    """获取湿度"""
    humi = await request.app.state.mqtt_async_queue.pop("humidity")
    return HumidityResponse(
        humidity=humi,
        status="success" if humi else "failed"
    )


@v1_router.get("/traffic-light/{traffic_id}", tags=["获取指定红绿灯状态"], response_model=TrafficLightResponse)
async def get_traffic_light(traffic_id: int, request: Request):
    """获取指定红绿灯状态
    
    Args:
        traffic_id: 红绿灯ID (0-4)
    
    返回格式:
        - color: "red", "green", "yellow"
        - left_time: 剩余秒数
    """
    if traffic_id < 0 or traffic_id > 4:
        raise HTTPException(status_code=400, detail="红绿灯ID必须在0-4之间")
    
    # 根据 traffic_id 从对应的队列获取数据
    traffic_data = await request.app.state.mqtt_async_queue.pop(f"traffic_lights_{traffic_id}")
    
    if traffic_data:
        # traffic_data 格式: "id_color_left_time"
        # 例如: "0_1_15" (第0组灯，当前是绿灯，剩余15秒)
        parts = traffic_data.split("_")
        return TrafficLightResponse(
            traffic_id=traffic_id,
            color=int(parts[1]),  # validator会自动转换为英文
            left_time=int(parts[2]),
            status="success"
        )
    else:
        return TrafficLightResponse(
            traffic_id=traffic_id,
            color=None,
            left_time=None,
            status="failed"
        )


@v1_router.get("/traffic-lights", tags=["查询所有红绿灯状态"], response_model=AllTrafficLightsResponse)
async def get_all_traffic_lights(request: Request):
    """获取所有红绿灯状态
    
    返回格式:
        每个红绿灯包含:
        - traffic_id: 红绿灯ID
        - color: "red", "green", "yellow"
        - left_time: 剩余秒数
    """
    traffic_lights = []
    
    # 查询所有5个红绿灯
    for i in range(5):
        traffic_data = await request.app.state.mqtt_async_queue.pop(f"traffic_lights_{i}")
        
        if traffic_data:
            # traffic_data 格式: "id_color_left_time"
            parts = traffic_data.split("_")
            color_code = int(parts[1])
            color_map = {0: "red", 1: "green", 2: "yellow"}
            traffic_lights.append({
                "traffic_id": i,
                "color": color_map.get(color_code, "unknown"),
                "left_time": int(parts[2]),
                "status": "success"
            })
        else:
            traffic_lights.append({
                "traffic_id": i,
                "color": None,
                "left_time": None,
                "status": "failed"
            })
    
    return AllTrafficLightsResponse(
        traffic_lights=traffic_lights,
        status="success"
    )


# ==================== POST 路由（设置） ====================

@v1_router.post("/traffic-light/duration", tags=["设置红绿灯时长"], response_model=ControlResponse)
async def set_traffic_light_duration(req_data: TrafficLightDurationRequest, request: Request):
    """设置红绿灯时长
    
    Args:
        req_data: 包含红绿灯ID、颜色、时长
            - traffic_id: 红绿灯ID (0-4)
            - color: "red"/"green"/"yellow" 或 "红灯"/"绿灯"/"黄灯"
            - left_time: 剩余秒数
    
    发送格式: "traffic_id_color_code_left_time"
    例如: "0_1_15" (第0组灯设置为绿灯，15秒)
    """
    try:
        # 将英文颜色字符串转换为ID（Pydantic已验证并转换为英文）
        color_map = {
            "red": 0,
            "green": 1,
            "yellow": 2
        }
        color_code = color_map[req_data.color]
        
        # 获取MQTT客户端和主题
        client = request.app.state.mqtt_client
        topic = request.app.state.mqtt_publish_dict["traffic_lights"]
        
        # 发送MQTT消息：格式 "id_color_left_time"
        message = f"{req_data.traffic_id}_{color_code}_{req_data.left_time}"
        await client.publish(topic, message)
        
        return ControlResponse(
            message=f"红绿灯 {req_data.traffic_id} 设置成功：{req_data.color} {req_data.left_time}秒",
            status="success"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"设置失败: {str(e)}")


@v1_router.post("/street-light/control", tags=["设置路灯状态"], response_model=ControlResponse)
async def control_street_light(req_data: StreetLightControlRequest, request: Request):
    """设置路灯状态
    
    Args:
        req_data: 包含路灯ID和状态
            - light_id: 路灯ID (0-6, 100表示所有路灯)
            - status: 0=关闭, 1=开启
    
    发送格式: "light_id_status"
    例如: "0_1" (0号路灯开启)
    """
    try:
        # 获取MQTT客户端和主题
        client = request.app.state.mqtt_client
        topic = request.app.state.mqtt_publish_dict["street_lamp"]
        
        if req_data.light_id == 100:
            for i in range(STREET_LAMP_NUMBER):
                message = f"{i}_{req_data.status}"
                await client.publish(topic, message)
                await asyncio.sleep(0.3)
            result = f"所有路灯{'开启' if req_data.status == 1 else '关闭'}好了"
        else:
            message = f"{req_data.light_id}_{req_data.status}"
            await client.publish(topic, message)
            result = f"{req_data.light_id}号路灯{'开启' if req_data.status == 1 else '关闭'}好了"
            message = f"100_{req_data.status}"
            await client.publish(topic, message)
            result = f"所有路灯{'开启' if req_data.status == 1 else '关闭'}好了"
        
        
        return ControlResponse(
            message=result,
            status="success"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"设置失败: {str(e)}")


@v1_router.post("/strip-light/control", tags=["设置灯带状态"], response_model=ControlResponse)
async def control_strip_light(req_data: StripLightControlRequest, request: Request):
    """设置灯带状态
    
    Args:
        req_data: 包含灯带ID和RGB值
            - strip_id: 灯带ID (0-5, 100表示所有灯带)
            - rgb: RGB值列表，例如 [255, 0, 0]
                  [0, 0, 0] 表示关闭
    
    发送格式: "strip_id_index_[r,g,b]"
    例如: "0_0_[255,0,0]" (0号灯带，索引0，红色)
          "100_0_[0,0,0]" (所有灯带关闭)
    
    注意：会根据每条灯带的灯珠数量循环发布MQTT消息，每次延时0.01秒
    """
    try:
        # 获取MQTT客户端和主题
        client = request.app.state.mqtt_client
        topic = request.app.state.mqtt_publish_dict["rgb_light"]
        
        rgb_str = str(req_data.rgb).replace(" ", "")
        
        if req_data.strip_id == 100:
            # 控制所有灯带
            total_beads = 0
            for strip_idx, num_beads in enumerate(RGB_LAMP_BEADS):
                for led_idx in range(num_beads):
                    message = f"{strip_idx}_{led_idx}_{rgb_str}"
                    await client.publish(topic, message)
                    await asyncio.sleep(0.01)  # 延时0.01秒
                    total_beads += 1
            
            if req_data.rgb == [0, 0, 0]:
                result = f"所有灯带关闭好了（共 {total_beads} 个灯珠）"
            else:
                result = f"所有灯带打开好了（共 {total_beads} 个灯珠）"
        else:
            # 控制单条灯带 - 根据配置的灯珠数量循环发送
            if req_data.strip_id < 0 or req_data.strip_id >= len(RGB_LAMP_BEADS):
                raise HTTPException(
                    status_code=400, 
                    detail=f"灯带ID必须在0-{len(RGB_LAMP_BEADS)-1}之间"
                )
            
            num_beads = RGB_LAMP_BEADS[req_data.strip_id]
            
            # 循环发送每个LED的消息
            for led_idx in range(num_beads):
                message = f"{req_data.strip_id}_{led_idx}_{rgb_str}"
                await client.publish(topic, message)
                await asyncio.sleep(0.01)  # 每次延时0.01秒
            
            if req_data.rgb == [0, 0, 0]:
                result = f"灯带 {req_data.strip_id} 关闭成功（{num_beads} 个灯珠）"
            else:
                result = f"灯带 {req_data.strip_id} 颜色设置成功：RGB{req_data.rgb}（{num_beads} 个灯珠）"
        
        return ControlResponse(
            message=result,
            status="success"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"设置失败: {str(e)}")

