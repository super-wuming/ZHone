
def determine_polygon_direction(coordinates):
    """
    判断多边形的方向（顺时针或逆时针）
    
    参数:
    - coordinates: 多边形的坐标列表，格式为 [[x1,y1], [x2,y2], ..., [xn,yn]]
    
    返回:
    - direction: 字符串，表示方向 ('clockwise' 或 'counterclockwise')
    - area_sign: 数值，正数表示逆时针，负数表示顺时针
    """
    
    if len(coordinates) < 3:
        raise ValueError("多边形至少需要3个顶点")
    
    # 使用鞋带公式计算有向面积
    n = len(coordinates)
    area = 0.0
    
    for i in range(n):
        j = (i + 1) % n
        x_i, y_i = coordinates[i]
        x_j, y_j = coordinates[j]
        area += (x_j - x_i) * (y_j + y_i)
    
    # 面积的正负号表示方向
    # 正数：逆时针 (counterclockwise)
    # 负数：顺时针 (clockwise)
    area_sign = area
    
    if area_sign > 0:
        direction = 'counterclockwise'
    elif area_sign < 0:
        direction = 'clockwise'
    else:
        # 面积为0，可能是退化多边形或直线
        direction = 'degenerate'
    
    return direction, area_sign

def analyze_polygon_geometry(coordinates):
    """
    分析多边形的几何特性
    
    参数:
    - coordinates: 多边形的坐标列表
    
    返回:
    - dict: 包含多边形各种几何信息的字典
    """
    
    direction, area_sign = determine_polygon_direction(coordinates)
    
    # 计算多边形面积（绝对值）
    n = len(coordinates)
    area = 0.0
    
    for i in range(n):
        j = (i + 1) % n
        x_i, y_i = coordinates[i]
        x_j, y_j = coordinates[j]
        area += x_i * y_j - x_j * y_i
    
    area = abs(area) / 2.0
    
    # 计算周长
    perimeter = 0.0
    for i in range(n):
        j = (i + 1) % n
        x_i, y_i = coordinates[i]
        x_j, y_j = coordinates[j]
        perimeter += ((x_j - x_i)**2 + (y_j - y_i)**2)**0.5
    
    # 获取边界框
    x_coords = [coord[0] for coord in coordinates]
    y_coords = [coord[1] for coord in coordinates]
    
    bbox = {
        'min_x': min(x_coords),
        'max_x': max(x_coords),
        'min_y': min(y_coords),
        'max_y': max(y_coords),
        'width': max(x_coords) - min(x_coords),
        'height': max(y_coords) - min(y_coords)
    }
    
    # 计算中心点
    center_x = sum(x_coords) / n
    center_y = sum(y_coords) / n
    
    return {
        'direction': direction,
        'area_sign': area_sign,
        'area': area,
        'perimeter': perimeter,
        'vertex_count': n,
        'bounding_box': bbox,
        'center': (center_x, center_y),
        'is_convex': check_convexity(coordinates),
        'is_simple': check_simplicity(coordinates)
    }

def check_convexity(coordinates):
    """
    检查多边形是否为凸多边形
    
    返回:
    - bool: True表示凸多边形，False表示凹多边形
    """
    n = len(coordinates)
    if n < 3:
        return False

def create_door_rectangle_inward(door_coords, door_width=400):
    """
    为内开门创建扇形占用区域
    
    参数:
    - door_coords: 门的坐标 [[x1,y1], [x2,y2]]
    - door_width: 扇形半径（默认400单位，使用门长度作为半径）
    
    返回:
    - sector_coords: 扇形区域的坐标列表
    """
    if len(door_coords) < 2:
        raise ValueError("门坐标需要至少2个点")
    
    # 获取门的起点和终点
    door_start = door_coords[0]
    door_end = door_coords[1]
    
    # 计算门的方向向量
    dx = door_end[0] - door_start[0]
    dy = door_end[1] - door_start[1]
    door_length = (dx**2 + dy**2)**0.5
    
    if door_length == 0:
        raise ValueError("门长度为0，无法创建扇形区域")
    
    # 归一化方向向量
    direction_x = dx / door_length
    direction_y = dy / door_length
    
    # 计算法向量（垂直于门的方向，指向房间内部）
    normal_x = -direction_y
    normal_y = direction_x
    
    # 确定圆心：选择门的铰链端（假设为起点）
    # 对于内开门，扇形以铰链端为圆心，向房间内展开
    center_x = door_start[0]
    center_y = door_start[1]
    
    # 使用门长度作为扇形半径
    radius = door_length
    
    # 计算扇形的起始和结束角度（90度扇形）
    # 起始角度：门边的方向
    start_angle = math.degrees(math.atan2(direction_y, direction_x))
    
    # 结束角度：起始角度 + 90度（向房间内展开）
    end_angle = start_angle + 90
    
    # 生成扇形区域的坐标点
    sector_coords = []
    
    # 添加圆心点
    sector_coords.append([center_x, center_y])
    
    # 生成扇形弧线上的点（每10度一个点）
    num_segments = 10  # 90度分成10段
    for i in range(num_segments + 1):
        angle = start_angle + (end_angle - start_angle) * i / num_segments
        angle_rad = math.radians(angle)
        
        # 计算弧线上的点坐标
        point_x = center_x + radius * math.cos(angle_rad)
        point_y = center_y + radius * math.sin(angle_rad)
        
        sector_coords.append([point_x, point_y])
    
    # 闭合扇形区域（回到圆心）
    sector_coords.append([center_x, center_y])
    
    return sector_coords
    
    # 计算所有相邻边的叉积符号
    signs = []
    
    for i in range(n):
        # 获取三个连续顶点
        a = coordinates[i]
        b = coordinates[(i + 1) % n]
        c = coordinates[(i + 2) % n]
        
        # 计算向量叉积
        cross_product = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        
        if cross_product != 0:
            signs.append(1 if cross_product > 0 else -1)
    
    # 如果所有叉积符号相同，则为凸多边形
    if len(set(signs)) == 1:
        return True
    else:
        return False

def check_simplicity(coordinates):
    """
    检查多边形是否为简单多边形（不自交）
    
    注意：这是一个简化版本，对于复杂多边形可能需要更复杂的算法
    
    返回:
    - bool: True表示简单多边形，False表示自交多边形
    """
    n = len(coordinates)
    
    # 简化检查：如果顶点数较少，假设为简单多边形
    # 对于实际应用，可能需要实现更复杂的线段相交检测
    if n <= 4:
        return True
    
    # 这里可以添加更复杂的自交检测算法
    # 暂时返回True，假设为简单多边形
    return True

def reverse_polygon_direction(coordinates):
    """
    反转多边形的方向
    
    参数:
    - coordinates: 原始多边形的坐标列表
    
    返回:
    - list: 方向反转后的坐标列表
    """
    # 反转坐标顺序（排除最后一个重复点）
    if len(coordinates) > 1 and coordinates[0] == coordinates[-1]:
        # 闭合多边形，保持闭合
        reversed_coords = coordinates[-2:0:-1] + [coordinates[0]]
    else:
        reversed_coords = coordinates[::-1]
    
    return reversed_coords

