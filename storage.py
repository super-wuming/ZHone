import json
import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon


# 全局图形数据存储数组
shapes_data = []

class ShapeData:
    """图形数据类，用于存储和管理图形信息"""
    
    def __init__(self, name, coordinates, shape_type, color='blue', linewidth=2, 
                 sub_shapes=None, object_type=None):
        self.name = name
        self.coordinates = coordinates
        self.shape_type = shape_type  # 'polygon', 'line', 'point', 'complex', etc.
        self.color = color
        self.linewidth = linewidth
        self.object_type = object_type  # 物体类型标记，如 'door', 'window', 'furniture'
        self.sub_shapes = sub_shapes if sub_shapes else []  # 子图形列表，用于复杂物体
        
        # 自动设置物体类型标记
        if object_type is None:
            if 'door' in name.lower():
                self.object_type = 'door'
            elif 'window' in name.lower():
                self.object_type = 'window'
            elif 'furniture' in name.lower():
                self.object_type = 'furniture'
            else:
                self.object_type = 'unknown'
    
    def get_x_coords(self):
        """获取所有x坐标"""
        return [coord[0] for coord in self.coordinates]
    
    def get_y_coords(self):
        """获取所有y坐标"""
        return [coord[1] for coord in self.coordinates]
    
    def to_dict(self):
        """转换为字典格式"""
        return {
            'name': self.name,
            'coordinates': self.coordinates,
            'shape_type': self.shape_type,
            'color': self.color,
            'linewidth': self.linewidth,
            'object_type': self.object_type,
            'sub_shapes': [shape.to_dict() for shape in self.sub_shapes]
        }

def add_shape(name, coordinates, shape_type='polygon', color='blue', linewidth=2, 
                object_type=None, sub_shapes=None):
    """添加图形到全局存储数组"""
    shape = ShapeData(name, coordinates, shape_type, color, linewidth, sub_shapes, object_type)
    shapes_data.append(shape)
    return shape

def get_all_shapes():
    """获取所有图形数据"""
    return shapes_data

def get_shape_by_name(name):
    """根据名称获取图形数据"""
    for shape in shapes_data:
        if shape.name == name:
            return shape
    return None

def get_shapes_by_object_type(object_type):
    """根据物体类型获取图形数据"""
    return [shape for shape in shapes_data if shape.object_type == object_type]

def create_complex_object(name, sub_shapes, color='purple', linewidth=2, object_type='complex'):
    """创建复杂物体（由多个子图形组成）"""
    # 计算复杂物体的边界框坐标
    all_coordinates = []
    for sub_shape in sub_shapes:
        all_coordinates.extend(sub_shape.coordinates)
    
    # 创建复杂物体
    complex_shape = ShapeData(name, all_coordinates, 'complex', color, linewidth, sub_shapes, object_type)
    shapes_data.append(complex_shape)
    return complex_shape

def create_rectangle(name, x, y, width, height, color='green', linewidth=2):
    """创建矩形"""
    coordinates = [
        [x, y],
        [x + width, y],
        [x + width, y + height],
        [x, y + height],
        [x, y]  # 闭合多边形
    ]
    return add_shape(name, coordinates, 'polygon', color, linewidth, 'rectangle')

def create_sector(name, center_x, center_y, radius, start_angle, end_angle, 
                  segments=20, color='orange', linewidth=2):
    """创建扇形（圆弧段）"""
    import math
    
    coordinates = [[center_x, center_y]]  # 中心点
    
    # 计算扇形的边界点
    angle_step = (end_angle - start_angle) / segments
    for i in range(segments + 1):
        angle = math.radians(start_angle + i * angle_step)
        x = center_x + radius * math.cos(angle)
        y = center_y + radius * math.sin(angle)
        coordinates.append([x, y])
    
    coordinates.append([center_x, center_y])  # 回到中心点
    
    return add_shape(name, coordinates, 'polygon', color, linewidth, 'sector')

# ======================= 碰撞检测功能 =======================

def get_bounding_box(coordinates):
    """获取坐标点的边界框"""
    if not coordinates:
        return None
    
    x_coords = [coord[0] for coord in coordinates]
    y_coords = [coord[1] for coord in coordinates]
    
    return {
        'min_x': min(x_coords),
        'max_x': max(x_coords),
        'min_y': min(y_coords),
        'max_y': max(y_coords),
        'width': max(x_coords) - min(x_coords),
        'height': max(y_coords) - min(y_coords)
    }

