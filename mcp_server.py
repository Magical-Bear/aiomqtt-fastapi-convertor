"""
FastMCP Server - 沙盘智能控制系统 MCP 代理服务器

作为 FastAPI 后端服务的代理，提供 MCP 工具接口供大模型调用。
"""
import os
import asyncio
from typing import Any, Dict, List, Optional
import aiohttp
from dotenv import load_dotenv

# fastmcp v2.14 最新实践
from fastmcp import FastMCP

# 加载环境变量
load_dotenv()

# 配置后端服务器地址
BACKEND_PORT = int(os.getenv("BACKEND_PORT", "24010"))
BACKEND_HOST = os.getenv("BACKEND_DOMAIN", "88bill99.top")
BACKEND_URL = f"http://{BACKEND_HOST}:{BACKEND_PORT}"

# 创建 FastMCP 服务器
mcp = FastMCP("沙盘智能控制系统")


# ==================== HTTP 请求辅助函数 ====================

async def make_request(
    method: str,
    endpoint: str,
    json_data: Optional[Dict] = None,
    params: Optional[Dict] = None
) -> Dict[str, Any]:
    """
    使用 aiohttp 发起异步 HTTP 请求
    
    Args:
        method: HTTP 方法 (GET, POST)
        endpoint: API 端点路径
        json_data: POST 请求的 JSON 数据
        params: GET 请求的查询参数
    
    Returns:
        API 响应数据
    """
    url = f"http://{os.getenv('BACKEND_IP')}:{BACKEND_PORT}{endpoint}"
    
    async with aiohttp.ClientSession() as session:
        try:
            if method.upper() == "GET":
                async with session.get(url, params=params, timeout=aiohttp.ClientTimeout(total=30)) as response:
                    response.raise_for_status()
                    return await response.json()
            elif method.upper() == "POST":
                async with session.post(url, json=json_data, timeout=aiohttp.ClientTimeout(total=30)) as response:
                    response.raise_for_status()
                    return await response.json()
            else:
                raise ValueError(f"不支持的 HTTP 方法: {method}")
        except aiohttp.ClientError as e:
            return {"status": "error", "message": f"请求失败: {str(e)}"}
        except asyncio.TimeoutError:
            return {"status": "error", "message": "请求超时"}
        except Exception as e:
            return {"status": "error", "message": f"未知错误: {str(e)}"}


# ==================== MCP 工具定义 ====================

@mcp.tool()
async def get_car_positions() -> Dict[str, Any]:
    """
    获取所有车辆的实时位置信息
    
    返回每辆车所在的道路名称、附近的建筑物和精确坐标。
    适用于查询"车在哪里"、"车辆位置"、"哪条路有车"等场景。
    
    Returns:
        包含车辆列表、总数和状态的字典
    """
    return await make_request("GET", "/v1/car-in-which-road")


@mcp.tool()
async def get_temperature() -> Dict[str, Any]:
    """
    获取当前环境温度
    
    返回沙盘系统中的温度传感器数据。
    适用于查询"温度多少"、"气温"等场景。
    
    Returns:
        包含温度值和状态的字典
    """
    return await make_request("GET", "/v1/temperature")


@mcp.tool()
async def get_humidity() -> Dict[str, Any]:
    """
    获取当前环境湿度
    
    返回沙盘系统中的湿度传感器数据。
    适用于查询"湿度多少"、"空气湿度"等场景。
    
    Returns:
        包含湿度值和状态的字典
    """
    return await make_request("GET", "/v1/humidity")


@mcp.tool()
async def get_traffic_light_status(traffic_id: int) -> Dict[str, Any]:
    """
    获取指定红绿灯的当前状态
    
    返回指定红绿灯的颜色（红/绿/黄）和剩余时间。
    适用于查询"几号红绿灯是什么状态"、"红绿灯剩余时间"等场景。
    
    Args:
        traffic_id: 红绿灯编号，取值范围 0-4
    
    Returns:
        包含红绿灯颜色、剩余时间和状态的字典
    """
    return await make_request("GET", f"/v1/traffic-light/{traffic_id}")


