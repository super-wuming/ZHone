import storage as q
import matplotlib.pyplot as plt
import utils as p


# 放置算法的步长参数
PLACEMENT_STEP_SIZE = 3

def main():
    """主程序入口"""
    print("开始加载JSON数据并绘制轮廓和门图形...")
    
    # JSON文件路径
    json_file_path = "example2.json"
    
    # 清空之前的图形数据
    q.clear_shapes()
    
    # 从JSON文件加载数据（不自动添加图形，等待标准化处理）
    data = q.load_json_data(json_file_path, auto_add_shapes=False)
    
    if data is None:
        print("数据加载失败，程序退出")
        return
    
    # 对boundary坐标进行标准化处理（确保顺时针方向）
    if 'boundary' in data:
        print("\n=== 边界坐标标准化处理 ===")
        original_boundary = data['boundary']
        
        # 检查原始方向
        original_direction, original_area_sign = p.determine_polygon_direction(original_boundary)
        print(f"原始边界方向: {original_direction} (有向面积: {original_area_sign:.2f})")
        
        # 标准化为顺时针方向
        normalized_boundary = p.normalize_polygon_direction(original_boundary, 'clockwise')
        
        # 检查标准化后的方向
        normalized_direction, normalized_area_sign = p.determine_polygon_direction(normalized_boundary)
        print(f"标准化后方向: {normalized_direction} (有向面积: {normalized_area_sign:.2f})")
        
        # 更新数据中的boundary坐标
        data['boundary'] = normalized_boundary
        
        # 重新加载标准化后的数据到q.py
        q.clear_shapes()
        
        # 添加标准化后的boundary多边形
        if 'boundary' in data:
            q.add_shape('boundary', data['boundary'], 'polygon', 'black', 3)
            print("成功加载标准化轮廓数据")
        
        # 添加door线段（门数据）
        if 'door' in data:
            # 标准化门边坐标顺序，使其与墙边方向一致
            normalized_door_coords = p.normalize_door_direction(data['door'], data['boundary'])
            
            q.add_shape('door', normalized_door_coords, 'line', 'red', 4)
            print("成功加载标准化门数据")
            
            # 计算门边的长度
            door_coords = normalized_door_coords
            if len(door_coords) >= 2:
                door_start = door_coords[0]
                door_end = door_coords[1]
                door_length = ((door_end[0] - door_start[0])**2 + (door_end[1] - door_start[1])**2)**0.5
                
                # 创建门矩形区域的尺寸 [长, 宽] = [门长度, 400]
                door_rectangle_size = [door_length, 400]
                
                print(f"门边长度: {door_length:.1f} 单位")
                print(f"门矩形区域尺寸: {door_rectangle_size}")
                
                # 存储已放置的物体坐标，用于碰撞检测（包括门矩形区域）
                placed_objects_for_collision = []
                
                # 使用专门的门矩形区域放置方法
                print("正在放置门矩形区域...")
                
                # 检查门的开启方向（JSON数据中的isOpenInward字段）
                is_open_inward = 'isOpenInward' in data and data['isOpenInward']
                
                try:
                    # 根据门的开启方向选择不同的门矩形区域放置方法
                    if is_open_inward:
                        print("检测到内开门，使用内开门专用方法...")
                        # 内开门：使用专门的内开门矩形区域放置方法
                        door_rectangle = p.create_door_rectangle_inward(normalized_door_coords, door_width=400)
                        # 内开门区域显示为绿色轮廓
                        q.add_shape('door_area', door_rectangle, 'polygon', 'green', 2, 'door_area_inward')
                        print("成功放置内开门矩形区域（绿色轮廓显示模式）")
                    else:
                        print("检测到外开门，使用标准门矩形区域放置方法...")
                        # 外开门：使用标准的门矩形区域放置方法
                        door_rectangle = p.place_door_rectangle(normalized_door_coords, door_width=400)
                        # 外开门区域隐去轮廓，只用于碰撞检测
                        q.add_shape('door_area', door_rectangle, 'polygon', 'none', 0, 'door_area')
                        print("成功放置门矩形区域（默认隐去模式）")
                    
                    # 将门矩形区域添加到碰撞规避列表中
                    placed_objects_for_collision.append(door_rectangle)
                    print("门矩形区域已添加到碰撞规避列表")
                except Exception as e:
                    print(f"门矩形区域放置失败: {e}")
                    # 如果放置失败，使用默认方法创建矩形区域
                    try:
                        if is_open_inward:
                            print("内开门方法失败，使用默认方法创建内开门矩形区域...")
                            door_rectangle = p.create_door_rectangle(normalized_door_coords, door_width=400)
                            q.add_shape('door_area', door_rectangle, 'polygon', 'green', 1, 'door_area_inward')
                            print("使用默认方法创建内开门矩形区域（绿色轮廓显示模式）")
                        else:
                            print("外开门方法失败，使用默认方法创建门矩形区域...")
                            door_rectangle = p.create_door_rectangle(normalized_door_coords, door_width=400)
                            q.add_shape('door_area', door_rectangle, 'polygon', 'none', 0, 'door_area')
                            print("使用默认方法创建门矩形区域（默认隐去模式）")
                        
                        # 将门矩形区域添加到碰撞规避列表中
                        placed_objects_for_collision.append(door_rectangle)
                        print("门矩形区域已添加到碰撞规避列表")
                    except Exception as e2:
                        print(f"创建门矩形区域失败: {e2}")
            else:
                print("门坐标数据不完整，无法创建矩形区域")
    
    # 显示加载的图形信息
    shapes = q.get_all_shapes()
    if not shapes:
        print("没有找到轮廓或门数据，程序退出")
        return
    
    print(f"\n成功加载标准化图形数据:")
    for shape in shapes:
        print(f"  - {shape.name}: {shape.shape_type}, 包含 {len(shape.coordinates)} 个坐标点")
    
    # 贴墙放置功能演示
    print("\n=== 贴墙放置功能演示 ===")
    
    # 获取房间边界
    boundary_shape = q.get_shape_by_name('boundary')
    if boundary_shape:
        room_boundary = boundary_shape.coordinates
        
        # 检查是否有algoToPlace数据
        if 'algoToPlace' in data:
            algo_to_place = data['algoToPlace']
            print(f"找到 {len(algo_to_place)} 个需要放置的物体")
            
            # 按面积从大到小排序所有物体
            sorted_objects = []
            
            for obj_name, obj_size in algo_to_place.items():
                if len(obj_size) >= 2:
                    # 计算面积（长 × 宽）
                    area = obj_size[0] * obj_size[1]
                    sorted_objects.append({
                        'name': obj_name,
                        'size': obj_size,
                        'area': area
                    })
            
            # 按面积从大到小排序
            sorted_objects.sort(key=lambda x: x['area'], reverse=True)
            
            print(f"\n按面积从大到小排序的物体列表:")
            for obj in sorted_objects:
                print(f"  - {obj['name']}: 尺寸={obj['size']}, 面积={obj['area']:.0f}")
            
            # 存储已放置的物体坐标，用于碰撞检测（包括门矩形区域）
            placed_objects = placed_objects_for_collision.copy() if 'placed_objects_for_collision' in locals() else []
            
            # 遍历所有物体，按面积从大到小依次放置
            placed_count = 0  # 成功放置的物体数量
            failed_count = 0  # 放置失败的物体数量
            
            for obj in sorted_objects:
                obj_name = obj['name']
                obj_size = obj['size']
                obj_area = obj['area']
                
                print(f"\n=== 放置物体: {obj_name} ===")
                print(f"  原始尺寸: {obj_size}")
                print(f"  面积: {obj_area:.0f}")
                
                # 判断是否为fridge，如果是则进行开门预留空间处理
                if obj_name.lower() == 'fridge':
                    print("  检测到fridge，进行开门空间预留处理...")
                    # 添加开门空间预留
                    processed_size = p.add_door_space_reservation(obj_size)
                    print(f"  处理后尺寸: {processed_size}")
                    
                    # 使用新的兼容方法获取物体尺寸
                    object_length, object_width = p.get_object_dimensions(processed_size)
                    print(f"  物体长: {object_length}, 物体宽: {object_width}")
                    
                    # 使用贴墙放置方法寻找最佳位置（兼容二/三参数）
                    print("\n正在寻找最佳贴墙放置位置...")
                    
                    # 获取门的坐标（如果存在）
                    door_coords = None
                    door_shape = q.get_shape_by_name('door')
                    if door_shape and len(door_shape.coordinates) >= 2:
                        door_coords = door_shape.coordinates
                    
                    best_positions = p.find_best_wall_placements(
                        room_boundary=room_boundary,
                        object_length_or_size=processed_size,  # 直接传入处理后的尺寸数组
                        existing_objects=placed_objects,  # 传入已放置物体（包括门矩形区域）
                        step_size=PLACEMENT_STEP_SIZE,
                        door_coords=door_coords  # 传入门的坐标用于距离门评分
                    )
                else:
                    print(f"  非fridge物体，直接进行放置...")
                    # 直接使用原始尺寸进行放置
                    object_length, object_width = p.get_object_dimensions(obj_size)
                    print(f"  物体长: {object_length}, 物体宽: {object_width}")
                    
                    # 使用贴墙放置方法寻找最佳位置（兼容二/三参数）
                    print("\n正在寻找最佳贴墙放置位置...")
                    
                    # 获取门的坐标（如果存在）
                    door_coords = None
                    door_shape = q.get_shape_by_name('door')
                    if door_shape and len(door_shape.coordinates) >= 2:
                        door_coords = door_shape.coordinates
                    
                    best_positions = p.find_best_wall_placements(
                        room_boundary=room_boundary,
                        object_length_or_size=obj_size,  # 直接传入原始尺寸数组
                        existing_objects=placed_objects,  # 传入已放置物体（包括门矩形区域）
                        step_size=PLACEMENT_STEP_SIZE,
                        door_coords=door_coords  # 传入门的坐标用于距离门评分
                    )
                
                if best_positions:
                    print(f"找到 {len(best_positions)} 个最佳位置:")
                    
                    # 选择评分最高的位置
                    best_position = best_positions[0]
                    print(f"\n选择评分最高的位置:")
                    print(f"  评分: {best_position['score']:.1f}")
                    print(f"  中心点: ({best_position['position'][0]:.1f}, {best_position['position'][1]:.1f})")
                    print(f"  墙边索引: {best_position['wall_index']}")
                    print(f"  旋转角度: {best_position['angle']:.1f}°")
                    
                    # 将放置的物体添加到图形中
                    q.add_shape(obj_name, best_position['coordinates'], 'polygon', 'blue', 2, 'furniture')
                    
                    # 将放置的物体坐标添加到已放置物体列表中
                    placed_objects.append(best_position['coordinates'])
                    
                    print(f"成功放置物体 '{obj_name}'")
                    placed_count += 1
                else:
                    print(f"墙边放置失败: 物体 '{obj_name}' 未找到合适的墙边放置位置")
                    
                    # 调试信息：显示已放置物体数量
                    print(f"  调试信息：已放置 {len(placed_objects)} 个物体")
                    if placed_objects:
                        print(f"  已放置物体列表：")
                        for i, obj in enumerate(placed_objects):
                            bbox = p.get_bounding_box(obj)
                            print(f"    物体{i+1}: 位置=({bbox['min_x']:.0f}, {bbox['min_y']:.0f}), 大小={bbox['width']:.0f}x{bbox['height']:.0f}")
                    
                    # 尝试沿货架边放置
                    print("正在尝试沿货架边放置...")
                    
                    # 获取门的坐标（如果存在）
                    door_coords = None
                    door_shape = q.get_shape_by_name('door')
                    if door_shape and len(door_shape.coordinates) >= 2:
                        door_coords = door_shape.coordinates
                    
                    shelf_positions = p.find_shelf_placements(
                        room_boundary=room_boundary,
                        object_length_or_size=obj_size if obj_name.lower() != 'fridge' else processed_size,
                        existing_objects=placed_objects,
                        step_size=PLACEMENT_STEP_SIZE,
                        door_coords=door_coords  # 传入门的坐标用于距离评分
                    )
                    
                    if shelf_positions:
                        print(f"找到 {len(shelf_positions)} 个货架边放置位置:")
                        
                        # 选择评分最高的位置
                        best_shelf_position = shelf_positions[0]
                        print(f"\n选择评分最高的货架边位置:")
                        print(f"  评分: {best_shelf_position['score']:.1f}")
                        print(f"  中心点: ({best_shelf_position['position'][0]:.1f}, {best_shelf_position['position'][1]:.1f})")
                        print(f"  货架索引: {best_shelf_position.get('shelf_index', '未知')}")
                        print(f"  边索引: {best_shelf_position.get('edge_index', '未知')}")
                        print(f"  旋转角度: {best_shelf_position['angle']:.1f}°")
                        
                        # 将放置的物体添加到图形中
                        q.add_shape(obj_name, best_shelf_position['coordinates'], 'polygon', 'blue', 2, 'furniture')
                        
                        # 将放置的物体坐标添加到已放置物体列表中
                        placed_objects.append(best_shelf_position['coordinates'])
                        
                        print(f"成功沿货架边放置物体 '{obj_name}'")
                        placed_count += 1
                    else:
                        print(f"放置失败: 物体 '{obj_name}' 未找到合适的放置位置（墙边和货架边都尝试失败）")
                        print(f"  可能原因：")
                        print(f"    1. 空间连贯性检查失败（最小通道宽度 < 200）")
                        print(f"    2. 与已放置物体重叠")
                        print(f"    3. 超出房间边界")
                        print(f"    4. 没有合适的货架边")
                        failed_count += 1
            
            print(f"\n放置完成！")
            print(f"成功放置: {placed_count} 个物体")
            print(f"放置失败: {failed_count} 个物体")
            print(f"总计: {placed_count + failed_count} 个物体")
            
            # 确定放置是否成功（没有放置失败的物体）
            placement_success = (failed_count == 0)
            
            # 导出物体位置信息到JSON文件
            print("\n=== 导出物体位置信息 ===")
            export_success = q.export_object_positions("Output.json", placement_success)
            if export_success:
                print("物体位置信息导出成功")
            else:
                print("物体位置信息导出失败")
        else:
            print("JSON数据中没有找到algoToPlace字段")
    
    # 绘制轮廓、门和放置的物体
    print("\n正在绘制轮廓、门和放置的物体...")
    fig, ax = q.plot_shapes(title="平面直角坐标系 - 房间布局")
    
    # 显示图形
    plt.show()
    
    # 保存图形到文件
    save_path = "room_layout_plot.png"
    fig.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"房间布局图形已保存到: {save_path}")
    
    # 显示详细的图形数据信息
    print("\n详细数据信息:")
    
    # 显示轮廓数据
    if boundary_shape:
        print(f"边界(boundary)坐标点:")
        for i, coord in enumerate(boundary_shape.coordinates):
            print(f"  点{i+1}: ({coord[0]:.1f}, {coord[1]:.1f})")
        
        # 计算轮廓面积（使用鞋带公式）
        area = calculate_polygon_area(boundary_shape.coordinates)
        print(f"\n轮廓面积: {area:.2f} 平方单位")
        
        # 判断多边形方向
        print(f"\n多边形方向分析:")
        direction, area_sign = p.determine_polygon_direction(boundary_shape.coordinates)
        
        if direction == 'clockwise':
            direction_text = "顺时针"
        elif direction == 'counterclockwise':
            direction_text = "逆时针"
        else:
            direction_text = "退化（直线或点）"
        
        print(f"  方向: {direction_text} ({direction})")
        print(f"  有向面积符号: {area_sign:.2f}")
        
        # 详细几何分析
        geometry_info = p.analyze_polygon_geometry(boundary_shape.coordinates)
        print(f"  顶点数量: {geometry_info['vertex_count']}")
        print(f"  周长: {geometry_info['perimeter']:.2f} 单位")
        print(f"  边界框: {geometry_info['bounding_box']['width']:.1f} x {geometry_info['bounding_box']['height']:.1f}")
        print(f"  中心点: ({geometry_info['center'][0]:.1f}, {geometry_info['center'][1]:.1f})")
        print(f"  是否为凸多边形: {'是' if geometry_info['is_convex'] else '否'}")
        print(f"  是否为简单多边形: {'是' if geometry_info['is_simple'] else '否'}")
    
    # 显示门数据
    door_shape = q.get_shape_by_name('door')
    if door_shape:
        print(f"\n门(door)坐标点:")
        for i, coord in enumerate(door_shape.coordinates):
            print(f"  点{i+1}: ({coord[0]:.1f}, {coord[1]:.1f})")
        
        # 计算门的长度
        if len(door_shape.coordinates) >= 2:
            x1, y1 = door_shape.coordinates[0]
            x2, y2 = door_shape.coordinates[1]
            door_length = ((x2 - x1)**2 + (y2 - y1)**2)**0.5
            print(f"  门长度: {door_length:.2f} 单位")
    
    # 显示存储的图形数据信息
    shapes = q.get_all_shapes()
    print(f"\n当前存储在q.py中的图形数据:")
    print(f"  图形数量: {len(shapes)}")
    for shape in shapes:
        print(f"  图形名称: {shape.name}")
        print(f"  图形类型: {shape.shape_type}")
        print(f"  物体类型: {shape.object_type}")
        print(f"  坐标点数量: {len(shape.coordinates)}")
        print(f"  图形颜色: {shape.color}")
        print(f"  线宽: {shape.linewidth}")
        print()

def calculate_polygon_area(coordinates):
    """计算多边形面积（鞋带公式）"""
    n = len(coordinates)
    area = 0.0
    
    for i in range(n):
        j = (i + 1) % n
        area += coordinates[i][0] * coordinates[j][1]
        area -= coordinates[j][0] * coordinates[i][1]
    
    return abs(area) / 2.0

if __name__ == "__main__":
    main()