def export_object_positions(file_path="object_positions.json", placement_success=True):
    """
    导出当前存储的物体中心点坐标和旋转角度到JSON文件
    
    参数:
    - file_path: 输出JSON文件的路径
    - placement_success: 是否所有物体都放置成功（没有放置失败的物体）
    
    返回:
    - bool: 导出是否成功
    """
    try:
        # 创建存储物体位置信息的字典
        positions_data = {}
        
        # 遍历所有图形数据
        for shape in shapes_data:
            # 只处理家具类型的物体，跳过边界、门等辅助图形
            if shape.object_type == 'furniture' and shape.coordinates:
                # 计算物体中心点
                x_coords = shape.get_x_coords()
                y_coords = shape.get_y_coords()
                
                if len(x_coords) > 0 and len(y_coords) > 0:
                    center_x = sum(x_coords) / len(x_coords)
                    center_y = sum(y_coords) / len(y_coords)
                    
                    # 计算旋转角度（基于物体的主要方向）
                    rotation_angle = calculate_rotation_angle(shape.coordinates)
                    
                    # 按照格式存储数据："物体名称": [[中心点坐标], [旋转角度]]
                    positions_data[shape.name] = [
                        [round(center_x, 2), round(center_y, 2)],
                        [round(rotation_angle, 2)]
                    ]
        
        # 如果没有任何家具物体，返回空字典
        if not positions_data:
            print("警告：没有找到家具类型的物体数据")
            positions_data = {}
        
        # 添加放置成功状态
        output_data = {
            "placement_success": placement_success,
            "objects": positions_data
        }
        
        # 写入JSON文件
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, ensure_ascii=False, indent=2)
        
        print(f"成功导出 {len(positions_data)} 个物体的位置信息到: {file_path}")
        print(f"放置状态: {'成功' if placement_success else '有失败'}")
        return True
        
    except Exception as e:
        print(f"导出物体位置信息时出错: {e}")
        return False

def calculate_rotation_angle(coordinates):
    """
    计算多边形的旋转角度（基于最长边的方向）
    
    参数:
    - coordinates: 多边形的坐标列表
    
    返回:
    - angle: 旋转角度（度）
    """
    if len(coordinates) < 3:
        return 0.0
    
    # 找到最长的边
    max_length = 0
    longest_edge_angle = 0
    
    for i in range(len(coordinates)):
        p1 = coordinates[i]
        p2 = coordinates[(i + 1) % len(coordinates)]
        
        # 计算边的长度
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        length = (dx**2 + dy**2)**0.5
        
        # 计算边的角度
        angle = math.degrees(math.atan2(dy, dx))
        
        if length > max_length:
            max_length = length
            longest_edge_angle = angle
    
    # 确保角度在0-360度范围内
    longest_edge_angle = longest_edge_angle % 360
    if longest_edge_angle < 0:
        longest_edge_angle += 360
    
    return longest_edge_angle
    
    x_coords = [coord[0] for coord in coordinates]
    y_coords = [coord[1] for coord in coordinates]
    
    return {
        'min_x': min(x_coords),
        'max_x': max(x_coords),
        'min_y': min(y_coords),
        'max_y': max(y_coords),
        'width': max(x_coords) - min(x_coords),
        'height': max(y_coords) - min(y_coords)
    }

def is_point_in_polygon(point, polygon):
    """判断点是否在多边形内部（射线法）"""
    x, y = point
    n = len(polygon)
    inside = False
    
    p1x, p1y = polygon[0]
    for i in range(1, n + 1):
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

def is_polygon_inside_boundary(polygon, boundary, allow_touching=True):
    """判断多边形是否完全在边界内部"""
    # 检查所有顶点是否在边界内
    for vertex in polygon:
        if not is_point_in_polygon(vertex, boundary):
            # 如果允许贴墙，检查是否在边界上
            if not allow_touching or not is_point_on_boundary(vertex, boundary):
                return False
    return True

def is_point_on_boundary(point, boundary, tolerance=1e-6):
    """判断点是否在边界上（允许一定的容差）"""
    x, y = point
    n = len(boundary)
    
    for i in range(n):
        p1 = boundary[i]
        p2 = boundary[(i + 1) % n]
        
        # 计算点到线段的距离
        if is_point_on_segment(point, p1, p2, tolerance):
            return True
    
    return False

