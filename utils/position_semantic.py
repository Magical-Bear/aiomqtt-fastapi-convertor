import json
from shapely.geometry import Point, Polygon
from typing import Optional, Dict, List, Tuple


class PositionSemantic:
    """位置语义化类 - 将坐标转换为语义化位置信息"""
    
    def __init__(self, coordinate_configs: Dict):
        """初始化位置语义化类
        
        Args:
            coordinate_configs: 坐标配置字典（从TOML文件加载的数据）
        """
        self._load_config(coordinate_configs)
    
    def _load_config(self, config: Dict):
        """从配置字典加载多边形数据
        
        Args:
            config: 坐标配置字典
        """
        # 加载路灯坐标（需要转换key为整数）
        self.street_lamps = {}
        for key, value in config.get("street_lamps", {}).items():
            self.street_lamps[int(key)] = value
        
        # 加载道路坐标
        self.roads = config.get("roads", {})
        
        # 加载建筑物坐标
        self.buildings = config.get("buildings", {})
        
        # 加载建筑物描述
        self.building_descriptions = config.get("building_descriptions", {})
        
        # 灯带到区域的映射关系
        self.strip_to_area_mapping = {
            6: [0, 1],
            3: [2, 4],
            2: [3, 5]
        }
    
    @staticmethod
    def _is_point_in_polygon(point: List[float], polygon: List[List[float]]) -> bool:
        """判断点是否在多边形内（射线法）
        
        Args:
            point: [x, y] 点坐标
            polygon: [[x1, y1], [x2, y2], ...] 多边形顶点列表
        
        Returns:
            True: 点在多边形内, False: 点不在多边形内
        """
        x, y = point
        n = len(polygon)
        inside = False

        p1x, p1y = polygon[0]
        for i in range(n + 1):
            p2x, p2y = polygon[i % n]
            if y > min(p1y, p2y):
                if y <= max(p1y, p2y):
                    if x <= max(p1x, p2x):
                        if p1y != p2y:
                            xinters = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                        if p1x == p2x or x <= xinters:
                            inside = not inside
            p1x, p1y = p2x, p2y

        return inside
    
    @staticmethod
    def _closest_polygon(point: List[float], polygons: Dict[str, List[List[float]]]) -> Tuple[Optional[str], float]:
        """找到离点最近的多边形
        
        Args:
            point: [x, y] 点坐标
            polygons: {name: [[x1, y1], [x2, y2], ...]} 多边形字典
        
        Returns:
            (closest_name, min_distance): 最近的多边形名称和距离
        """
        point_obj = Point(point)
        min_distance = float('inf')
        closest_name = None

        for name, vertices in polygons.items():
            polygon = Polygon(vertices)
            distance = point_obj.distance(polygon)
            if distance < min_distance:
                min_distance = distance
                closest_name = name

        return closest_name, min_distance
    
    @staticmethod
    def _convert_obb_to_center(obb: List[List[float]]) -> List[float]:
        """将OBB（旋转矩形）转换为中心点坐标
        
        Args:
            obb: [[x1, y1], [x2, y2], [x3, y3], [x4, y4]] 旋转矩形四个角点
        
        Returns:
            [center_x, center_y] 中心点坐标
        """
        left_top = obb[0]
        right_bottom = obb[2]
        center_x = (left_top[0] + right_bottom[0]) / 2
        center_y = (left_top[1] + right_bottom[1]) / 2
        return [center_x, center_y]
    
    def point_in_surface(self, point: List[float], surface: Dict) -> Optional[str]:
        """判断点在哪个多边形表面内
        
        Args:
            point: [x, y] 点坐标
            surface: {name: [[x1, y1], ...]} 多边形字典
        
        Returns:
            多边形名称，如果不在任何多边形内则返回None
        """
        for name, vertices in surface.items():
            if self._is_point_in_polygon(point, vertices):
                return name
        return None
    
    def point_close_surface(self, point: List[float], surface: Dict, threshold: float = 1000) -> Optional[str]:
        """判断点靠近哪个多边形表面
        
        Args:
            point: [x, y] 点坐标
            surface: {name: [[x1, y1], ...]} 多边形字典
            threshold: 距离阈值
        
        Returns:
            多边形名称，如果距离超过阈值则返回None
        """
        closest_name, distance = self._closest_polygon(point, surface)
        if distance < threshold:
            return closest_name
        return None
    
    def car_in_which_road(self, car_obb: List[List[float]]) -> Optional[str]:
        """判断车辆在哪条道路上
        
        Args:
            car_obb: 车辆OBB坐标 [[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
        
        Returns:
            道路名称，如果不在任何道路上则返回None
        """
        center_point = self._convert_obb_to_center(car_obb)
        return self.point_in_surface(center_point, self.roads)
    
    def car_close_to_which_building(self, car_obb: List[List[float]], threshold: float = 350) -> Optional[str]:
        """判断车辆靠近哪个建筑物
        
        Args:
            car_obb: 车辆OBB坐标 [[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
            threshold: 距离阈值，默认350
        
        Returns:
            建筑物名称，如果距离超过阈值则返回None
        """
        center_point = self._convert_obb_to_center(car_obb)
        return self.point_close_surface(center_point, self.buildings, threshold)
    
    def get_building_description(self, building_name: str) -> Optional[str]:
        """获取建筑物描述
        
        Args:
            building_name: 建筑物名称
        
        Returns:
            建筑物描述文本
        """
        return self.building_descriptions.get(building_name)
    
    def finger_in_which_area(self, finger_obb: List[List[float]], threshold: float = 100) -> Optional[int]:
        """判断手指在哪个路灯区域
        
        Args:
            finger_obb: 手指OBB坐标 [[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
            threshold: 距离阈值，默认100
        
        Returns:
            路灯区域编号，如果距离超过阈值则返回None
        """
        center_point = self._convert_obb_to_center(finger_obb)
        return self.point_close_surface(center_point, self.street_lamps, threshold)
    
    def finger_in_which_car(self, finger_obb: List[List[float]], car_positions: Dict) -> Optional[str]:
        """判断手指在哪辆车上
        
        Args:
            finger_obb: 手指OBB坐标 [[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
            car_positions: 车辆位置字典 {car_id: [[x1, y1], ...]}
        
        Returns:
            车辆ID，如果不在任何车上则返回None
        """
        center_point = self._convert_obb_to_center(finger_obb)
        return self.point_in_surface(center_point, car_positions)
    
    def finger_in_which_building(self, finger_obb: List[List[float]], threshold: float = 350) -> Optional[str]:
        """判断手指靠近哪个建筑物
        
        Args:
            finger_obb: 手指OBB坐标 [[x1, y1], [x2, y2], [x3, y3], [x4, y4]]
            threshold: 距离阈值，默认350
        
        Returns:
            建筑物描述文本，如果距离超过阈值则返回None
        """
        center_point = self._convert_obb_to_center(finger_obb)
        building_name = self.point_close_surface(center_point, self.buildings, threshold)
        if building_name:
            return self.building_descriptions.get(building_name)
        return None
    
    def analyze_car_positions(self, mqtt_car_data: str) -> List[Dict]:
        """分析所有车辆位置，返回语义化信息
        
        Args:
            mqtt_car_data: MQTT车辆数据，格式如下：
                {
                    "0": [[[x1, y1], [x2, y2], [x3, y3], [x4, y4]]],
                    "1": [[[x1, y1], [x2, y2], [x3, y3], [x4, y4]]]
                }
        
        Returns:
            车辆位置信息列表：
            [
                {
                    "car_id": "0",
                    "road_name": "广严大道",
                    "near_building": "图书馆",
                    "position": {"x": 500.0, "y": 350.0}
                },
                ...
            ]
        """
        mqtt_car_data = json.loads(mqtt_car_data)
        results = []
        
        for car_id, car_data_list in mqtt_car_data.items():
            if not car_data_list or len(car_data_list) == 0:
                continue
            
            # 获取第一个OBB（通常只有一个）
            car_obb = car_data_list[0]
            
            # 计算中心点
            center_point = self._convert_obb_to_center(car_obb)
            
            # 判断在哪条道路上
            road_name = self.car_in_which_road(car_obb)
            
            # 判断靠近哪个建筑物
            near_building = self.car_close_to_which_building(car_obb)
            
            results.append({
                "car_id": car_id,
                "road_name": road_name if road_name else "未知道路",
                "near_building": near_building if near_building else "无",
                "position": {
                    "x": round(center_point[0], 2),
                    "y": round(center_point[1], 2)
                }
            })
        
        return results