@mcp.tool()
async def get_all_traffic_lights() -> Dict[str, Any]:
    """
    获取所有红绿灯的当前状态
    
    返回系统中所有红绿灯（共5个）的颜色和剩余时间。
    适用于查询"所有红绿灯状态"、"红绿灯整体情况"等场景。
    
    Returns:
        包含所有红绿灯状态列表和整体状态的字典
    """
    return await make_request("GET", "/v1/traffic-lights")


@mcp.tool()
async def set_traffic_light_duration(
    traffic_id: int,
    color: str,
    left_time: int
) -> Dict[str, Any]:
    """
    设置指定红绿灯的颜色和时长
    
    控制指定红绿灯切换到指定颜色并设置持续时间。
    适用于"设置红绿灯"、"改变红绿灯状态"、"让红绿灯变绿"等场景。
    
    Args:
        traffic_id: 红绿灯编号，取值范围 0-4
        color: 灯的颜色，可选值: "red"(红灯)、"green"(绿灯)、"yellow"(黄灯)，
               也支持中文: "红灯"、"绿灯"、"黄灯"
        left_time: 持续时间（秒），该颜色保持的秒数
    
    Returns:
        包含操作结果消息和状态的字典
    """
    data = {
        "traffic_id": traffic_id,
        "color": color,
        "left_time": left_time
    }
    return await make_request("POST", "/v1/traffic-light/duration", json_data=data)


@mcp.tool()
async def control_street_light(
    light_id: int,
    status: int
) -> Dict[str, Any]:
    """
    控制路灯的开关状态
    
    控制单个或所有路灯的开关。
    适用于"开灯"、"关灯"、"打开路灯"、"关闭所有路灯"等场景。
    
    Args:
        light_id: 路灯编号，取值范围 0-6，使用 100 表示控制所有路灯
        status: 灯的状态，0=关闭，1=开启
    
    Returns:
        包含操作结果消息和状态的字典
    """
    data = {
        "light_id": light_id,
        "status": status
    }
    return await make_request("POST", "/v1/street-light/control", json_data=data)


@mcp.tool()
async def control_strip_light(
    strip_id: int,
    rgb: List[int]
) -> Dict[str, Any]:
    """
    控制装饰灯带的颜色
    
    设置单条或所有装饰灯带的 RGB 颜色。支持控制6条灯带（编号 0-5）。
    适用于"设置灯带颜色"、"改变灯光颜色"、"关闭灯带"等场景。
    
    Args:
        strip_id: 灯带编号，取值范围 0-5，使用 100 表示控制所有灯带
        rgb: RGB 颜色值列表，格式 [R, G, B]，每个值范围 0-255
             例如: [255, 0, 0]=红色，[0, 255, 0]=绿色，[0, 0, 255]=蓝色，[0, 0, 0]=关闭
    
    Returns:
        包含操作结果消息和状态的字典
    """
    data = {
        "strip_id": strip_id,
        "rgb": rgb
    }
    return await make_request("POST", "/v1/strip-light/control", json_data=data)



# ==================== 启动提示 ====================

@mcp.prompt()
def system_capabilities() -> str:
    """
    系统功能说明
    
    Returns:
        系统支持的所有功能的详细说明
    """
    return """
# 沙盘智能控制系统功能说明

本系统提供以下智能控制和查询功能：

## 查询功能
1. **车辆位置查询** - 实时获取所有车辆的位置、所在道路和附近建筑
2. **环境监测** - 查询温度和湿度数据
3. **红绿灯状态** - 查询单个或所有红绿灯的实时状态

## 控制功能
1. **红绿灯控制** - 设置红绿灯的颜色和持续时间
2. **路灯控制** - 开关单个或所有路灯
3. **装饰灯带控制** - 设置灯带的 RGB 颜色

## 使用示例
- "车辆现在在哪里？" -> 使用 get_car_positions
- "现在温度多少？" -> 使用 get_temperature
- "把3号红绿灯设为绿灯30秒" -> 使用 set_traffic_light_duration
- "打开所有路灯" -> 使用 control_street_light (light_id=100, status=1)
- "把灯带设为红色" -> 使用 control_strip_light (rgb=[255,0,0])
"""


# ==================== 主程序 ====================

# if __name__ == "__main__":
#     # 使用 FastMCP 的内置运行方式
#     # 默认使用 stdio transport (标准输入输出)
#     mcp.run(transport="streamable-http", port=BACKEND_PORT)