def is_point_on_segment(point, p1, p2, tolerance=1e-6):
    """判断点是否在线段上"""
    px, py = point
    x1, y1 = p1
    x2, y2 = p2
    
    # 检查点是否在线段的边界框内
    if min(x1, x2) - tolerance <= px <= max(x1, x2) + tolerance and \
       min(y1, y2) - tolerance <= py <= max(y1, y2) + tolerance:
        
        # 检查点是否在线段上（共线且在线段范围内）
        cross_product = (py - y1) * (x2 - x1) - (px - x1) * (y2 - y1)
        if abs(cross_product) <= tolerance:
            return True
    
    return False

def do_polygons_overlap(polygon1, polygon2, allow_touching=True):
    """判断两个多边形是否重叠（分离轴定理简化版）"""
    # 快速边界框检测
    bbox1 = get_bounding_box(polygon1)
    bbox2 = get_bounding_box(polygon2)
    
    if bbox1['max_x'] < bbox2['min_x'] or bbox1['min_x'] > bbox2['max_x'] or \
       bbox1['max_y'] < bbox2['min_y'] or bbox1['min_y'] > bbox2['max_y']:
        return False
    
    # 检查多边形1的顶点是否在多边形2内部
    for vertex in polygon1:
        if is_point_in_polygon(vertex, polygon2):
            # 如果允许贴墙，检查是否在边界上
            if not allow_touching or not is_point_on_boundary(vertex, polygon2):
                return True
    
    # 检查多边形2的顶点是否在多边形1内部
    for vertex in polygon2:
        if is_point_in_polygon(vertex, polygon1):
            # 如果允许贴墙，检查是否在边界上
            if not allow_touching or not is_point_on_boundary(vertex, polygon1):
                return True
    
    return False

def can_place_object_in_room(object_coords, room_boundary, existing_objects=None, 
                            allow_touching_walls=True, allow_touching_objects=False):
    """
    判断物体是否可以放置在房间内
    
    参数:
    - object_coords: 物体的坐标列表
    - room_boundary: 房间边界的坐标列表
    - existing_objects: 已放置物体的坐标列表
    - allow_touching_walls: 是否允许物体贴墙放置
    - allow_touching_objects: 是否允许物体接触其他物体
    
    返回: (是否可以放置, 错误信息)
    """
    
    # 1. 检查物体是否完全在房间边界内
    if not is_polygon_inside_boundary(object_coords, room_boundary, allow_touching_walls):
        return False, "物体超出房间边界"
    
    # 2. 检查与现有物体的重叠
    if existing_objects:
        for existing_obj in existing_objects:
            if do_polygons_overlap(object_coords, existing_obj, allow_touching_objects):
                return False, f"物体与现有物体重叠"
    
    return True, "可以放置"

def find_valid_placement(object_coords, room_boundary, existing_objects=None, 
                        step_size=5, max_iterations=1000):
    """
    为物体寻找有效的放置位置
    
    参数:
    - object_coords: 物体的相对坐标（相对于物体中心）
    - room_boundary: 房间边界
    - existing_objects: 已放置物体
    - step_size: 搜索步长
    - max_iterations: 最大迭代次数
    
    返回: (是否找到位置, 最佳位置坐标, 错误信息)
    """
    
    # 获取物体的边界框
    obj_bbox = get_bounding_box(object_coords)
    room_bbox = get_bounding_box(room_boundary)
    
    # 计算搜索范围
    min_x = room_bbox['min_x'] + obj_bbox['width']/2
    max_x = room_bbox['max_x'] - obj_bbox['width']/2
    min_y = room_bbox['min_y'] + obj_bbox['height']/2
    max_y = room_bbox['max_y'] - obj_bbox['height']/2
    
    # 随机搜索有效位置
    import random
    
    for i in range(max_iterations):
        # 随机生成位置
        center_x = random.uniform(min_x, max_x)
        center_y = random.uniform(min_y, max_y)
        
        # 计算物体在新位置的坐标
        translated_coords = []
        for coord in object_coords:
            dx = coord[0] - obj_bbox['min_x'] - obj_bbox['width']/2
            dy = coord[1] - obj_bbox['min_y'] - obj_bbox['height']/2
            translated_coords.append([center_x + dx, center_y + dy])
        
        # 检查是否可以放置
        can_place, message = can_place_object_in_room(
            translated_coords, room_boundary, existing_objects,
            allow_touching_walls=True, allow_touching_objects=False
        )
        
        if can_place:
            return True, (center_x, center_y), "找到有效位置"
    
    return False, None, "无法找到有效位置，请尝试调整物体大小或房间布局"