def normalize_polygon_direction(coordinates, target_direction='counterclockwise'):
    """
    将多边形标准化为指定的方向
    
    参数:
    - coordinates: 多边形的坐标列表
    - target_direction: 目标方向 ('counterclockwise' 或 'clockwise')
    
    返回:
    - list: 标准化方向后的坐标列表
    """
    current_direction, _ = determine_polygon_direction(coordinates)
    
    if current_direction != target_direction and current_direction != 'degenerate':
        return reverse_polygon_direction(coordinates)
    else:
        return coordinates.copy()

# ======================= 贴墙放置功能 =======================

def calculate_wall_direction(wall_start, wall_end):
    """
    计算墙边的方向向量
    
    参数:
    - wall_start: 墙边起点坐标 [x, y]
    - wall_end: 墙边终点坐标 [x, y]
    
    返回:
    - direction_vector: 方向向量 [dx, dy]
    - length: 墙边长度
    """
    dx = wall_end[0] - wall_start[0]
    dy = wall_end[1] - wall_start[1]
    length = (dx**2 + dy**2)**0.5
    
    if length > 0:
        return [dx/length, dy/length], length
    else:
        return [0, 0], 0

def calculate_normal_vector(direction_vector, clockwise=True):
    """
    计算法向量（垂直于墙边的向量）
    
    参数:
    - direction_vector: 墙边方向向量
    - clockwise: 是否为顺时针轮廓（默认为True）
    
    返回:
    - normal_vector: 法向量
    """
    dx, dy = direction_vector
    
    # 对于顺时针轮廓，法向量指向轮廓内部（右侧）
    if clockwise:
        # 旋转90度得到法向量
        return [-dy, dx]
    else:
        # 逆时针轮廓，法向量指向轮廓内部（左侧）
        return [dy, -dx]

def create_rectangle_coords(center_x, center_y, length, width, angle_degrees=0):
    """
    创建矩形坐标（考虑旋转）
    
    参数:
    - center_x, center_y: 中心点坐标
    - length: 长度（较长边）
    - width: 宽度（较短边）
    - angle_degrees: 旋转角度（度）
    
    返回:
    - coordinates: 矩形的坐标列表
    """
    import math
    
    # 转换为弧度
    angle_rad = math.radians(angle_degrees)
    
    # 矩形的半长和半宽
    half_length = length / 2
    half_width = width / 2
    
    # 矩形的四个角点（未旋转）
    corners = [
        [-half_length, -half_width],
        [half_length, -half_width],
        [half_length, half_width],
        [-half_length, half_width],
        [-half_length, -half_width]  # 闭合
    ]
    
    # 旋转并平移角点
    rotated_corners = []
    for x, y in corners:
        # 旋转
        rotated_x = x * math.cos(angle_rad) - y * math.sin(angle_rad)
        rotated_y = x * math.sin(angle_rad) + y * math.cos(angle_rad)
        
        # 平移
        rotated_corners.append([center_x + rotated_x, center_y + rotated_y])
    
    return rotated_corners

def calculate_distance_to_other_walls(rectangle_coords, room_boundary):
    """
    计算矩形到房间其他墙边的最小距离
    
    参数:
    - rectangle_coords: 矩形的坐标
    - room_boundary: 房间边界坐标
    
    返回:
    - min_distance: 最小距离
    """
    min_distance = float('inf')
    
    # 获取矩形的边界框
    rect_x = [coord[0] for coord in rectangle_coords]
    rect_y = [coord[1] for coord in rectangle_coords]
    rect_min_x, rect_max_x = min(rect_x), max(rect_x)
    rect_min_y, rect_max_y = min(rect_y), max(rect_y)
    
    # 获取房间的边界框
    room_x = [coord[0] for coord in room_boundary]
    room_y = [coord[1] for coord in room_boundary]
    room_min_x, room_max_x = min(room_x), max(room_x)
    room_min_y, room_max_y = min(room_y), max(room_y)
    
    # 计算到各个墙边的距离
    distances = [
        rect_max_x - room_min_x,  # 到左墙
        room_max_x - rect_min_x,  # 到右墙
        rect_max_y - room_min_y,  # 到下墙
        room_max_y - rect_min_y   # 到上墙
    ]
    
    return min(distances)