def auto_place_objects(room_boundary, objects_to_place, existing_objects=None):
    """
    自动放置多个物体
    
    参数:
    - room_boundary: 房间边界
    - objects_to_place: 要放置的物体列表，每个物体包含名称和相对坐标
    - existing_objects: 已放置物体
    
    返回: (是否全部放置成功, 放置结果列表, 错误信息)
    """
    
    placed_objects = []
    if existing_objects:
        placed_objects.extend(existing_objects)
    
    placement_results = []
    
    for obj_name, obj_coords in objects_to_place:
        success, position, message = find_valid_placement(
            obj_coords, room_boundary, placed_objects
        )
        
        if success:
            # 计算物体在最终位置的坐标
            obj_bbox = get_bounding_box(obj_coords)
            final_coords = []
            for coord in obj_coords:
                dx = coord[0] - obj_bbox['min_x'] - obj_bbox['width']/2
                dy = coord[1] - obj_bbox['min_y'] - obj_bbox['height']/2
                final_coords.append([position[0] + dx, position[1] + dy])
            
            placed_objects.append(final_coords)
            placement_results.append({
                'name': obj_name,
                'position': position,
                'coordinates': final_coords,
                'success': True,
                'message': message
            })
        else:
            placement_results.append({
                'name': obj_name,
                'position': None,
                'coordinates': None,
                'success': False,
                'message': message
            })
    
    all_success = all(result['success'] for result in placement_results)
    return all_success, placement_results, "所有物体放置完成"

def clear_shapes():
    """清空所有图形数据"""
    shapes_data.clear()

def draw_fridge_internal_graphics(ax, fridge_coords):
    """
    绘制冰箱内部图形
    
    在冰箱内部，沿着短边方向，在距离短边一半的位置画一条线
    即：找到两条短边，在短边的中点位置，沿着长边方向画一条线
    
    参数:
    - ax: matplotlib的坐标轴对象
    - fridge_coords: 冰箱的四个角坐标（顺时针或逆时针顺序）
    """
    if len(fridge_coords) < 4:
        return  # 不是有效的矩形坐标
    
    # 计算冰箱的边长
    edges = []
    for i in range(4):
        p1 = fridge_coords[i]
        p2 = fridge_coords[(i + 1) % 4]
        edge_length = ((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)**0.5
        edges.append((edge_length, i, p1, p2))
    
    # 按边长排序，找出短边和长边
    edges.sort(key=lambda x: x[0])
    
    # 最短的两条边（短边）
    short_edges = edges[:2]
    # 最长的两条边（长边）
    long_edges = edges[2:]
    
    # 计算短边的长度（取两个短边的平均值）
    short_edge_length = (short_edges[0][0] + short_edges[1][0]) / 2
    
    # 计算短边一半的距离
    half_short_edge = short_edge_length / 2
    
    # 找到两条长边，在距离短边一半的位置取点
    points_to_connect = []
    
    for i, long_edge in enumerate(long_edges):
        edge_length, edge_index, p1, p2 = long_edge
        
        # 计算长边的方向向量
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        edge_length_actual = (dx**2 + dy**2)**0.5
        
        if edge_length_actual > 0:
            # 归一化方向向量
            direction_x = dx / edge_length_actual
            direction_y = dy / edge_length_actual
            
            # 在长边上，距离一端为"短边一半距离"的位置取点
            # 第一条长边从p1开始，第二条长边从p2开始（反向）
            # 这样两个点会在矩形的同一侧
            if i == 0:
               # 第二条长边：从p2开始，反向移动
                point_x = p2[0] - direction_x * half_short_edge
                point_y = p2[1] - direction_y * half_short_edge
            else:
                   # 第一条长边：从p1开始，沿着长边方向移动
                point_x = p1[0] + direction_x * half_short_edge
                point_y = p1[1] + direction_y * half_short_edge
              
            
            points_to_connect.append((point_x, point_y))
    
    # 如果成功找到两个点，将它们相连
    if len(points_to_connect) == 2:
        point1, point2 = points_to_connect
        
        # 获取短边的端点（用于绘制边框）
        short_edge_endpoints = []
        for short_edge in short_edges:
            edge_length, edge_index, p1, p2 = short_edge
            short_edge_endpoints.append((p1, p2))
        
        # 确定哪条短边与我们的点相邻
        # 找到与point1和point2最近的短边端点
        def distance(p1, p2):
            return ((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)**0.5
        
        # 找到与point1最近的短边端点
        nearest_to_p1 = None
        min_dist_p1 = float('inf')
        for p1, p2 in short_edge_endpoints:
            d1 = distance(point1, p1)
            d2 = distance(point1, p2)
            if d1 < min_dist_p1:
                min_dist_p1 = d1
                nearest_to_p1 = p1
            if d2 < min_dist_p1:
                min_dist_p1 = d2
                nearest_to_p1 = p2
        
        # 找到与point2最近的短边端点
        nearest_to_p2 = None
        min_dist_p2 = float('inf')
        for p1, p2 in short_edge_endpoints:
            d1 = distance(point2, p1)
            d2 = distance(point2, p2)
            if d1 < min_dist_p2:
                min_dist_p2 = d1
                nearest_to_p2 = p1
            if d2 < min_dist_p2:
                min_dist_p2 = d2
                nearest_to_p2 = p2
        
        # 绘制连接线（与冰箱边框相同的蓝色，实线）
        ax.plot([point1[0], point2[0]], [point1[1], point2[1]], 
               color='blue', linewidth=2, linestyle='-', alpha=0.8)
        
        # 标记两个点（使用蓝色）
        ax.scatter([point1[0], point2[0]], [point1[1], point2[1]], 
                  color='blue', s=50, alpha=0.8)
        
        # 绘制长边的部分（从短边端点到坐标点）
        # 长边1：从p1到point1（短边端点到坐标点）
        # 长边2：从point2到p2（坐标点到短边端点）
        for i, long_edge in enumerate(long_edges):
            edge_length, edge_index, p1, p2 = long_edge
            
            if i == 0:
                # 第一条长边：从p1到point1（短边端点到坐标点）
                ax.plot([p1[0], point1[0]], [p1[1], point1[1]], 
                       color='blue', linewidth=2, linestyle='-', alpha=0.8)
            else:
                # 第二条长边：从point2到p2（坐标点到短边端点）
                ax.plot([point2[0], p2[0]], [point2[1], p2[1]], 
                       color='blue', linewidth=2, linestyle='-', alpha=0.8)
        
        # 绘制另一条短边（完整显示）
        # 找到与nearest_to_p1和nearest_to_p2不匹配的短边
        for short_edge in short_edges:
            edge_length, edge_index, p1, p2 = short_edge
            # 检查这条短边是否包含nearest_to_p1或nearest_to_p2
            is_adjacent_short_edge = (
                (abs(p1[0] - nearest_to_p1[0]) < 1 and abs(p1[1] - nearest_to_p1[1]) < 1) or
                (abs(p2[0] - nearest_to_p1[0]) < 1 and abs(p2[1] - nearest_to_p1[1]) < 1) or
                (abs(p1[0] - nearest_to_p2[0]) < 1 and abs(p1[1] - nearest_to_p2[1]) < 1) or
                (abs(p2[0] - nearest_to_p2[0]) < 1 and abs(p2[1] - nearest_to_p2[1]) < 1)
            )
            if not is_adjacent_short_edge:
                # 这是另一条短边，完整显示
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]], 
                       color='blue', linewidth=2, linestyle='-', alpha=0.8)
                break
        
        # 计算两条长边的角度
        long_edge_angles = []
        for long_edge in long_edges:
            edge_length, edge_index, p1, p2 = long_edge
            dx = p2[0] - p1[0]
            dy = p2[1] - p1[1]
            angle = math.degrees(math.atan2(dy, dx))
            long_edge_angles.append(angle)
        
        # 在两个点分别画90度扇形
        # 扇形的半径为短边的一半
        radius = half_short_edge
        
        for i, (center_point, long_edge_angle) in enumerate(zip(points_to_connect, long_edge_angles)):
            # 计算从这个圆心指向另一个圆心的角度（新边对该圆心的角度）
            if i == 0:
                # 第一个点：指向第二个点
                other_point = points_to_connect[1]
            else:
                # 第二个点：指向第一个点
                other_point = points_to_connect[0]
            
            to_other_dx = other_point[0] - center_point[0]
            to_other_dy = other_point[1] - center_point[1]
            new_line_angle = math.degrees(math.atan2(to_other_dy, to_other_dx))
            
            # 确定扇形的起始和结束角度
            # 都以新边角度为起始，一个顺时针90度，一个逆时针90度
            start_angle = new_line_angle % 360  # 确保在0-360范围内
            
            if i == 0:
                # 第一个点：顺时针画90度（角度减小）
                end_angle = (new_line_angle - 90) % 360
            else:
                # 第二个点：逆时针画90度（角度增加）
                end_angle = (new_line_angle + 90) % 360
            
            # 绘制扇形
            draw_sector(ax, center_point[0], center_point[1], radius, 
                       start_angle, end_angle, color='orange', alpha=0.3)
        
        return True
    
    return False