def calculate_overlap_length_with_opposite_wall(rectangle_coords, room_boundary, wall_index):
    """
    计算物体宽与对面墙边的重合长度
    
    参数:
    - rectangle_coords: 矩形的坐标
    - room_boundary: 房间边界坐标
    - wall_index: 当前墙边的索引
    
    返回:
    - overlap_length: 重合长度
    """
    # 获取矩形的边界框
    rect_x = [coord[0] for coord in rectangle_coords]
    rect_y = [coord[1] for coord in rectangle_coords]
    rect_min_x, rect_max_x = min(rect_x), max(rect_x)
    rect_min_y, rect_max_y = min(rect_y), max(rect_y)
    
    # 获取房间的边界框
    room_x = [coord[0] for coord in room_boundary]
    room_y = [coord[1] for coord in room_boundary]
    room_min_x, room_max_x = min(room_x), max(room_x)
    room_min_y, room_max_y = min(room_y), max(room_y)
    
    # 计算对面墙边的索引
    n = len(room_boundary)
    opposite_wall_index = (wall_index + n//2) % n
    
    # 获取当前墙边和对面墙边的方向
    wall_start = room_boundary[wall_index]
    wall_end = room_boundary[(wall_index + 1) % n]
    opposite_wall_start = room_boundary[opposite_wall_index]
    opposite_wall_end = room_boundary[(opposite_wall_index + 1) % n]
    
    # 判断墙边方向（水平或垂直）
    wall_is_horizontal = abs(wall_start[1] - wall_end[1]) < 1e-6
    
    if wall_is_horizontal:
        # 水平墙边：计算垂直方向的重合长度
        # 对面墙边的Y坐标范围
        opposite_min_y = min(opposite_wall_start[1], opposite_wall_end[1])
        opposite_max_y = max(opposite_wall_start[1], opposite_wall_end[1])
        
        # 矩形的Y坐标范围
        rect_min_y, rect_max_y = min(rect_y), max(rect_y)
        
        # 计算重合长度（在Y轴上的重叠）
        overlap_start = max(rect_min_y, opposite_min_y)
        overlap_end = min(rect_max_y, opposite_max_y)
        overlap_length = max(0, overlap_end - overlap_start)
    else:
        # 垂直墙边：计算水平方向的重合长度
        # 对面墙边的X坐标范围
        opposite_min_x = min(opposite_wall_start[0], opposite_wall_end[0])
        opposite_max_x = max(opposite_wall_start[0], opposite_wall_end[0])
        
        # 矩形的X坐标范围
        rect_min_x, rect_max_x = min(rect_x), max(rect_x)
        
        # 计算重合长度（在X轴上的重叠）
        overlap_start = max(rect_min_x, opposite_min_x)
        overlap_end = min(rect_max_x, opposite_max_x)
        overlap_length = max(0, overlap_end - overlap_start)
    
    return overlap_length

def wall_placement_score(rectangle_coords, room_boundary, wall_width, wall_index=None, has_collision=False, door_coords=None, wall_length=None, object_length=None):
    """
    计算贴墙放置的评分
    
    参数:
    - rectangle_coords: 矩形的坐标
    - room_boundary: 房间边界
    - wall_width: 物体的宽度
    - wall_index: 当前墙边的索引（可选，用于计算重合长度）
    - has_collision: 是否有碰撞（如果有碰撞，直接得0分）
    - door_coords: 门的坐标（可选，用于计算距离门的距离评分）
    - wall_length: 墙边长度（可选，用于计算墙边匹配评分）
    - object_length: 物体长度（可选，用于计算墙边匹配评分）
    
    返回:
    - score: 评分（0-100）
    """
    # 如果有碰撞，直接得0分
    if has_collision:
        return 0
    
    # 计算到其他墙边的最小距离
    min_distance = calculate_distance_to_other_walls(rectangle_coords, room_boundary)
    
    # 如果宽度与轮廓重合（距离为0），得最高分
    if min_distance <= 0.1:  # 使用小容差
        return 100
    
    # 评分标准：距离越小，分数越高
    # 使用指数衰减函数进行评分
    max_reasonable_distance = wall_width * 5  # 最大合理距离为5倍宽度
    
    if min_distance >= max_reasonable_distance:
        distance_score = 0
    else:
        # 线性评分：距离越近，分数越高
        distance_score = 100 * (1 - min_distance / max_reasonable_distance)
    
    # 计算重合长度评分（如果提供了墙边索引）
    overlap_score = 0
    if wall_index is not None:
        overlap_length = calculate_overlap_length_with_opposite_wall(rectangle_coords, room_boundary, wall_index)
        
        # 计算物体的长度（用于归一化重合长度）
        rect_x = [coord[0] for coord in rectangle_coords]
        rect_y = [coord[1] for coord in rectangle_coords]
        rect_length = max(max(rect_x) - min(rect_x), max(rect_y) - min(rect_y))
        
        if rect_length > 0:
            # 重合长度占物体长度的比例
            overlap_ratio = overlap_length / rect_length
            
            # 重合比例越高，分数越高（最高50分）
            overlap_score = 50 * overlap_ratio
    
    # 计算距离门的评分（离门越远，评分越高）
    door_distance_score = 0
    if door_coords and len(door_coords) >= 2:
        # 计算物体中心点
        rect_x = [coord[0] for coord in rectangle_coords]
        rect_y = [coord[1] for coord in rectangle_coords]
        center_x = sum(rect_x) / len(rect_x)
        center_y = sum(rect_y) / len(rect_y)
        
        # 计算物体中心到门中点的距离
        door_center_x = (door_coords[0][0] + door_coords[1][0]) / 2
        door_center_y = (door_coords[0][1] + door_coords[1][1]) / 2
        
        distance_to_door = ((center_x - door_center_x)**2 + (center_y - door_center_y)**2)**0.5
        
        # 计算房间对角线长度作为最大距离
        room_x = [coord[0] for coord in room_boundary]
        room_y = [coord[1] for coord in room_boundary]
        room_diagonal = ((max(room_x) - min(room_x))**2 + (max(room_y) - min(room_y))**2)**0.5
        
        if room_diagonal > 0:
            # 距离越远，评分越高（最高20分）
            door_distance_score = 20 * (distance_to_door / room_diagonal)
    
    # 计算墙边长度匹配评分（物体长度与墙边长度越相近，评分越高）
    wall_match_score = 0
    if wall_length is not None and object_length is not None and wall_length > 0:
        # 计算物体长度与墙边长度的匹配度
        match_ratio = min(object_length / wall_length, 1.0)  # 确保不超过1.0
        
        # 匹配度越高，评分越高（最高20分）
        wall_match_score = 20 * match_ratio
    
    # 综合评分：距离评分（30%）+ 重合评分（30%）+ 距离门评分（20%）+ 墙边匹配评分（20%）
    total_score = distance_score * 0.3 + overlap_score * 0.3 + door_distance_score + wall_match_score
    
    return max(0, min(100, total_score))

def find_wall_placement_positions(wall_start, wall_end, object_length, object_width, 
                                 room_boundary, existing_objects=None, step_size=5, door_coords=None):
    """
    在指定墙边寻找最佳贴墙放置位置
    
    参数:
    - wall_start, wall_end: 墙边的起点和终点
    - object_length: 物体长度（较长边）
    - object_width: 物体宽度（较短边）
    - room_boundary: 房间边界坐标
    - existing_objects: 已放置物体列表
    - step_size: 滑动步长
    - door_coords: 门的坐标（可选，用于距离门评分）
    
    返回:
    - best_positions: 最佳位置列表（按评分排序）
    """
    
    # 计算墙边方向和长度
    direction_vector, wall_length = calculate_wall_direction(wall_start, wall_end)
    
    if wall_length == 0:
        return []
    
    # 计算法向量（指向轮廓内部）
    normal_vector = calculate_normal_vector(direction_vector, clockwise=True)
    
    # 计算物体在墙边上的可滑动范围
    # 物体长度不能超过墙边长度
    max_slide_distance = max(0, wall_length - object_length)
    
    if max_slide_distance <= 0:
        # 墙边太短，无法放置物体
        return []
    
    # 沿墙边滑动，寻找最佳位置
    positions_with_scores = []
    
    # 滑动步数
    num_steps = int(max_slide_distance / step_size) + 1
    
    for step in range(num_steps + 1):
        # 计算滑动距离
        slide_distance = step * step_size
        
        # 计算物体中心点在墙边上的位置
        center_on_wall = [
            wall_start[0] + direction_vector[0] * (object_length/2 + slide_distance),
            wall_start[1] + direction_vector[1] * (object_length/2 + slide_distance)
        ]
        
        # 计算物体中心点的最终位置（沿法向量移动物体宽度的一半）
        object_center = [
            center_on_wall[0] + normal_vector[0] * object_width/2,
            center_on_wall[1] + normal_vector[1] * object_width/2
        ]
        
        # 计算墙边的角度（用于旋转物体）
        wall_angle = math.degrees(math.atan2(direction_vector[1], direction_vector[0]))
        
        # 创建矩形的坐标（物体长边与墙边平行）
        rectangle_coords = create_rectangle_coords(
            object_center[0], object_center[1], 
            object_length, object_width, wall_angle
        )
        
        # 检查碰撞
        can_place = True
        has_collision = False
        
        # 检查是否在房间边界内
        if not is_polygon_inside_boundary(rectangle_coords, room_boundary, allow_touching=True):
            can_place = False
            has_collision = True
        
        # 检查是否与墙边相交（排除贴墙情况）
        if can_place and is_polygon_intersecting_any_wall(rectangle_coords, room_boundary, tolerance=1e-6):
            can_place = False
            has_collision = True
        
        # 检查与现有物体的碰撞（严格检测，包括边框相交）
        if can_place and existing_objects:
            for existing_obj in existing_objects:
                # 使用严格重叠检测，包括边框相交
                if do_polygons_strictly_overlap(rectangle_coords, existing_obj, tolerance=1e-6):
                    can_place = False
                    has_collision = True
                    break
        
        # 在碰撞检查之后进行连贯性检查
        has_connectivity_issue = False
        if can_place and existing_objects:
            # 检查放置后是否破坏空间连贯性
            connectivity_safe = is_wall_placement_connectivity_safe(
                rectangle_coords, room_boundary, existing_objects, min_connection_width=200
            )
            
            if not connectivity_safe:
                can_place = False
                has_connectivity_issue = True
        
        # 计算评分（无论是否有碰撞都计算，但有碰撞或连贯性问题时得0分）
        score = wall_placement_score(rectangle_coords, room_boundary, object_width, 
                                    has_collision=(has_collision or has_connectivity_issue), 
                                    door_coords=door_coords,
                                    wall_length=wall_length, object_length=object_length)
        
        positions_with_scores.append({
            'position': object_center,
            'coordinates': rectangle_coords,
            'score': score,
            'slide_distance': slide_distance,
            'angle': wall_angle,
            'can_place': can_place,
            'has_collision': has_collision,
            'has_connectivity_issue': has_connectivity_issue
        })
    
    # 按评分排序，返回评分最高的1-2个位置
    positions_with_scores.sort(key=lambda x: x['score'], reverse=True)
    
    # 返回评分最高的位置（最多2个）
    return positions_with_scores[:2]

def find_best_wall_placements(room_boundary, object_length_or_size, object_width=None, 
                             existing_objects=None, step_size=5, door_coords=None):
    """
    在所有墙边寻找最佳贴墙放置位置
    
    参数:
    - room_boundary: 房间边界坐标
    - object_length_or_size: 物体长度 或 物体尺寸数组 [长, 宽] 或 [宽, 长, 原始长]
    - object_width: 物体宽度（可选，如果object_length_or_size是长度）
    - existing_objects: 已放置物体
    - step_size: 滑动步长
    - door_coords: 门的坐标（可选，用于距离门评分）
    
    返回:
    - all_best_positions: 所有墙边的最佳位置列表
    """
    # 处理参数兼容性
    if object_width is None:
        # object_length_or_size 是尺寸数组
        if isinstance(object_length_or_size, (list, tuple)):
            object_length, object_width = get_object_dimensions(object_length_or_size)
        else:
            raise ValueError("当object_width为None时，object_length_or_size必须是尺寸数组")
    else:
        # object_length_or_size 是长度，object_width 是宽度
        object_length = object_length_or_size
    
    all_best_positions = []
    
    # 遍历房间边界的所有墙边
    n = len(room_boundary)
    
    for i in range(n):
        wall_start = room_boundary[i]
        wall_end = room_boundary[(i + 1) % n]
        
        # 跳过太短的墙边
        wall_length = ((wall_end[0] - wall_start[0])**2 + (wall_end[1] - wall_start[1])**2)**0.5
        
        if wall_length < object_length:
            continue  # 墙边太短，无法放置物体
        
        # 在该墙边寻找最佳位置
        wall_positions = find_wall_placement_positions(
            wall_start, wall_end, object_length, object_width,
            room_boundary, existing_objects, step_size, door_coords
        )
        
        # 如果该墙边有可放置位置，只取评分最高的一个
        if wall_positions:
            # 过滤出可以放置的位置
            valid_positions = [pos for pos in wall_positions if pos.get('can_place', True)]
            
            if valid_positions:
                best_wall_position = valid_positions[0]  # 取评分最高的有效位置
                best_wall_position['wall_index'] = i
                best_wall_position['wall_start'] = wall_start
                best_wall_position['wall_end'] = wall_end
                
                # 重新计算评分，包含重合长度评分、距离门评分和墙边匹配评分
                # 计算当前墙边的长度
                wall_start = room_boundary[i]
                wall_end = room_boundary[(i + 1) % len(room_boundary)]
                current_wall_length = ((wall_end[0] - wall_start[0])**2 + (wall_end[1] - wall_start[1])**2)**0.5
                
                best_wall_position['score'] = wall_placement_score(
                    best_wall_position['coordinates'], 
                    room_boundary, 
                    object_width,
                    wall_index=i,  # 传递墙边索引
                    door_coords=door_coords,  # 传递门的坐标
                    wall_length=current_wall_length,  # 传递墙边长度
                    object_length=object_length  # 传递物体长度
                )
                
                all_best_positions.append(best_wall_position)
    
    # 按评分排序
    all_best_positions.sort(key=lambda x: x['score'], reverse=True)
    
    return all_best_positions

# 需要在文件开头添加math导入
import math

def normalize_door_direction(door_coords, room_boundary):
    """
    标准化门边的坐标顺序，使其与墙边的方向一致
    
    参数:
    - door_coords: 门的坐标 [[x1,y1], [x2,y2]]
    - room_boundary: 房间边界坐标
    
    返回:
    - normalized_door_coords: 标准化后的门坐标
    """
    if len(door_coords) < 2:
        raise ValueError("门坐标需要至少2个点")
    
    if len(room_boundary) < 3:
        raise ValueError("房间边界需要至少3个点")
    
    door_start = door_coords[0]
    door_end = door_coords[1]
    
    # 找到门所在的墙边
    door_wall_index = find_door_wall_index(door_coords, room_boundary)
    
    if door_wall_index is None:
        # 如果找不到对应的墙边，返回原始门坐标
        return door_coords.copy()
    
    # 获取墙边的起点和终点
    wall_start = room_boundary[door_wall_index]
    wall_end = room_boundary[(door_wall_index + 1) % len(room_boundary)]
    
    # 计算墙边的方向向量
    wall_dx = wall_end[0] - wall_start[0]
    wall_dy = wall_end[1] - wall_start[1]
    
    # 计算门的方向向量（从起点到终点）
    door_dx = door_end[0] - door_start[0]
    door_dy = door_end[1] - door_start[1]
    
    # 计算两个方向向量的点积
    dot_product = wall_dx * door_dx + wall_dy * door_dy
    
    # 如果点积为正，说明方向一致；如果为负，说明方向相反
    if dot_product >= 0:
        # 方向一致，保持原顺序
        normalized_door = [door_start, door_end]
    else:
        # 方向相反，反转顺序
        normalized_door = [door_end, door_start]
    
    return normalized_door

def find_door_wall_index(door_coords, room_boundary):
    """
    找到门所在的墙边索引
    
    参数:
    - door_coords: 门的坐标
    - room_boundary: 房间边界坐标
    
    返回:
    - wall_index: 墙边索引，如果找不到返回None
    """
    door_start = door_coords[0]
    door_end = door_coords[1]
    
    # 计算门的中点
    door_mid_x = (door_start[0] + door_end[0]) / 2
    door_mid_y = (door_start[1] + door_end[1]) / 2
    
    # 计算门的长度
    door_length = ((door_end[0] - door_start[0])**2 + (door_end[1] - door_start[1])**2)**0.5
    
    # 容差：门应该与墙边非常接近
    tolerance = door_length * 0.1  # 门长度的10%作为容差
    
    n = len(room_boundary)
    
    for i in range(n):
        wall_start = room_boundary[i]
        wall_end = room_boundary[(i + 1) % n]
        
        # 计算墙边的长度
        wall_length = ((wall_end[0] - wall_start[0])**2 + (wall_end[1] - wall_start[1])**2)**0.5
        
        # 计算门中点到墙边的距离
        distance = point_to_line_distance(door_mid_x, door_mid_y, wall_start, wall_end)
        
        # 如果距离小于容差，则认为门在该墙边上
        if distance <= tolerance:
            return i
    
    return None

def point_to_line_distance(px, py, line_start, line_end):
    """
    计算点到线段的距离
    
    参数:
    - px, py: 点的坐标
    - line_start, line_end: 线段的起点和终点
    
    返回:
    - distance: 点到线段的距离
    """
    x1, y1 = line_start
    x2, y2 = line_end
    
    # 线段长度
    line_length = ((x2 - x1)**2 + (y2 - y1)**2)**0.5
    
    if line_length == 0:
        # 线段退化为点
        return ((px - x1)**2 + (py - y1)**2)**0.5
    
    # 计算投影比例
    t = max(0, min(1, ((px - x1) * (x2 - x1) + (py - y1) * (y2 - y1)) / (line_length**2)))
    
    # 计算投影点
    projection_x = x1 + t * (x2 - x1)
    projection_y = y1 + t * (y2 - y1)
    
    # 计算距离
    distance = ((px - projection_x)**2 + (py - projection_y)**2)**0.5
    
    return distance

def place_door_rectangle(door_coords, door_width=400):
    """
    专门用于放置门矩形区域的函数
    
    参数:
    - door_coords: 门的坐标 [[x1,y1], [x2,y2]]
    - door_width: 矩形区域的宽度（默认400单位）
    
    返回:
    - rectangle_coords: 矩形区域的坐标列表
    """
    if len(door_coords) < 2:
        raise ValueError("门坐标需要至少2个点")
    
    # 获取门的起点和终点
    door_start = door_coords[0]
    door_end = door_coords[1]
    
    # 计算门的方向向量
    dx = door_end[0] - door_start[0]
    dy = door_end[1] - door_start[1]
    door_length = (dx**2 + dy**2)**0.5
    
    if door_length == 0:
        raise ValueError("门长度为0，无法创建矩形区域")
    
    # 归一化方向向量
    direction_x = dx / door_length
    direction_y = dy / door_length
    
    # 计算法向量（垂直于门的方向，指向房间内部）
    # 假设房间轮廓是顺时针方向，法向量指向右侧（房间内部）
    normal_x = -direction_y
    normal_y = direction_x
    
    # 计算矩形在门边上的中心点（门的中点）
    door_center_x = (door_start[0] + door_end[0]) / 2
    door_center_y = (door_start[1] + door_end[1]) / 2
    
    # 计算矩形中心点（沿法向量移动宽度的一半）
    rectangle_center_x = door_center_x + normal_x * door_width / 2
    rectangle_center_y = door_center_y + normal_y * door_width / 2
    
    # 计算门边的角度
    door_angle = math.degrees(math.atan2(dy, dx))
    
    # 创建矩形的坐标（长边与门边平行）
    rectangle_coords = create_rectangle_coords(
        rectangle_center_x, rectangle_center_y,
        door_length, door_width, door_angle
    )
    
    return rectangle_coords

# 从storage.py导入碰撞检测函数
from storage import is_polygon_inside_boundary, do_polygons_overlap, get_bounding_box, is_point_in_polygon, is_point_on_segment

def find_shelf_placements(room_boundary, object_length_or_size, existing_objects=None, step_size=5, door_coords=None):
    """
    沿货架边寻找放置位置（货架顺时针闭合，物体在货架边左侧放置）
    
    参数:
    - room_boundary: 房间边界坐标
    - object_length_or_size: 物体长度 或 物体尺寸数组
    - existing_objects: 已放置物体
    - step_size: 滑动步长
    - door_coords: 门的坐标（用于计算距离门的距离）
    
    返回:
    - shelf_positions: 沿货架边的放置位置列表
    """
    # 处理参数兼容性
    if isinstance(object_length_or_size, (list, tuple)):
        object_length, object_width = get_object_dimensions(object_length_or_size)
    else:
        object_length = object_length_or_size
        object_width = 0  # 需要提供宽度
    
    shelf_positions = []
    
    # 从已放置物体中找出所有矩形物体（作为潜在的货架）
    if existing_objects:
        
        for i, obj_coords in enumerate(existing_objects):
            if len(obj_coords) >= 4:  # 确保是矩形
                # 标准化货架坐标为顺时针闭合
                normalized_shelf_coords = normalize_polygon_direction(obj_coords, 'clockwise')
                
                # 获取标准化后货架的四个边
                shelf_edges = []
                for j in range(4):
                    edge_start = normalized_shelf_coords[j]
                    edge_end = normalized_shelf_coords[(j + 1) % 4]
                    shelf_edges.append((edge_start, edge_end))
                
                # 环绕货架边一周，尝试四个方向
                best_shelf_position = None
                best_shelf_score = -1
                
                for edge_start, edge_end in shelf_edges:
                    # 计算边的方向和长度
                    dx = edge_end[0] - edge_start[0]
                    dy = edge_end[1] - edge_start[1]
                    edge_length = (dx**2 + dy**2)**0.5
                    
                    if edge_length < object_length:
                        continue  # 边太短，无法放置
                    
                    # 归一化方向向量
                    if edge_length > 0:
                        direction_x = dx / edge_length
                        direction_y = dy / edge_length
                    else:
                        continue
                    
                    # 计算法向量（垂直于货架边，对于顺时针闭合的货架，法向量指向货架内部）
                    # 由于货架是顺时针闭合，法向量指向货架内部，我们需要指向左侧（货架外部）
                    # 左侧放置：法向量 = [dy, -dx]（逆时针旋转90度）
                    normal_x = direction_y
                    normal_y = -direction_x
                    
                    # 计算可滑动范围
                    max_slide_distance = max(0, edge_length - object_length)
                    
                    if max_slide_distance <= 0:
                        continue
                    
                    # 沿货架边滑动寻找位置
                    num_steps = int(max_slide_distance / step_size) + 1
                    
                    for step in range(num_steps + 1):
                        slide_distance = step * step_size
                        
                        # 计算物体在货架边上的中心点
                        center_on_shelf = [
                            edge_start[0] + direction_x * (object_length/2 + slide_distance),
                            edge_start[1] + direction_y * (object_length/2 + slide_distance)
                        ]
                        
                        # 计算物体中心点的最终位置（沿法向量移动物体宽度的一半到左侧）
                        object_center = [
                            center_on_shelf[0] + normal_x * object_width/2,
                            center_on_shelf[1] + normal_y * object_width/2
                        ]
                        
                        # 计算货架边的角度
                        shelf_angle = math.degrees(math.atan2(dy, dx))
                        
                        # 创建矩形的坐标
                        rectangle_coords = create_rectangle_coords(
                            object_center[0], object_center[1],
                            object_length, object_width, shelf_angle
                        )
                        
                        # 检查碰撞
                        can_place = True
                        has_collision = False
                        
                        # 检查是否在房间边界内
                        if not is_polygon_inside_boundary(rectangle_coords, room_boundary, allow_touching=True):
                            can_place = False
                            has_collision = True
                        
                        # 检查是否与墙边相交（排除贴墙情况）
                        if can_place and is_polygon_intersecting_any_wall(rectangle_coords, room_boundary, tolerance=1e-6):
                            can_place = False
                            has_collision = True
                        
                        # 检查与所有现有物体的碰撞（严格检测，不允许任何重叠）
                        if can_place and existing_objects:
                            for j, existing_obj in enumerate(existing_objects):
                                # 严格碰撞检测：不允许与任何现有物体重叠（包括边框相交）
                                if do_polygons_strictly_overlap(rectangle_coords, existing_obj, tolerance=1e-6):
                                    can_place = False
                                    has_collision = True
                                    break
                        
                        # 计算基础评分（有碰撞时得0分）
                        base_score = wall_placement_score(rectangle_coords, room_boundary, object_width, has_collision=has_collision)
                        
                        # 计算离门的距离评分（离门越远，评分越高）
                        door_distance_score = 0
                        if door_coords and len(door_coords) >= 2:
                            # 计算物体中心到门中点的距离
                            door_center_x = (door_coords[0][0] + door_coords[1][0]) / 2
                            door_center_y = (door_coords[0][1] + door_coords[1][1]) / 2
                            
                            distance_to_door = ((object_center[0] - door_center_x)**2 + 
                                              (object_center[1] - door_center_y)**2)**0.5
                            
                            # 计算房间对角线长度作为最大距离
                            room_x = [coord[0] for coord in room_boundary]
                            room_y = [coord[1] for coord in room_boundary]
                            room_diagonal = ((max(room_x) - min(room_x))**2 + 
                                           (max(room_y) - min(room_y))**2)**0.5
                            
                            if room_diagonal > 0:
                                # 距离越远，评分越高（最高20分）
                                door_distance_score = 20 * (distance_to_door / room_diagonal)
                        
                        # 综合评分：基础评分（80%）+ 距离门评分（20%）
                        total_score = base_score * 0.8 + door_distance_score
                        
                        # 记录当前货架的最佳位置（只记录可以放置的位置）
                        if can_place and total_score > best_shelf_score:
                            best_shelf_score = total_score
                            best_shelf_position = {
                                'position': object_center,
                                'coordinates': rectangle_coords,
                                'score': total_score,
                                'slide_distance': slide_distance,
                                'angle': shelf_angle,
                                'shelf_index': i,
                                'edge_index': j,
                                'distance_to_door': distance_to_door if 'distance_to_door' in locals() else 0,
                                'placement_side': 'left',  # 标记为左侧放置
                                'can_place': can_place
                            }
                
                # 如果当前货架有可放置位置，添加到结果列表
                if best_shelf_position:
                    shelf_positions.append(best_shelf_position)
    
    # 按评分排序
    shelf_positions.sort(key=lambda x: x['score'], reverse=True)
    
    return shelf_positions[:2]  # 返回评分最高的1-2个位置

def is_just_touching(polygon1, polygon2, tolerance=1.0):
    """
    检查两个多边形是否只是轻微接触（边缘接触）
    
    参数:
    - polygon1, polygon2: 两个多边形的坐标列表
    - tolerance: 容差范围
    
    返回:
    - bool: True表示只是轻微接触，False表示有实质性重叠
    """
    # 简化实现：检查两个多边形的边界框是否只是轻微重叠
    # 实际应用中可能需要更精确的几何分析
    
    # 获取多边形1的边界框
    poly1_x = [coord[0] for coord in polygon1]
    poly1_y = [coord[1] for coord in polygon1]
    poly1_min_x, poly1_max_x = min(poly1_x), max(poly1_x)
    poly1_min_y, poly1_max_y = min(poly1_y), max(poly1_y)
    
    # 获取多边形2的边界框
    poly2_x = [coord[0] for coord in polygon2]
    poly2_y = [coord[1] for coord in polygon2]
    poly2_min_x, poly2_max_x = min(poly2_x), max(poly2_x)
    poly2_min_y, poly2_max_y = min(poly2_y), max(poly2_y)
    
    # 检查边界框重叠
    overlap_x = max(0, min(poly1_max_x, poly2_max_x) - max(poly1_min_x, poly2_min_x))
    overlap_y = max(0, min(poly1_max_y, poly2_max_y) - max(poly1_min_y, poly2_min_y))
    
    # 如果重叠区域很小，认为是轻微接触
    return overlap_x <= tolerance and overlap_y <= tolerance

# ======================= 开门空间预留功能 =======================

def add_door_space_reservation(object_size):
    """
    为物体添加开门空间预留
    
    参数:
    - object_size: 物体尺寸数组 [长, 宽] 或 [长, 宽, 原始长]
    
    返回:
    - new_size: 新的尺寸数组 [新宽, 长, 原始长]
    """
    if len(object_size) == 2:
        # 二参数格式: [长, 宽]
        original_length = object_size[0]
        original_width = object_size[1]
        
        # 确定长边和短边
        if original_length >= original_width:
            long_side = original_length
            short_side = original_width
        else:
            long_side = original_width
            short_side = original_length
        
        # 宽增加长的二分之一作为开门空间
        new_width = short_side + long_side / 2
        
        # 返回格式: [新宽, 长, 原始长]
        return [new_width, long_side, long_side]
    
    elif len(object_size) == 3:
        # 三参数格式: [宽, 长, 原始长]
        # 已经是处理后的格式，直接返回
        return object_size.copy()
    
    else:
        raise ValueError(f"不支持的尺寸格式: {object_size}")

def process_object_sizes_for_door_space(algo_to_place_dict):
    """
    处理algoToPlace字典中的所有物体尺寸，添加开门空间预留
    
    参数:
    - algo_to_place_dict: algoToPlace字典
    
    返回:
    - processed_dict: 处理后的字典
    """
    processed_dict = {}
    
    for obj_name, obj_size in algo_to_place_dict.items():
        if isinstance(obj_size, list) and len(obj_size) >= 2:
            processed_size = add_door_space_reservation(obj_size)
            processed_dict[obj_name] = processed_size
        else:
            # 保持原样
            processed_dict[obj_name] = obj_size
    
    return processed_dict

def get_object_dimensions(object_size):
    """
    从物体尺寸数组中获取长和宽
    
    参数:
    - object_size: 物体尺寸数组 [长, 宽] 或 [宽, 长, 原始长]
    
    返回:
    - object_length: 物体长度（较长边）
    - object_width: 物体宽度（较短边）
    """
    if len(object_size) == 2:
        # 二参数格式: [长, 宽]
        if object_size[0] >= object_size[1]:
            object_length = object_size[0]
            object_width = object_size[1]
        else:
            object_length = object_size[1]
            object_width = object_size[0]
    
    elif len(object_size) == 3:
        # 三参数格式: [宽, 长, 原始长]
        # 长边直接使用数组中最后一位数据
        object_length = object_size[2]  # 原始长
        object_width = object_size[0]   # 新宽
    
    else:
        raise ValueError(f"不支持的尺寸格式: {object_size}")
    
    return object_length, object_width

def create_door_rectangle(door_coords, door_width=400):
    """
    为门创建矩形区域
    
    参数:
    - door_coords: 门的坐标 [[x1,y1], [x2,y2]]
    - door_width: 矩形区域的宽度（默认400单位）
    
    返回:
    - rectangle_coords: 矩形区域的坐标列表
    """
    if len(door_coords) < 2:
        raise ValueError("门坐标需要至少2个点")
    
    # 获取门的起点和终点
    door_start = door_coords[0]
    door_end = door_coords[1]
    
    # 计算门的方向向量
    dx = door_end[0] - door_start[0]
    dy = door_end[1] - door_start[1]
    door_length = (dx**2 + dy**2)**0.5
    
    if door_length == 0:
        raise ValueError("门长度为0，无法创建矩形区域")
    
    # 归一化方向向量
    direction_x = dx / door_length
    direction_y = dy / door_length
    
    # 计算法向量（垂直于门的方向，指向房间内部）
    # 假设房间轮廓是顺时针方向，法向量指向右侧（房间内部）
    normal_x = -direction_y
    normal_y = direction_x
    
    # 计算矩形的四个角点
    # 起点和终点作为矩形的长边
    # 宽度方向沿法向量扩展
    
    # 矩形在法向量方向上的偏移（宽度的一半）
    offset_x = normal_x * door_width / 2
    offset_y = normal_y * door_width / 2
    
    # 计算四个角点
    p1 = [door_start[0] + offset_x, door_start[1] + offset_y]
    p2 = [door_end[0] + offset_x, door_end[1] + offset_y]
    p3 = [door_end[0] - offset_x, door_end[1] - offset_y]
    p4 = [door_start[0] - offset_x, door_start[1] - offset_y]
    
    # 返回闭合的矩形坐标
    return [p1, p2, p3, p4, p1]

# ======================= 墙边相交检测功能 =======================

def do_segments_intersect(seg1_start, seg1_end, seg2_start, seg2_end, tolerance=1e-6):
    """
    判断两个线段是否相交（不包括端点接触）
    
    参数:
    - seg1_start, seg1_end: 线段1的起点和终点
    - seg2_start, seg2_end: 线段2的起点和终点
    - tolerance: 容差范围
    
    返回:
    - bool: True表示相交，False表示不相交
    """
    x1, y1 = seg1_start
    x2, y2 = seg1_end
    x3, y3 = seg2_start
    x4, y4 = seg2_end
    
    # 计算向量叉积
    def cross_product(ax, ay, bx, by):
        return ax * by - ay * bx
    
    # 计算方向
    d1 = cross_product(x3 - x1, y3 - y1, x2 - x1, y2 - y1)
    d2 = cross_product(x4 - x1, y4 - y1, x2 - x1, y2 - y1)
    d3 = cross_product(x1 - x3, y1 - y3, x4 - x3, y4 - y3)
    d4 = cross_product(x2 - x3, y2 - y3, x4 - x3, y4 - y3)
    
    # 检查是否相交
    if ((d1 > tolerance and d2 < -tolerance) or (d1 < -tolerance and d2 > tolerance)) and \
       ((d3 > tolerance and d4 < -tolerance) or (d3 < -tolerance and d4 > tolerance)):
        return True
    
    return False

def is_polygon_edge_intersecting_wall(polygon_coords, wall_start, wall_end, tolerance=1e-6):
    """
    判断多边形的边是否与墙边相交（不包括端点接触）
    
    参数:
    - polygon_coords: 多边形的坐标列表
    - wall_start, wall_end: 墙边的起点和终点
    - tolerance: 容差范围
    
    返回:
    - bool: True表示有边相交，False表示没有边相交
    """
    n = len(polygon_coords)
    
    for i in range(n):
        # 获取多边形的边
        poly_edge_start = polygon_coords[i]
        poly_edge_end = polygon_coords[(i + 1) % n]
        
        # 检查是否与墙边相交
        if do_segments_intersect(poly_edge_start, poly_edge_end, wall_start, wall_end, tolerance):
            return True
    
    return False

def is_polygon_intersecting_any_wall(polygon_coords, room_boundary, tolerance=1e-6):
    """
    判断多边形是否与房间的任何墙边相交（不包括贴墙情况）
    
    参数:
    - polygon_coords: 多边形的坐标列表
    - room_boundary: 房间边界坐标
    - tolerance: 容差范围
    
    返回:
    - bool: True表示与墙边相交，False表示没有相交
    """
    n = len(room_boundary)
    
    for i in range(n):
        # 获取墙边
        wall_start = room_boundary[i]
        wall_end = room_boundary[(i + 1) % n]
        
        # 检查是否与当前墙边相交
        if is_polygon_edge_intersecting_wall(polygon_coords, wall_start, wall_end, tolerance):
            return True
    
    return False

def is_polygon_touching_wall(polygon_coords, wall_start, wall_end, tolerance=1e-6):
    """
    判断多边形是否与墙边相切（仅端点接触）
    
    参数:
    - polygon_coords: 多边形的坐标列表
    - wall_start, wall_end: 墙边的起点和终点
    - tolerance: 容差范围
    
    返回:
    - bool: True表示相切，False表示不相切
    """
    n = len(polygon_coords)
    
    for i in range(n):
        # 获取多边形的顶点
        vertex = polygon_coords[i]
        
        # 检查顶点是否在墙边上（端点接触）
        if is_point_on_segment(vertex, wall_start, wall_end, tolerance):
            return True
    
    return False

def do_polygon_edges_intersect(polygon1, polygon2, tolerance=1e-6):
    """
    判断两个多边形的边是否相交（严格检测，包括边框相交）
    
    参数:
    - polygon1, polygon2: 两个多边形的坐标列表
    - tolerance: 容差范围
    
    返回:
    - bool: True表示有边相交，False表示没有边相交
    """
    n1 = len(polygon1)
    n2 = len(polygon2)
    
    # 检查多边形1的每条边是否与多边形2的每条边相交
    for i in range(n1):
        edge1_start = polygon1[i]
        edge1_end = polygon1[(i + 1) % n1]
        
        for j in range(n2):
            edge2_start = polygon2[j]
            edge2_end = polygon2[(j + 1) % n2]
            
            # 检查两条边是否相交
            if do_segments_intersect(edge1_start, edge1_end, edge2_start, edge2_end, tolerance):
                return True
    
    return False

def is_polygon_edge_touching_other_polygon(polygon1, polygon2, tolerance=1e-6):
    """
    判断多边形的边是否与另一个多边形相切（仅端点接触）
    
    参数:
    - polygon1, polygon2: 两个多边形的坐标列表
    - tolerance: 容差范围
    
    返回:
    - bool: True表示有边相切，False表示没有边相切
    """
    n1 = len(polygon1)
    n2 = len(polygon2)
    
    # 检查多边形1的每条边是否与多边形2的顶点相切
    for i in range(n1):
        edge_start = polygon1[i]
        edge_end = polygon1[(i + 1) % n1]
        
        for j in range(n2):
            vertex = polygon2[j]
            
            # 检查顶点是否在边上（端点接触）
            if is_point_on_segment(vertex, edge_start, edge_end, tolerance):
                return True
    
    return False

def do_polygons_strictly_overlap(polygon1, polygon2, tolerance=1e-6):
    """
    严格判断两个多边形是否重叠（包括边框相交和内部重叠）
    
    参数:
    - polygon1, polygon2: 两个多边形的坐标列表
    - tolerance: 容差范围
    
    返回:
    - bool: True表示有重叠，False表示没有重叠
    """
    # 1. 检查边界框是否重叠（快速排除）
    bbox1 = get_bounding_box(polygon1)
    bbox2 = get_bounding_box(polygon2)
    
    if bbox1['max_x'] < bbox2['min_x'] - tolerance or bbox1['min_x'] > bbox2['max_x'] + tolerance or \
       bbox1['max_y'] < bbox2['min_y'] - tolerance or bbox1['min_y'] > bbox2['max_y'] + tolerance:
        return False
    
    # 2. 检查边是否相交（严格检测）
    if do_polygon_edges_intersect(polygon1, polygon2, tolerance):
        return True
    
    # 3. 检查多边形1的顶点是否在多边形2内部
    for vertex in polygon1:
        if is_point_in_polygon(vertex, polygon2):
            return True
    
    # 4. 检查多边形2的顶点是否在多边形1内部
    for vertex in polygon2:
        if is_point_in_polygon(vertex, polygon1):
            return True
    
    return False

# ======================= 空间连贯性检查功能 =======================

def calculate_remaining_space_connectivity(room_boundary, placed_objects, min_connection_width=200):
    """
    计算放置物体后房间剩余空间的连贯性
    
    参数:
    - room_boundary: 房间边界坐标
    - placed_objects: 已放置物体的坐标列表
    - min_connection_width: 最小连接宽度（默认200单位）
    
    返回:
    - dict: 包含连贯性检查结果的字典
    """
    # 如果还没有放置任何物体，空间肯定是连贯的
    if not placed_objects:
        return {
            'is_connected': True,
            'connection_width': float('inf'),
            'message': '房间空间完整，没有放置任何物体'
        }
    
    # 获取房间的边界框
    room_bbox = get_bounding_box(room_boundary)
    room_min_x, room_max_x = room_bbox['min_x'], room_bbox['max_x']
    room_min_y, room_max_y = room_bbox['min_y'], room_bbox['max_y']
    
    # 计算房间的宽度和高度
    room_width = room_max_x - room_min_x
    room_height = room_max_y - room_min_y
    
    # 创建网格来检测空间连通性
    grid_size = min_connection_width / 2  # 网格大小为最小连接宽度的一半
    
    # 计算网格的行数和列数
    cols = max(1, int(room_width / grid_size))
    rows = max(1, int(room_height / grid_size))
    
    # 创建网格点矩阵
    grid_points = []
    for i in range(rows + 1):
        row_points = []
        for j in range(cols + 1):
            x = room_min_x + j * grid_size
            y = room_min_y + i * grid_size
            row_points.append((x, y))
        grid_points.append(row_points)
    
    # 标记哪些网格点在剩余空间内（不在任何物体内部）
    free_points = []
    for i in range(rows + 1):
        for j in range(cols + 1):
            point = grid_points[i][j]
            
            # 检查点是否在房间边界内
            if not is_point_in_polygon(point, room_boundary):
                continue
            
            # 检查点是否在任何已放置物体内部
            point_inside_object = False
            for obj in placed_objects:
                if is_point_in_polygon(point, obj):
                    point_inside_object = True
                    break
            
            if not point_inside_object:
                free_points.append((i, j, point))
    
    # 如果没有自由点，说明空间被完全分割
    if not free_points:
        return {
            'is_connected': False,
            'connection_width': 0,
            'message': '房间空间被完全分割，没有剩余自由空间'
        }
    
    # 使用广度优先搜索检查连通性
    visited = set()
    regions = []
    
    for point_info in free_points:
        i, j, point = point_info
        if (i, j) in visited:
            continue
        
        # 新的连通区域
        region = []
        queue = [(i, j)]
        visited.add((i, j))
        
        while queue:
            current_i, current_j = queue.pop(0)
            region.append((current_i, current_j))
            
            # 检查相邻的网格点（上下左右）
            neighbors = [
                (current_i-1, current_j),  # 上
                (current_i+1, current_j),  # 下
                (current_i, current_j-1),  # 左
                (current_i, current_j+1),  # 右
            ]
            
            for ni, nj in neighbors:
                if (ni, nj) in visited:
                    continue
                
                # 检查邻居是否在网格范围内且是自由点
                if 0 <= ni <= rows and 0 <= nj <= cols:
                    neighbor_point = grid_points[ni][nj]
                    
                    # 检查邻居点是否在剩余空间内
                    if (ni, nj, neighbor_point) in [(pi, pj, pt) for pi, pj, pt in free_points]:
                        visited.add((ni, nj))
                        queue.append((ni, nj))
        
        regions.append(region)
    
    # 计算连通区域之间的最小通道宽度
    min_channel_width = float('inf')
    
    if len(regions) > 1:
        # 有多个连通区域，计算区域之间的最小距离
        for r1_idx in range(len(regions)):
            for r2_idx in range(r1_idx + 1, len(regions)):
                region1 = regions[r1_idx]
                region2 = regions[r2_idx]
                
                # 计算两个区域之间的最小距离
                for (i1, j1) in region1:
                    point1 = grid_points[i1][j1]
                    for (i2, j2) in region2:
                        point2 = grid_points[i2][j2]
                        distance = ((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)**0.5
                        min_channel_width = min(min_channel_width, distance)
    else:
        # 只有一个连通区域，空间是连贯的
        min_channel_width = float('inf')
    
    # 判断空间是否连贯
    is_connected = len(regions) == 1 or min_channel_width >= min_connection_width
    
    return {
        'is_connected': is_connected,
        'connection_width': min_channel_width if min_channel_width < float('inf') else room_width,
        'num_regions': len(regions),
        'message': f'发现{len(regions)}个连通区域，最小通道宽度为{min_channel_width:.1f}单位'
    }

def check_space_connectivity_for_placement(room_boundary, new_object, existing_objects, min_connection_width=200):
    """
    检查放置新物体后房间空间的连贯性
    
    参数:
    - room_boundary: 房间边界坐标
    - new_object: 新放置物体的坐标
    - existing_objects: 已放置物体列表
    - min_connection_width: 最小连接宽度（默认200单位）
    
    返回:
    - dict: 连贯性检查结果
    """
    # 创建包含新物体的物体列表
    all_objects = existing_objects + [new_object]
    
    # 计算空间连贯性
    connectivity_result = calculate_remaining_space_connectivity(
        room_boundary, all_objects, min_connection_width
    )
    
    return connectivity_result

def is_wall_placement_connectivity_safe(rectangle_coords, room_boundary, existing_objects, min_connection_width=200):
    """
    检查贴墙放置是否破坏空间连贯性
    
    参数:
    - rectangle_coords: 新放置物体的坐标
    - room_boundary: 房间边界坐标
    - existing_objects: 已放置物体列表
    - min_connection_width: 最小连接宽度（默认200单位）
    
    返回:
    - bool: True表示放置安全（不破坏连贯性），False表示不安全
    """
    # 检查空间连贯性
    connectivity_result = check_space_connectivity_for_placement(
        room_boundary, rectangle_coords, existing_objects, min_connection_width
    )
    
    # 如果空间仍然连贯，或者最小通道宽度足够大，则认为安全
    return connectivity_result['is_connected'] or connectivity_result['connection_width'] >= min_connection_width