def draw_sector(ax, center_x, center_y, radius, start_angle, end_angle, 
                segments=30, color='orange', alpha=0.3, linewidth=1):
    """
    绘制扇形
    
    参数:
    - ax: matplotlib的坐标轴对象
    - center_x, center_y: 圆心坐标
    - radius: 半径
    - start_angle: 起始角度（度）
    - end_angle: 结束角度（度）
    - segments: 分段数
    - color: 颜色
    - alpha: 透明度
    - linewidth: 线宽
    """
    # 将角度归一化到0-360范围
    start_angle = start_angle % 360
    end_angle = end_angle % 360
    
    # 计算角度差（考虑顺时针和逆时针方向）
    angle_diff_cw = (start_angle - end_angle) % 360  # 顺时针角度差
    angle_diff_ccw = (end_angle - start_angle) % 360  # 逆时针角度差
    
    # 确定绘制方向：选择角度差为90度的方向
    if abs(angle_diff_cw - 90) < 0.1:
        # 顺时针90度
        direction = -1  # 角度递减
    elif abs(angle_diff_ccw - 90) < 0.1:
        # 逆时针90度
        direction = 1  # 角度递增
    else:
        # 默认逆时针90度
        direction = 1
        end_angle = (start_angle + 90) % 360
    
    # 生成扇形的点
    angles_deg = []
    for i in range(segments + 1):
        if direction == 1:
            # 逆时针：角度递增
            angle = (start_angle + 90 * i / segments) % 360
        else:
            # 顺时针：角度递减
            angle = (start_angle - 90 * i / segments) % 360
        angles_deg.append(angle)
    
    # 扇形的边界点
    x_points = [center_x]
    y_points = [center_y]
    
    for angle_deg in angles_deg:
        angle_rad = math.radians(angle_deg)
        x = center_x + radius * math.cos(angle_rad)
        y = center_y + radius * math.sin(angle_rad)
        x_points.append(x)
        y_points.append(y)
    
    # 回到圆心，闭合扇形
    x_points.append(center_x)
    y_points.append(center_y)
    
    # 绘制填充的扇形
    ax.fill(x_points, y_points, color=color, alpha=alpha)
    
    # 绘制扇形边界线
    ax.plot(x_points, y_points, color=color, linewidth=linewidth)
    
    # 绘制两条半径线
    ax.plot([center_x, center_x + radius * math.cos(math.radians(start_angle))],
           [center_y, center_y + radius * math.sin(math.radians(start_angle))],
           color=color, linewidth=linewidth)
    ax.plot([center_x, center_x + radius * math.cos(math.radians(end_angle))],
           [center_y, center_y + radius * math.sin(math.radians(end_angle))],
           color=color, linewidth=linewidth)


def plot_shapes(figsize=(12, 8), title="平面直角坐标系图形"):
    """绘制所有存储的图形"""
    if not shapes_data:
        print("没有图形数据可绘制")
        return
    
    fig, ax = plt.subplots(figsize=figsize)
    
    # 设置坐标轴
    ax.set_aspect('equal')
    ax.grid(True, alpha=0.3)
    ax.set_title(title)
    ax.set_xlabel('X坐标')
    ax.set_ylabel('Y坐标')
    
    # 绘制所有图形
    for shape in shapes_data:
        if shape.shape_type == 'polygon':
            # 检查是否需要显示轮廓（颜色不为'none'）
            if shape.color != 'none':
                # 如果是冰箱，使用自定义绘制（不绘制原始边框）
                if shape.name.lower() == 'fridge' and len(shape.coordinates) >= 4:
                    # 绘制冰箱内部图形（包括自定义边框）
                    draw_fridge_internal_graphics(ax, shape.coordinates)
                else:
                    # 绘制多边形（非冰箱物体）
                    polygon = Polygon(shape.coordinates, closed=True, 
                                    fill=False, edgecolor=shape.color, 
                                    linewidth=shape.linewidth)
                    ax.add_patch(polygon)
                
                # 标记顶点（扇形区域不显示顶点标记，冰箱也不显示顶点）
                if shape.object_type != 'door_area_inward' and shape.name.lower() != 'fridge':
                    x_coords = shape.get_x_coords()
                    y_coords = shape.get_y_coords()
                    ax.scatter(x_coords, y_coords, color=shape.color, s=30, alpha=0.7)
            
            # 添加物体名称标签（多边形）- 只在需要显示时添加
            if shape.coordinates and shape.color != 'none':
                center_x = sum(shape.get_x_coords()) / len(shape.coordinates)
                center_y = sum(shape.get_y_coords()) / len(shape.coordinates)
                
                # 计算物体的宽度和高度，用于调整字体大小
                x_coords = shape.get_x_coords()
                y_coords = shape.get_y_coords()
                width = max(x_coords) - min(x_coords)
                height = max(y_coords) - min(y_coords)
                
                # 根据物体大小动态调整字体大小
                min_dimension = min(width, height)
                fontsize = max(6, min(10, min_dimension / 50))  # 字体大小在6-10之间
                
                # 添加换行支持，长名称自动换行
                name_text = shape.name
                if len(name_text) > 8:  # 如果名称过长，添加换行
                    # 在适当位置插入换行符
                    if '-' in name_text:
                        name_text = name_text.replace('-', '\n')
                    else:
                        # 在中间位置插入换行符
                        mid = len(name_text) // 2
                        name_text = name_text[:mid] + '\n' + name_text[mid:]
                
                ax.text(center_x, center_y, name_text, 
                       fontsize=fontsize, ha='center', va='center', 
                       bbox=dict(boxstyle="round,pad=0.1", facecolor='white', alpha=0.9))
            
        elif shape.shape_type == 'line':
            # 绘制线段
            x_coords = shape.get_x_coords()
            y_coords = shape.get_y_coords()
            ax.plot(x_coords, y_coords, color=shape.color, 
                   linewidth=shape.linewidth)
            
            # 添加物体名称标签（线段）
            if shape.coordinates:
                center_x = sum(shape.get_x_coords()) / len(shape.coordinates)
                center_y = sum(shape.get_y_coords()) / len(shape.coordinates)
                
                # 计算线段的长度，用于调整字体大小
                x_coords = shape.get_x_coords()
                y_coords = shape.get_y_coords()
                length = ((max(x_coords) - min(x_coords))**2 + (max(y_coords) - min(y_coords))**2)**0.5
                
                # 根据线段长度动态调整字体大小
                fontsize = max(6, min(10, length / 100))  # 字体大小在6-10之间
                
                # 添加换行支持，长名称自动换行
                name_text = shape.name
                if len(name_text) > 8:  # 如果名称过长，添加换行
                    if '-' in name_text:
                        name_text = name_text.replace('-', '\n')
                    else:
                        mid = len(name_text) // 2
                        name_text = name_text[:mid] + '\n' + name_text[mid:]
                
                ax.text(center_x, center_y, name_text, 
                       fontsize=fontsize, ha='center', va='center', 
                       bbox=dict(boxstyle="round,pad=0.1", facecolor='white', alpha=0.9))
            
        elif shape.shape_type == 'point':
            # 绘制点
            x_coords = shape.get_x_coords()
            y_coords = shape.get_y_coords()
            ax.scatter(x_coords, y_coords, color=shape.color, s=50)
            
            # 添加物体名称标签（点）
            if shape.coordinates:
                center_x = sum(shape.get_x_coords()) / len(shape.coordinates)
                center_y = sum(shape.get_y_coords()) / len(shape.coordinates)
                
                # 点物体使用较小的固定字体大小
                fontsize = 8
                
                # 添加换行支持，长名称自动换行
                name_text = shape.name
                if len(name_text) > 8:  # 如果名称过长，添加换行
                    if '-' in name_text:
                        name_text = name_text.replace('-', '\n')
                    else:
                        mid = len(name_text) // 2
                        name_text = name_text[:mid] + '\n' + name_text[mid:]
                
                ax.text(center_x, center_y, name_text, 
                       fontsize=fontsize, ha='center', va='center', 
                       bbox=dict(boxstyle="round,pad=0.1", facecolor='white', alpha=0.9))
            
        elif shape.shape_type == 'complex':
            # 绘制复杂物体（绘制所有子图形）
            for sub_shape in shape.sub_shapes:
                if sub_shape.shape_type == 'polygon':
                    polygon = Polygon(sub_shape.coordinates, closed=True, 
                                    fill=False, edgecolor=sub_shape.color, 
                                    linewidth=sub_shape.linewidth)
                    ax.add_patch(polygon)
                elif sub_shape.shape_type == 'line':
                    x_coords = sub_shape.get_x_coords()
                    y_coords = sub_shape.get_y_coords()
                    ax.plot(x_coords, y_coords, color=sub_shape.color, 
                           linewidth=sub_shape.linewidth)
            
            # 标记复杂物体的中心点
            if shape.coordinates:
                center_x = sum(shape.get_x_coords()) / len(shape.coordinates)
                center_y = sum(shape.get_y_coords()) / len(shape.coordinates)
                ax.scatter([center_x], [center_y], color=shape.color, s=100, marker='*')
                
                # 添加物体名称标签
                # 复杂物体使用固定字体大小
                fontsize = 9
                
                # 添加换行支持，长名称自动换行
                name_text = shape.name
                if len(name_text) > 8:  # 如果名称过长，添加换行
                    if '-' in name_text:
                        name_text = name_text.replace('-', '\n')
                    else:
                        mid = len(name_text) // 2
                        name_text = name_text[:mid] + '\n' + name_text[mid:]
                
                ax.text(center_x, center_y, name_text, 
                       fontsize=fontsize, ha='center', va='center', 
                       bbox=dict(boxstyle="round,pad=0.1", facecolor='white', alpha=0.9))
    
    # 自动调整坐标轴范围
    all_x = []
    all_y = []
    for shape in shapes_data:
        all_x.extend(shape.get_x_coords())
        all_y.extend(shape.get_y_coords())
    
    if all_x and all_y:
        x_margin = (max(all_x) - min(all_x)) * 0.1
        y_margin = (max(all_y) - min(all_y)) * 0.1
        ax.set_xlim(min(all_x) - x_margin, max(all_x) + x_margin)
        ax.set_ylim(min(all_y) - y_margin, max(all_y) + y_margin)
    
    plt.tight_layout()
    return fig, ax

def load_json_data(file_path, auto_add_shapes=True):
    """
    从JSON文件加载数据
    
    参数:
    - file_path: JSON文件路径
    - auto_add_shapes: 是否自动添加图形到存储（默认为True）
    
    返回: JSON数据字典
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        
        if auto_add_shapes:
            loaded_count = 0
            
            # 添加boundary多边形（轮廓数据）
            if 'boundary' in data:
                add_shape('boundary', data['boundary'], 'polygon', 'black', 3)
                loaded_count += 1
                print(f"成功加载轮廓数据")
            
            # 添加door线段（门数据）
            if 'door' in data:
                add_shape('door', data['door'], 'line', 'red', 4)
                loaded_count += 1
                print(f"成功加载门数据")
            
            if loaded_count == 0:
                print(f"警告：文件 {file_path} 中没有找到轮廓或门数据")
            else:
                print(f"成功从 {file_path} 加载 {loaded_count} 个图形数据")
        else:
            print(f"成功从 {file_path} 读取数据（不自动添加图形）")
        
        return data
        
    except FileNotFoundError:
        print(f"文件 {file_path} 不存在")
        return None
    except json.JSONDecodeError:
        print(f"文件 {file_path} JSON格式错误")
        return None
    except Exception as e:
        print(f"加载文件时出错: {e}")
        return None