import openpyxl
from openpyxl.utils import get_column_letter
import os
from ..models.template import Template
from ..models.task_file import TaskFile
from .excel_processor import ExcelProcessor

class FileComparator:
    """
    文件对比服务
    用于自动识别模板文件和任务文件之间的差异点
    """
    
    def __init__(self):
        self.excel_processor = ExcelProcessor()
        pass
    
    def compare_files(self, template_path, task_file_path):
        """
        对比模板文件和任务文件，识别差异点
        """
        try:
            # 检查文件是否存在
            if not os.path.exists(template_path):
                raise Exception(f"模板文件不存在: {template_path}")
            
            if not os.path.exists(task_file_path):
                raise Exception(f"任务文件不存在: {task_file_path}")
            
            # 使用Excel处理器提取数据
            template_data = self.excel_processor.extract_excel_data(template_path)
            task_data = self.excel_processor.extract_excel_data(task_file_path)
            
            differences = []
            
            # 对比所有工作表
            for sheet_name in template_data.keys():
                if sheet_name not in task_data:
                    differences.append({
                        'type': 'missing_sheet',
                        'sheet': sheet_name,
                        'description': f'任务文件缺少工作表: {sheet_name}'
                    })
                    continue
                
                # 对比单元格数据
                cell_differences = self._compare_sheet_cells(template_data[sheet_name], task_data[sheet_name], sheet_name)
                differences.extend(cell_differences)
                
                # 对比格式
                format_differences = self._compare_sheet_formats(template_data[sheet_name], task_data[sheet_name], sheet_name)
                differences.extend(format_differences)
                
                # 对比公式
                formula_differences = self._compare_sheet_formulas(template_data[sheet_name], task_data[sheet_name], sheet_name)
                differences.extend(formula_differences)
                
                # 对比数据处理（排序、筛选等）
                data_processing_differences = self._compare_data_processing(template_data[sheet_name], task_data[sheet_name], sheet_name)
                differences.extend(data_processing_differences)
                
                # 对比图表
                chart_differences = self._compare_sheet_charts(template_data[sheet_name], task_data[sheet_name], sheet_name)
                differences.extend(chart_differences)
                
                # 对比分类汇总
                subtotal_differences = self._compare_sheet_subtotals(template_data[sheet_name], task_data[sheet_name], sheet_name)
                differences.extend(subtotal_differences)
                
                # 对比数据透视表
                pivot_table_differences = self._compare_sheet_pivot_tables(template_data[sheet_name], task_data[sheet_name], sheet_name)
                differences.extend(pivot_table_differences)
            
            # 检查任务文件中多余的表
            for sheet_name in task_data.keys():
                if sheet_name not in template_data:
                    differences.append({
                        'type': 'extra_sheet',
                        'sheet': sheet_name,
                        'description': f'任务文件包含额外的工作表: {sheet_name}'
                    })
            
            return differences
            
        except Exception as e:
            raise Exception(f"对比文件时出错: {str(e)}")
    
    def _compare_sheet_pivot_tables(self, template_sheet_data, task_sheet_data, sheet_name):
        """
        对比工作表中的数据透视表
        """
        differences = []
        
        # 获取数据透视表信息
        template_pivot_tables = template_sheet_data.get("pivot_table_info", [])
        task_pivot_tables = task_sheet_data.get("pivot_table_info", [])
        
        # 对比数据透视表数量
        if len(template_pivot_tables) != len(task_pivot_tables):
            differences.append({
                'type': 'pivot_table_count',
                'sheet': sheet_name,
                'template_count': len(template_pivot_tables),
                'task_count': len(task_pivot_tables),
                'description': f'数据透视表数量不匹配: 模板={len(template_pivot_tables)}个, 任务={len(task_pivot_tables)}个'
            })
        
        # 对比每个数据透视表的详细信息
        for i, template_pivot in enumerate(template_pivot_tables):
            if i >= len(task_pivot_tables):
                differences.append({
                    'type': 'missing_pivot_table',
                    'sheet': sheet_name,
                    'pivot_index': i,
                    'description': f'任务文件缺少第{i+1}个数据透视表'
                })
                continue
            
            task_pivot = task_pivot_tables[i]
            
            # 对比数据透视表名称
            if template_pivot.get("name") != task_pivot.get("name"):
                differences.append({
                    'type': 'pivot_table_name',
                    'sheet': sheet_name,
                    'pivot_index': i,
                    'template_name': template_pivot.get("name"),
                    'task_name': task_pivot.get("name"),
                    'description': f'第{i+1}个数据透视表名称不匹配: 模板={template_pivot.get("name")}, 任务={task_pivot.get("name")}'
                })
            
            # 对比数据源
            if template_pivot.get("source") != task_pivot.get("source"):
                differences.append({
                    'type': 'pivot_table_source',
                    'sheet': sheet_name,
                    'pivot_index': i,
                    'template_source': template_pivot.get("source"),
                    'task_source': task_pivot.get("source"),
                    'description': f'第{i+1}个数据透视表数据源不匹配'
                })
            
            # 对比行字段
            if template_pivot.get("row_fields") != task_pivot.get("row_fields"):
                differences.append({
                    'type': 'pivot_table_row_fields',
                    'sheet': sheet_name,
                    'pivot_index': i,
                    'template_fields': template_pivot.get("row_fields"),
                    'task_fields': task_pivot.get("row_fields"),
                    'description': f'第{i+1}个数据透视表行字段不匹配'
                })
            
            # 对比列字段
            if template_pivot.get("col_fields") != task_pivot.get("col_fields"):
                differences.append({
                    'type': 'pivot_table_col_fields',
                    'sheet': sheet_name,
                    'pivot_index': i,
                    'template_fields': template_pivot.get("col_fields"),
                    'task_fields': task_pivot.get("col_fields"),
                    'description': f'第{i+1}个数据透视表列字段不匹配'
                })
            
            # 对比数据字段
            if template_pivot.get("data_fields") != task_pivot.get("data_fields"):
                differences.append({
                    'type': 'pivot_table_data_fields',
                    'sheet': sheet_name,
                    'pivot_index': i,
                    'template_fields': template_pivot.get("data_fields"),
                    'task_fields': task_pivot.get("data_fields"),
                    'description': f'第{i+1}个数据透视表数据字段不匹配'
                })
            
            # 对比位置
            if template_pivot.get("location") != task_pivot.get("location"):
                differences.append({
                    'type': 'pivot_table_location',
                    'sheet': sheet_name,
                    'pivot_index': i,
                    'template_location': template_pivot.get("location"),
                    'task_location': task_pivot.get("location"),
                    'description': f'第{i+1}个数据透视表位置不匹配'
                })
        
        return differences
    
    def _compare_sheet_subtotals(self, template_sheet_data, task_sheet_data, sheet_name):
        """
        对比工作表中的分类汇总
        """
        differences = []
        
        # 获取分类汇总信息
        template_subtotals = template_sheet_data.get("subtotal_info", [])
        task_subtotals = task_sheet_data.get("subtotal_info", [])
        
        # 对比分类汇总数量
        if len(template_subtotals) != len(task_subtotals):
            differences.append({
                'type': 'subtotal_count',
                'sheet': sheet_name,
                'template_count': len(template_subtotals),
                'task_count': len(task_subtotals),
                'description': f'分类汇总数量不匹配: 模板={len(template_subtotals)}个, 任务={len(task_subtotals)}个'
            })
        
        # 对比每个分类汇总的详细信息
        for i, template_subtotal in enumerate(template_subtotals):
            if i >= len(task_subtotals):
                differences.append({
                    'type': 'missing_subtotal',
                    'sheet': sheet_name,
                    'subtotal_index': i,
                    'description': f'任务文件缺少第{i+1}个分类汇总'
                })
                continue
            
            task_subtotal = task_subtotals[i]
            
            # 对比单元格位置
            if template_subtotal.get("cell") != task_subtotal.get("cell"):
                differences.append({
                    'type': 'subtotal_cell',
                    'sheet': sheet_name,
                    'subtotal_index': i,
                    'template_cell': template_subtotal.get("cell"),
                    'task_cell': task_subtotal.get("cell"),
                    'description': f'第{i+1}个分类汇总位置不匹配: 模板={template_subtotal.get("cell")}, 任务={task_subtotal.get("cell")}'
                })
            
            # 对比功能编号
            if template_subtotal.get("function_num") != task_subtotal.get("function_num"):
                differences.append({
                    'type': 'subtotal_function',
                    'sheet': sheet_name,
                    'subtotal_index': i,
                    'template_function': template_subtotal.get("function_num"),
                    'task_function': task_subtotal.get("function_num"),
                    'description': f'第{i+1}个分类汇总功能不匹配: 模板={template_subtotal.get("function_num")}, 任务={task_subtotal.get("function_num")}'
                })
        
        return differences
    
    def _compare_sheet_cells(self, template_sheet_data, task_sheet_data, sheet_name):
        """
        对比工作表中的单元格数据
        """
        differences = []
        
        # 对比每个单元格
        for coord, template_cell in template_sheet_data["cells"].items():
            task_cell = task_sheet_data["cells"].get(coord)
            
            # 如果任务文件中没有这个单元格
            if not task_cell:
                differences.append({
                    'type': 'missing_cell',
                    'sheet': sheet_name,
                    'cell': coord,
                    'description': f'任务文件缺少单元格: {coord}'
                })
                continue
            
            # 对比值
            if template_cell['value'] != task_cell['value']:
                differences.append({
                    'type': 'cell_value',
                    'sheet': sheet_name,
                    'cell': coord,
                    'template_value': template_cell['value'],
                    'task_value': task_cell['value'],
                    'description': f'单元格 {coord} 值不匹配: 模板="{template_cell["value"]}", 任务="{task_cell["value"]}"'
                })
        
        # 对比合并单元格信息
        template_merged_cells = {}
        task_merged_cells = {}
        
        # 收集模板文件中的合并单元格信息
        for coord, cell in template_sheet_data["cells"].items():
            if cell.get("merged_range"):
                merged_range = cell["merged_range"]
                if merged_range not in template_merged_cells:
                    template_merged_cells[merged_range] = []
                template_merged_cells[merged_range].append(coord)
        
        # 收集任务文件中的合并单元格信息
        for coord, cell in task_sheet_data["cells"].items():
            if cell.get("merged_range"):
                merged_range = cell["merged_range"]
                if merged_range not in task_merged_cells:
                    task_merged_cells[merged_range] = []
                task_merged_cells[merged_range].append(coord)
        
        # 对比合并单元格范围
        template_ranges = set(template_merged_cells.keys())
        task_ranges = set(task_merged_cells.keys())
        
        # 检查缺少的合并单元格
        missing_ranges = template_ranges - task_ranges
        for range_str in missing_ranges:
            differences.append({
                'type': 'missing_merged_range',
                'sheet': sheet_name,
                'merged_range': range_str,
                'cells': template_merged_cells[range_str],
                'description': f'任务文件缺少合并单元格: {range_str}'
            })
        
        # 检查多余的合并单元格
        extra_ranges = task_ranges - template_ranges
        for range_str in extra_ranges:
            differences.append({
                'type': 'extra_merged_range',
                'sheet': sheet_name,
                'merged_range': range_str,
                'cells': task_merged_cells[range_str],
                'description': f'任务文件包含额外的合并单元格: {range_str}'
            })
        
        return differences
    
    def _compare_sheet_formats(self, template_sheet_data, task_sheet_data, sheet_name):
        """
        对比工作表中的格式
        """
        differences = []
        
        # 对比每个单元格的格式
        for coord, template_cell in template_sheet_data["cells"].items():
            task_cell = task_sheet_data["cells"].get(coord)
            
            if not task_cell:
                continue
            
            # 对比字体
            if (template_cell['format']['font'] != task_cell['format']['font']):
                differences.append({
                    'type': 'cell_format',
                    'sheet': sheet_name,
                    'cell': coord,
                    'description': f'单元格 {coord} 字体格式不匹配'
                })
            
            # 对比对齐方式
            if (template_cell['format']['alignment'] != task_cell['format']['alignment']):
                differences.append({
                    'type': 'cell_alignment',
                    'sheet': sheet_name,
                    'cell': coord,
                    'description': f'单元格 {coord} 对齐方式不匹配'
                })
            
            # 对比数字格式
            if (template_cell['format']['number_format'] != task_cell['format']['number_format']):
                differences.append({
                    'type': 'number_format',
                    'sheet': sheet_name,
                    'cell': coord,
                    'description': f'单元格 {coord} 数字格式不匹配'
                })
            
            # 对比条件格式
            template_conditional = template_cell.get('conditional_formats', [])
            task_conditional = task_cell.get('conditional_formats', [])
            
            if template_conditional != task_conditional:
                differences.append({
                    'type': 'conditional_format',
                    'sheet': sheet_name,
                    'cell': coord,
                    'template_conditional': template_conditional,
                    'task_conditional': task_conditional,
                    'description': f'单元格 {coord} 条件格式不匹配'
                })
        
        # 对比边框格式（智能识别区域边框）
        border_differences = self._compare_borders_intelligently(template_sheet_data, task_sheet_data, sheet_name)
        differences.extend(border_differences)
        
        return differences
    
    def _compare_borders_intelligently(self, template_sheet_data, task_sheet_data, sheet_name):
        """
        智能对比边框格式，识别区域边框设置
        """
        differences = []
        
        # 收集所有边框不匹配的单元格
        mismatched_cells = []
        for coord, template_cell in template_sheet_data["cells"].items():
            task_cell = task_sheet_data["cells"].get(coord)
            if task_cell and template_cell['format']['border'] != task_cell['format']['border']:
                mismatched_cells.append({
                    'coord': coord,
                    'template_border': template_cell['format']['border'],
                    'task_border': task_cell['format']['border']
                })
        
        if not mismatched_cells:
            return differences
        
        # 尝试识别区域边框模式
        region_patterns = self._identify_region_border_patterns(mismatched_cells, template_sheet_data, task_sheet_data)
        
        if region_patterns:
            # 如果识别到区域模式，使用区域边框差异
            for pattern in region_patterns:
                differences.append({
                    'type': 'region_border_mismatch',
                    'sheet': sheet_name,
                    'region': pattern['region'],
                    'template_border': pattern['template_border'],
                    'task_border': pattern['task_border'],
                    'description': f'区域 {pattern["region"]} 边框格式不匹配: {pattern["description"]}'
                })
        else:
            # 如果没有识别到区域模式，回退到单元格级别的边框差异
            for cell_info in mismatched_cells:
                differences.append({
                    'type': 'cell_border',
                    'sheet': sheet_name,
                    'cell': cell_info['coord'],
                    'description': f'单元格 {cell_info["coord"]} 边框格式不匹配'
                })
        
        return differences
    
    def _identify_region_border_patterns(self, mismatched_cells, template_sheet_data, task_sheet_data):
        """
        识别区域边框模式
        """
        patterns = []
        
        # 按坐标排序
        sorted_cells = sorted(mismatched_cells, key=lambda x: self._parse_cell_coordinate(x['coord']))
        
        # 尝试识别常见的区域模式，如A1:F24
        # 这里简化处理，实际可以实现更复杂的模式识别
        
        # 检查是否是连续的矩形区域
        if len(sorted_cells) >= 4:  # 至少4个单元格才可能是区域
            # 简单检查是否形成矩形区域
            coords = [cell['coord'] for cell in sorted_cells]
            region_info = self._analyze_rectangular_region(coords)
            
            if region_info:
                # 识别到矩形区域，创建区域边框模式
                patterns.append({
                    'region': region_info['region'],
                    'template_border': sorted_cells[0]['template_border'],
                    'task_border': sorted_cells[0]['task_border'],
                    'description': f'区域边框设置不匹配'
                })
        
        return patterns
    
    def _analyze_rectangular_region(self, coords):
        """
        分析坐标列表是否形成矩形区域
        """
        if not coords:
            return None
        
        # 解析所有坐标
        parsed_coords = [self._parse_cell_coordinate(coord) for coord in coords]
        
        # 找到边界
        min_col = min(coord[0] for coord in parsed_coords)
        max_col = max(coord[0] for coord in parsed_coords)
        min_row = min(coord[1] for coord in parsed_coords)
        max_row = max(coord[1] for coord in parsed_coords)
        
        # 检查是否是完整的矩形区域
        expected_count = (max_col - min_col + 1) * (max_row - min_row + 1)
        if len(coords) == expected_count:
            # 是完整的矩形区域
            from openpyxl.utils import get_column_letter
            start_cell = f"{get_column_letter(min_col)}{min_row}"
            end_cell = f"{get_column_letter(max_col)}{max_row}"
            return {
                'region': f"{start_cell}:{end_cell}",
                'start_col': min_col,
                'end_col': max_col,
                'start_row': min_row,
                'end_row': max_row
            }
        
        return None
    
    def _compare_sheet_formulas(self, template_sheet_data, task_sheet_data, sheet_name):
        """
        对比工作表中的公式
        """
        differences = []
        
        # 对比每个单元格的公式
        for coord, template_cell in template_sheet_data["cells"].items():
            task_cell = task_sheet_data["cells"].get(coord)
            
            if not task_cell:
                continue
            
            # 对比公式
            if template_cell['formula'] != task_cell['formula']:
                differences.append({
                    'type': 'cell_formula',
                    'sheet': sheet_name,
                    'cell': coord,
                    'template_formula': template_cell['formula'],
                    'task_formula': task_cell['formula'],
                    'description': f'单元格 {coord} 公式不匹配: 模板="{template_cell["formula"]}", 任务="{task_cell["formula"]}"'
                })
        
        return differences
    
    def _compare_data_processing(self, template_sheet_data, task_sheet_data, sheet_name):
        """
        对比数据处理功能（排序、筛选等）
        """
        differences = []
        
        # 对比筛选信息
        template_filter = template_sheet_data.get("filter_info", {})
        task_filter = task_sheet_data.get("filter_info", {})
        
        if template_filter and not task_filter:
            differences.append({
                'type': 'missing_filter',
                'sheet': sheet_name,
                'description': f'任务文件缺少筛选功能'
            })
        elif template_filter and task_filter:
            # 对比筛选范围
            if template_filter.get("range") != task_filter.get("range"):
                differences.append({
                    'type': 'filter_range',
                    'sheet': sheet_name,
                    'template_range': template_filter.get("range"),
                    'task_range': task_filter.get("range"),
                    'description': f'筛选范围不匹配: 模板="{template_filter.get("range")}", 任务="{task_filter.get("range")}"'
                })
            
            # 对比筛选条件
            template_filters = template_filter.get("filters", {})
            task_filters = task_filter.get("filters", {})
            
            if template_filters != task_filters:
                differences.append({
                    'type': 'filter_conditions',
                    'sheet': sheet_name,
                    'description': f'筛选条件不匹配'
                })
        
        # 对比排序信息
        template_sort = template_sheet_data.get("sort_info", {})
        task_sort = task_sheet_data.get("sort_info", {})
        
        if template_sort and not task_sort:
            differences.append({
                'type': 'missing_sort',
                'sheet': sheet_name,
                'description': f'任务文件缺少排序功能'
            })
        elif template_sort and task_sort:
            # 对比排序范围
            if template_sort.get("ref") != task_sort.get("ref"):
                differences.append({
                    'type': 'sort_range',
                    'sheet': sheet_name,
                    'template_range': template_sort.get("ref"),
                    'task_range': task_sort.get("ref"),
                    'description': f'排序范围不匹配: 模板="{template_sort.get("ref")}", 任务="{task_sort.get("ref")}"'
                })
            
            # 对比排序条件
            template_conditions = template_sort.get("sort_conditions", [])
            task_conditions = task_sort.get("sort_conditions", [])
            
            if template_conditions != task_conditions:
                differences.append({
                    'type': 'sort_conditions',
                    'sheet': sheet_name,
                    'description': f'排序条件不匹配'
                })
        
        return differences
    
    def _compare_sheet_charts(self, template_sheet_data, task_sheet_data, sheet_name):
        """
        对比工作表中的图表
        """
        differences = []
        
        # 获取图表信息
        template_charts = template_sheet_data.get("chart_info", [])
        task_charts = task_sheet_data.get("chart_info", [])
        
        # 对比图表数量
        if len(template_charts) != len(task_charts):
            differences.append({
                'type': 'chart_count',
                'sheet': sheet_name,
                'template_count': len(template_charts),
                'task_count': len(task_charts),
                'description': f'图表数量不匹配: 模板={len(template_charts)}个, 任务={len(task_charts)}个'
            })
        
        # 对比每个图表的详细信息
        for i, template_chart in enumerate(template_charts):
            if i >= len(task_charts):
                differences.append({
                    'type': 'missing_chart',
                    'sheet': sheet_name,
                    'chart_index': i,
                    'description': f'任务文件缺少第{i+1}个图表'
                })
                continue
            
            task_chart = task_charts[i]
            
            # 对比图表类型
            if template_chart.get("type") != task_chart.get("type"):
                differences.append({
                    'type': 'chart_type',
                    'sheet': sheet_name,
                    'chart_index': i,
                    'template_type': template_chart.get("type"),
                    'task_type': task_chart.get("type"),
                    'description': f'第{i+1}个图表类型不匹配: 模板={template_chart.get("type")}, 任务={task_chart.get("type")}'
                })
            
            # 对比图表标题
            if template_chart.get("title") != task_chart.get("title"):
                differences.append({
                    'type': 'chart_title',
                    'sheet': sheet_name,
                    'chart_index': i,
                    'template_title': template_chart.get("title"),
                    'task_title': task_chart.get("title"),
                    'description': f'第{i+1}个图表标题不匹配'
                })
            
            # 对比X轴
            if template_chart.get("x_axis") != task_chart.get("x_axis"):
                differences.append({
                    'type': 'chart_x_axis',
                    'sheet': sheet_name,
                    'chart_index': i,
                    'template_x_axis': template_chart.get("x_axis"),
                    'task_x_axis': task_chart.get("x_axis"),
                    'description': f'第{i+1}个图表X轴不匹配'
                })
            
            # 对比Y轴
            if template_chart.get("y_axis") != task_chart.get("y_axis"):
                differences.append({
                    'type': 'chart_y_axis',
                    'sheet': sheet_name,
                    'chart_index': i,
                    'template_y_axis': template_chart.get("y_axis"),
                    'task_y_axis': task_chart.get("y_axis"),
                    'description': f'第{i+1}个图表Y轴不匹配'
                })
            
            # 对比图例
            if template_chart.get("legend") != task_chart.get("legend"):
                differences.append({
                    'type': 'chart_legend',
                    'sheet': sheet_name,
                    'chart_index': i,
                    'template_legend': template_chart.get("legend"),
                    'task_legend': task_chart.get("legend"),
                    'description': f'第{i+1}个图表图例不匹配'
                })
            
            # 对比数据系列数量
            if template_chart.get("data_series_count") != task_chart.get("data_series_count"):
                differences.append({
                    'type': 'chart_data_series',
                    'sheet': sheet_name,
                    'chart_index': i,
                    'template_count': template_chart.get("data_series_count"),
                    'task_count': task_chart.get("data_series_count"),
                    'description': f'第{i+1}个图表数据系列数量不匹配: 模板={template_chart.get("data_series_count")}, 任务={task_chart.get("data_series_count")}'
                })
            
            # 对比图表位置
            template_position = template_chart.get("position", {})
            task_position = task_chart.get("position", {})
            if template_position != task_position:
                differences.append({
                    'type': 'chart_position',
                    'sheet': sheet_name,
                    'chart_index': i,
                    'description': f'第{i+1}个图表位置不匹配'
                })
        
        return differences
    
    def auto_generate_scoring_points(self, differences):
        """
        根据差异点自动生成评分点
        """
        scoring_points = []
        
        # 为每个差异点单独生成评分点，不进行合并
        for i, diff in enumerate(differences):
            if diff['type'] == 'missing_sheet':
                scoring_points.append({
                    'name': f'缺少工作表-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 5,  # 每个缺失的工作表扣5分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'missing_sheet',
                        'sheet': diff['sheet']
                    },
                    'difference_type': '缺少工作表',
                    'question_content': '',
                    'answer_content': f'应包含工作表: {diff["sheet"]}'
                })
            elif diff['type'] == 'extra_sheet':
                scoring_points.append({
                    'name': f'额外工作表-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 每个额外工作表扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'extra_sheet',
                        'sheet': diff['sheet']
                    },
                    'difference_type': '额外工作表',
                    'question_content': f'包含额外工作表: {diff["sheet"]}',
                    'answer_content': '不应包含此工作表'
                })
            elif diff['type'] == 'missing_cell':
                scoring_points.append({
                    'name': f'缺少单元格-{diff["sheet"]}-{diff["cell"]}',
                    'description': diff['description'],
                    'points': 1,  # 每个缺失的单元格扣1分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'missing_cell',
                        'sheet': diff['sheet'],
                        'cell': diff['cell']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["cell"]}',
                    'difference_type': '缺少单元格',
                    'question_content': '',
                    'answer_content': f'应包含单元格: {diff["cell"]}'
                })
            elif diff['type'] == 'cell_value':
                scoring_points.append({
                    'name': f'单元格值错误-{diff["sheet"]}-{diff["cell"]}',
                    'description': diff['description'],
                    'points': 3,  # 每个错误扣3分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'cell_value',
                        'sheet': diff['sheet'],
                        'cell': diff['cell']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["cell"]}',
                    'difference_type': '单元格值',
                    'question_content': str(diff.get('template_value', '')) if diff.get('template_value') is not None else '',
                    'answer_content': str(diff.get('task_value', '')) if diff.get('task_value') is not None else ''
                })
            elif diff['type'] == 'cell_format':
                scoring_points.append({
                    'name': f'字体格式错误-{diff["sheet"]}-{diff["cell"]}',
                    'description': diff['description'],
                    'points': 1,  # 每个格式错误扣1分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'cell_format',
                        'sheet': diff['sheet'],
                        'cell': diff['cell']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["cell"]}',
                    'difference_type': '字体格式',
                    'question_content': '当前字体格式',
                    'answer_content': '标准字体格式'
                })
            elif diff['type'] == 'cell_alignment':
                scoring_points.append({
                    'name': f'对齐方式错误-{diff["sheet"]}-{diff["cell"]}',
                    'description': diff['description'],
                    'points': 1,  # 每个对齐错误扣1分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'cell_alignment',
                        'sheet': diff['sheet'],
                        'cell': diff['cell']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["cell"]}',
                    'difference_type': '对齐方式',
                    'question_content': '当前对齐方式',
                    'answer_content': '标准对齐方式'
                })
            elif diff['type'] == 'cell_border':
                scoring_points.append({
                    'name': f'边框格式错误-{diff["sheet"]}-{diff["cell"]}',
                    'description': diff['description'],
                    'points': 1,  # 每个边框错误扣1分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'cell_border',
                        'sheet': diff['sheet'],
                        'cell': diff['cell']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["cell"]}',
                    'difference_type': '边框格式',
                    'question_content': '当前边框格式',
                    'answer_content': '标准边框格式'
                })
            elif diff['type'] == 'number_format':
                scoring_points.append({
                    'name': f'数字格式错误-{diff["sheet"]}-{diff["cell"]}',
                    'description': diff['description'],
                    'points': 1,  # 每个数字格式错误扣1分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'number_format',
                        'sheet': diff['sheet'],
                        'cell': diff['cell']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["cell"]}',
                    'difference_type': '数字格式',
                    'question_content': '当前数字格式',
                    'answer_content': '标准数字格式'
                })
            elif diff['type'] == 'conditional_format':
                scoring_points.append({
                    'name': f'条件格式错误-{diff["sheet"]}-{diff["cell"]}',
                    'description': diff['description'],
                    'points': 2,  # 每个条件格式错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'conditional_format',
                        'sheet': diff['sheet'],
                        'cell': diff['cell']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["cell"]}',
                    'difference_type': '条件格式',
                    'question_content': '当前条件格式',
                    'answer_content': '标准条件格式'
                })
            elif diff['type'] == 'cell_formula':
                scoring_points.append({
                    'name': f'公式错误-{diff["sheet"]}-{diff["cell"]}',
                    'description': diff['description'],
                    'points': 4,  # 每个公式错误扣4分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'cell_formula',
                        'sheet': diff['sheet'],
                        'cell': diff['cell']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["cell"]}',
                    'difference_type': '公式',
                    'question_content': str(diff.get('template_formula', '')) if diff.get('template_formula') is not None else '',
                    'answer_content': str(diff.get('task_formula', '')) if diff.get('task_formula') is not None else ''
                })
            elif diff['type'] == 'missing_filter':
                scoring_points.append({
                    'name': f'缺少筛选功能-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 3,  # 缺少筛选功能扣3分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'missing_filter',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '筛选功能',
                    'question_content': '',
                    'answer_content': '应包含筛选功能'
                })
            elif diff['type'] == 'filter_range':
                scoring_points.append({
                    'name': f'筛选范围错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 筛选范围错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'filter_range',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '筛选范围',
                    'question_content': str(diff.get('template_range', '')),
                    'answer_content': str(diff.get('task_range', ''))
                })
            elif diff['type'] == 'filter_conditions':
                scoring_points.append({
                    'name': f'筛选条件错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 筛选条件错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'filter_conditions',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '筛选条件',
                    'question_content': '当前筛选条件',
                    'answer_content': '标准筛选条件'
                })
            elif diff['type'] == 'missing_sort':
                scoring_points.append({
                    'name': f'缺少排序功能-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 3,  # 缺少排序功能扣3分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'missing_sort',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '排序功能',
                    'question_content': '',
                    'answer_content': '应包含排序功能'
                })
            elif diff['type'] == 'sort_range':
                scoring_points.append({
                    'name': f'排序范围错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 排序范围错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'sort_range',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '排序范围',
                    'question_content': str(diff.get('template_range', '')),
                    'answer_content': str(diff.get('task_range', ''))
                })
            elif diff['type'] == 'sort_conditions':
                scoring_points.append({
                    'name': f'排序条件错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 排序条件错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'sort_conditions',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '排序条件',
                    'question_content': '当前排序条件',
                    'answer_content': '标准排序条件'
                })
            elif diff['type'] == 'chart_count':
                scoring_points.append({
                    'name': f'图表数量错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 3,  # 图表数量错误扣3分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'chart_count',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '图表数量',
                    'question_content': f'应包含{diff.get("template_count", 0)}个图表',
                    'answer_content': f'当前包含{diff.get("task_count", 0)}个图表'
                })
            elif diff['type'] == 'missing_chart':
                scoring_points.append({
                    'name': f'缺少图表-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 3,  # 缺少图表扣3分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'missing_chart',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '缺少图表',
                    'question_content': f'应包含第{diff.get("chart_index", 0)+1}个图表',
                    'answer_content': ''
                })
            elif diff['type'] == 'chart_type':
                scoring_points.append({
                    'name': f'图表类型错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 图表类型错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'chart_type',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '图表类型',
                    'question_content': f'第{diff.get("chart_index", 0)+1}个图表应为{diff.get("template_type", "")}类型',
                    'answer_content': f'当前为{diff.get("task_type", "")}类型'
                })
            elif diff['type'] == 'chart_title':
                scoring_points.append({
                    'name': f'图表标题错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 1,  # 图表标题错误扣1分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'chart_title',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '图表标题',
                    'question_content': f'第{diff.get("chart_index", 0)+1}个图表标题应为"{diff.get("template_title", "")}"',
                    'answer_content': f'当前为"{diff.get("task_title", "")}"'
                })
            elif diff['type'] == 'chart_x_axis':
                scoring_points.append({
                    'name': f'图表X轴错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 1,  # 图表X轴错误扣1分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'chart_x_axis',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '图表X轴',
                    'question_content': f'第{diff.get("chart_index", 0)+1}个图表X轴应为"{diff.get("template_x_axis", "")}"',
                    'answer_content': f'当前为"{diff.get("task_x_axis", "")}"'
                })
            elif diff['type'] == 'chart_y_axis':
                scoring_points.append({
                    'name': f'图表Y轴错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 1,  # 图表Y轴错误扣1分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'chart_y_axis',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '图表Y轴',
                    'question_content': f'第{diff.get("chart_index", 0)+1}个图表Y轴应为"{diff.get("template_y_axis", "")}"',
                    'answer_content': f'当前为"{diff.get("task_y_axis", "")}"'
                })
            elif diff['type'] == 'chart_legend':
                scoring_points.append({
                    'name': f'图表图例错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 1,  # 图表图例错误扣1分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'chart_legend',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '图表图例',
                    'question_content': f'第{diff.get("chart_index", 0)+1}个图表图例应为"{diff.get("template_legend", "")}"',
                    'answer_content': f'当前为"{diff.get("task_legend", "")}"'
                })
            elif diff['type'] == 'chart_data_series':
                scoring_points.append({
                    'name': f'图表数据系列错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 图表数据系列错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'chart_data_series',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '图表数据系列',
                    'question_content': f'第{diff.get("chart_index", 0)+1}个图表应包含{diff.get("template_count", 0)}个数据系列',
                    'answer_content': f'当前包含{diff.get("task_count", 0)}个数据系列'
                })
            elif diff['type'] == 'chart_position':
                scoring_points.append({
                    'name': f'图表位置错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 1,  # 图表位置错误扣1分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'chart_position',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '图表位置',
                    'question_content': f'第{diff.get("chart_index", 0)+1}个图表位置不正确',
                    'answer_content': '请调整图表位置'
                })
            elif diff['type'] == 'subtotal_count':
                scoring_points.append({
                    'name': f'分类汇总数量错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 3,  # 分类汇总数量错误扣3分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'subtotal_count',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '分类汇总数量',
                    'question_content': f'应包含{diff.get("template_count", 0)}个分类汇总',
                    'answer_content': f'当前包含{diff.get("task_count", 0)}个分类汇总'
                })
            elif diff['type'] == 'missing_subtotal':
                scoring_points.append({
                    'name': f'缺少分类汇总-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 3,  # 缺少分类汇总扣3分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'missing_subtotal',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '缺少分类汇总',
                    'question_content': f'应包含第{diff.get("subtotal_index", 0)+1}个分类汇总',
                    'answer_content': ''
                })
            elif diff['type'] == 'subtotal_cell':
                scoring_points.append({
                    'name': f'分类汇总位置错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 分类汇总位置错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'subtotal_cell',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '分类汇总位置',
                    'question_content': f'第{diff.get("subtotal_index", 0)+1}个分类汇总应在{diff.get("template_cell", "")}位置',
                    'answer_content': f'当前在{diff.get("task_cell", "")}位置'
                })
            elif diff['type'] == 'subtotal_function':
                scoring_points.append({
                    'name': f'分类汇总功能错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 分类汇总功能错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'subtotal_function',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '分类汇总功能',
                    'question_content': f'第{diff.get("subtotal_index", 0)+1}个分类汇总功能应为{diff.get("template_function", "")}',
                    'answer_content': f'当前为{diff.get("task_function", "")}'
                })
            elif diff['type'] == 'pivot_table_count':
                scoring_points.append({
                    'name': f'数据透视表数量错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 5,  # 数据透视表数量错误扣5分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'pivot_table_count',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '数据透视表数量',
                    'question_content': f'应包含{diff.get("template_count", 0)}个数据透视表',
                    'answer_content': f'当前包含{diff.get("task_count", 0)}个数据透视表'
                })
            elif diff['type'] == 'missing_pivot_table':
                scoring_points.append({
                    'name': f'缺少数据透视表-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 5,  # 缺少数据透视表扣5分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'missing_pivot_table',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '缺少数据透视表',
                    'question_content': f'应包含第{diff.get("pivot_index", 0)+1}个数据透视表',
                    'answer_content': ''
                })
            elif diff['type'] == 'pivot_table_name':
                scoring_points.append({
                    'name': f'数据透视表名称错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 数据透视表名称错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'pivot_table_name',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '数据透视表名称',
                    'question_content': f'第{diff.get("pivot_index", 0)+1}个数据透视表名称应为"{diff.get("template_name", "")}"',
                    'answer_content': f'当前为"{diff.get("task_name", "")}"'
                })
            elif diff['type'] == 'pivot_table_source':
                scoring_points.append({
                    'name': f'数据透视表数据源错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 3,  # 数据透视表数据源错误扣3分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'pivot_table_source',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '数据透视表数据源',
                    'question_content': f'第{diff.get("pivot_index", 0)+1}个数据透视表数据源应为"{diff.get("template_source", "")}"',
                    'answer_content': f'当前为"{diff.get("task_source", "")}"'
                })
            elif diff['type'] == 'pivot_table_row_fields':
                scoring_points.append({
                    'name': f'数据透视表行字段错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 数据透视表行字段错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'pivot_table_row_fields',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '数据透视表行字段',
                    'question_content': f'第{diff.get("pivot_index", 0)+1}个数据透视表行字段应为{diff.get("template_fields", [])}',
                    'answer_content': f'当前为{diff.get("task_fields", [])}'
                })
            elif diff['type'] == 'pivot_table_col_fields':
                scoring_points.append({
                    'name': f'数据透视表列字段错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 数据透视表列字段错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'pivot_table_col_fields',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '数据透视表列字段',
                    'question_content': f'第{diff.get("pivot_index", 0)+1}个数据透视表列字段应为{diff.get("template_fields", [])}',
                    'answer_content': f'当前为{diff.get("task_fields", [])}'
                })
            elif diff['type'] == 'pivot_table_data_fields':
                scoring_points.append({
                    'name': f'数据透视表数据字段错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 数据透视表数据字段错误扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'pivot_table_data_fields',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '数据透视表数据字段',
                    'question_content': f'第{diff.get("pivot_index", 0)+1}个数据透视表数据字段应为{diff.get("template_fields", [])}',
                    'answer_content': f'当前为{diff.get("task_fields", [])}'
                })
            elif diff['type'] == 'pivot_table_location':
                scoring_points.append({
                    'name': f'数据透视表位置错误-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 1,  # 数据透视表位置错误扣1分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'pivot_table_location',
                        'sheet': diff['sheet']
                    },
                    'cell_address': f'{diff["sheet"]}',
                    'difference_type': '数据透视表位置',
                    'question_content': f'第{diff.get("pivot_index", 0)+1}个数据透视表位置不正确',
                    'answer_content': '请调整数据透视表位置'
                })
            elif diff['type'] == 'missing_merged_range':
                scoring_points.append({
                    'name': f'缺少合并单元格-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 3,  # 缺少合并单元格扣3分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'missing_merged_range',
                        'sheet': diff['sheet'],
                        'merged_range': diff['merged_range']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["merged_range"]}',
                    'difference_type': '合并单元格',
                    'question_content': f'应包含合并单元格: {diff["merged_range"]}',
                    'answer_content': ''
                })
            elif diff['type'] == 'extra_merged_range':
                scoring_points.append({
                    'name': f'额外合并单元格-{diff["sheet"]}',
                    'description': diff['description'],
                    'points': 2,  # 额外合并单元格扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'extra_merged_range',
                        'sheet': diff['sheet'],
                        'merged_range': diff['merged_range']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["merged_range"]}',
                    'difference_type': '合并单元格',
                    'question_content': f'包含额外合并单元格: {diff["merged_range"]}',
                    'answer_content': ''
                })
            elif diff['type'] == 'region_border_missing':
                scoring_points.append({
                    'name': f'缺少区域边框-{diff["sheet"]}-{diff["region"]}',
                    'description': diff['description'],
                    'points': 3,  # 缺少区域边框扣3分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'region_border_missing',
                        'sheet': diff['sheet'],
                        'region': diff['region']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["region"]}',
                    'difference_type': '区域边框',
                    'question_content': f'应包含区域边框: {diff["region"]}',
                    'answer_content': ''
                })
            elif diff['type'] == 'region_border_mismatch':
                scoring_points.append({
                    'name': f'区域边框不匹配-{diff["sheet"]}-{diff["region"]}',
                    'description': diff['description'],
                    'points': 2,  # 区域边框不匹配扣2分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'region_border_mismatch',
                        'sheet': diff['sheet'],
                        'region': diff['region']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["region"]}',
                    'difference_type': '区域边框',
                    'question_content': f'区域 {diff["region"]} 边框格式不正确',
                    'answer_content': ''
                })
            elif diff['type'] == 'region_border_extra':
                scoring_points.append({
                    'name': f'额外区域边框-{diff["sheet"]}-{diff["region"]}',
                    'description': diff['description'],
                    'points': 1,  # 额外区域边框扣1分
                    'is_auto': True,
                    'auto_criteria': {
                        'type': 'region_border_extra',
                        'sheet': diff['sheet'],
                        'region': diff['region']
                    },
                    'cell_address': f'{diff["sheet"]}!{diff["region"]}',
                    'difference_type': '区域边框',
                    'question_content': f'包含额外区域边框: {diff["region"]}',
                    'answer_content': ''
                })
        
        return scoring_points
    
    def auto_generate_scoring_points_with_region_merge(self, differences):
        """
        根据差异点自动生成评分点，并将相邻的相同类型差异合并为区域差异
        """
        scoring_points = []
        
        # 按类型和工作表分组差异点
        grouped_differences = {}
        for diff in differences:
            key = (diff['type'], diff.get('sheet', ''))
            if key not in grouped_differences:
                grouped_differences[key] = []
            grouped_differences[key].append(diff)
        
        # 处理每个分组
        for (diff_type, sheet_name), group in grouped_differences.items():
            # 对于可以合并的类型，尝试合并为区域
            # 扩展支持更多可以合并的类型
            mergeable_types = [
                'cell_value',           # 单元格值
                'cell_format',          # 字体格式
                'cell_alignment',       # 对齐方式
                'cell_border',          # 边框格式
                'number_format',        # 数字格式
                'conditional_format',   # 条件格式
                'cell_formula'          # 公式
            ]
            
            if diff_type in mergeable_types:
                # 按单元格坐标排序
                sorted_group = sorted(group, key=lambda x: self._parse_cell_coordinate(x['cell']))
                
                # 对于公式类型，先按公式函数分组再合并
                if diff_type == 'cell_formula':
                    regions = self._group_and_merge_formulas(sorted_group)
                else:
                    # 尝试合并相邻的单元格为区域
                    regions = self._merge_adjacent_cells_to_regions(sorted_group)
                
                # 为每个区域生成评分点
                for region in regions:
                    if isinstance(region, list):  # 区域
                        # 合并多个单元格为区域
                        start_cell = region[0]['cell']
                        end_cell = region[-1]['cell']
                        region_name = f"{sheet_name}!{start_cell}:{end_cell}"
                        
                        # 根据差异类型设置不同的描述和分值
                        if diff_type == 'conditional_format':
                            scoring_points.append({
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 边框格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_border',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '边框格式',
                                'question_content': '当前边框格式',
                                'answer_content': '标准边框格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格值（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格值'
                            scoring_points.append({
                                'name': f'单元格值-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格值',
                                'question_content': '当前单元格值',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })

                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',

                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格值（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格值'
                            scoring_points.append({
                                'name': f'单元格值-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格值',
                                'question_content': '当前单元格值',
                                'answer_content': '标准单元格值'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',

                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格值（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格值'
                            scoring_points.append({
                                'name': f'单元格值-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格值',
                                'question_content': '当前单元格值',
                                'answer_content': '标准单元格值'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',

                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格值（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格值'
                            scoring_points.append({
                                'name': f'单元格值-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格值',
                                'question_content': '当前单元格값',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格值（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格值'
                            scoring_points.append({
                                'name': f'单元格값-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格값',
                                'question_content': '当前单元格값',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格值（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格값'
                            scoring_points.append({
                                'name': f'单元格값-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格값',
                                'question_content': '当前单元格값',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格값（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格값'
                            scoring_points.append({
                                'name': f'单元格값-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格값',
                                'question_content': '当前单元格값',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格값（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格값'
                            scoring_points.append({
                                'name': f'单元格값-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格값',
                                'question_content': '当前单元格값',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格값（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格값'
                            scoring_points.append({
                                'name': f'单元格값-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格값',
                                'question_content': '当前单元格값',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格值（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格值'
                            scoring_points.append({
                                'name': f'单元格值-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格值',
                                'question_content': '当前单元格值',
                                'answer_content': '标准单元格值'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格值（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格值'
                            scoring_points.append({
                                'name': f'单元格值-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格值',
                                'question_content': '当前单元格值',
                                'answer_content': '标准单元格值'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格值（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格值'
                            scoring_points.append({
                                'name': f'单元格值-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格值',
                                'question_content': '当前单元格值',
                                'answer_content': '标准单元格值'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格值（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格值'
                            scoring_points.append({
                                'name': f'单元格值-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格值',
                                'question_content': '当前单元格값',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格值（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格值'
                            scoring_points.append({
                                'name': f'单元格값-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格값',
                                'question_content': '当前单元格값',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格值（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格값'
                            scoring_points.append({
                                'name': f'单元格값-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格값',
                                'question_content': '当前单元格값',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格값（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格값'
                            scoring_points.append({
                                'name': f'单元格값-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格값',
                                'question_content': '当前单元格값',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格값（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格값'
                            scoring_points.append({
                                'name': f'单元格값-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格값',
                                'question_content': '当前单元格값',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
```

```
                                'name': f'条件格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 条件格式',
                                'points': 2 * len(region),  # 区域内每个单元格扣2分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'conditional_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '条件格式',
                                'question_content': '当前条件格式',
                                'answer_content': '标准条件格式'
                            })
                        elif diff_type == 'cell_value':
                            # 检查是否涉及公式
                            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in region)
                            if has_formula:
                                description = f'区域 {region_name} 单元格값（涉及公式检测）'
                            else:
                                description = f'区域 {region_name} 单元格값'
                            scoring_points.append({
                                'name': f'单元格값-{sheet_name}-{start_cell}:{end_cell}',
                                'description': description,
                                'points': 3 * len(region),  # 区域内每个单元格扣3分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_value',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '单元格값',
                                'question_content': '当前单元格값',
                                'answer_content': '标准单元格값'
                            })
                        elif diff_type == 'cell_format':
                            scoring_points.append({
                                'name': f'字体格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 字体格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '字体格式',
                                'question_content': '当前字体格式',
                                'answer_content': '标准字体格式'
                            })
                        elif diff_type == 'cell_alignment':
                            scoring_points.append({
                                'name': f'对齐方式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 对齐方式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_alignment',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '对齐方式',
                                'question_content': '当前对齐方式',
                                'answer_content': '标准对齐方式'
                            })
                        elif diff_type == 'cell_border':
                            scoring_points.append({
                                'name': f'边框格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 边框格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'cell_border',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '边框格式',
                                'question_content': '当前边框格式',
                                'answer_content': '标准边框格式'
                            })
                        elif diff_type == 'number_format':
                            scoring_points.append({
                                'name': f'数字格式-{sheet_name}-{start_cell}:{end_cell}',
                                'description': f'区域 {region_name} 数字格式',
                                'points': 1 * len(region),  # 区域内每个单元格扣1分
                                'is_auto': True,
                                'auto_criteria': {
                                    'type': 'number_format',
                                    'sheet': sheet_name,
                                    'region': region_name
                                },
                                'cell_address': region_name,
                                'difference_type': '数字格式',
                                'question_content': '当前数字格式',
                                'answer_content': '标准数字格式'
                            })
                        elif diff_type == 'cell_formula':
                            if isinstance(region, list):  # 区域
                                scoring_points.append({
                                    'name': f'公式-{sheet_name}-{start_cell}:{end_cell}',
                                    'description': f'区域 {region_name} 公式',
                                    'points': 4 * len(region),  # 区域内每个单元格扣4分
                                    'is_auto': True,
                                    'auto_criteria': {
                                        'type': 'cell_formula',
                                        'sheet': sheet_name,
                                        'region': region_name
                                    },
                                    'cell_address': region_name,
                                    'difference_type': '公式',
                                    'question_content': '当前公式',
                                    'answer_content': '标准公式'
                                })
                            else:  # 单个单元格
                                scoring_points.append({
                                    'name': f'公式-{sheet_name}-{region["cell"]}',
                                    'description': f'单元格 {region["cell"]} 公式',
                                    'points': 4,  # 单个单元格扣4分
                                    'is_auto': True,
                                    'auto_criteria': {
                                        'type': 'cell_formula',
                                        'sheet': sheet_name,
                                        'cell': region["cell"]
                                    },
                                    'cell_address': f'{sheet_name}!{region["cell"]}',
                                    'difference_type': '公式',
                                    'question_content': '当前公式',
                                    'answer_content': '标准公式'
                                })
                    else:  # 单个单元格
                        scoring_points.append(self._create_scoring_point_for_diff(region))
            else:
                # 对于不能合并的类型（包括合并单元格和区域边框），为每个差异点生成评分点
                for diff in group:
                    # 特殊处理合并单元格差异
                    if diff['type'] in ['missing_merged_range', 'extra_merged_range']:
                        scoring_points.append({
                            'name': f'{diff["type"]}-{diff["sheet"]}-{diff["merged_range"]}',
                            'description': diff['description'],
                            'points': 3 if diff['type'] == 'missing_merged_range' else 2,
                            'is_auto': True,
                            'auto_criteria': {
                                'type': diff['type'],
                                'sheet': diff['sheet'],
                                'merged_range': diff['merged_range']
                            },
                            'cell_address': f'{diff["sheet"]}!{diff["merged_range"]}',
                            'difference_type': '合并单元格',
                            'question_content': diff.get('question_content', ''),
                            'answer_content': diff.get('answer_content', '')
                        })
                    # 特殊处理区域边框差异
                    elif diff['type'] in ['region_border_missing', 'region_border_mismatch', 'region_border_extra']:
                        scoring_points.append({
                            'name': f'{diff["type"]}-{diff["sheet"]}-{diff["region"]}',
                            'description': diff['description'],
                            'points': 3 if diff['type'] == 'region_border_missing' else (2 if diff['type'] == 'region_border_mismatch' else 1),
                            'is_auto': True,
                            'auto_criteria': {
                                'type': diff['type'],
                                'sheet': diff['sheet'],
                                'region': diff['region']
                            },
                            'cell_address': f'{diff["sheet"]}!{diff["region"]}',
                            'difference_type': '区域边框',
                            'question_content': diff.get('question_content', ''),
                            'answer_content': diff.get('answer_content', '')
                        })
                    else:
                        scoring_points.append(self._create_scoring_point_for_diff(diff))
        
        return scoring_points
    
    def _group_and_merge_formulas(self, sorted_differences):
        """
        按公式函数类型分组并合并公式区域
        """
        if not sorted_differences:
            return []
        
        # 按公式函数类型分组
        function_groups = {}
        for diff in sorted_differences:
            formula = diff.get('template_formula', '') or diff.get('task_formula', '')
            func_name = self._extract_formula_function(formula)
            if func_name not in function_groups:
                function_groups[func_name] = []
            function_groups[func_name].append(diff)
        
        # 对每个函数组进行区域合并
        regions = []
        for func_name, group in function_groups.items():
            if len(group) == 1:
                # 单个单元格，直接添加为列表形式以便统一处理
                regions.append([group[0]])
            else:
                # 多个单元格，进行矩形区域合并
                group_regions = self._form_rectangular_regions(group)
                regions.extend(group_regions)
        
        return regions
    
    def _parse_cell_coordinate(self, cell_coord):
        """
        解析单元格坐标，返回(列号, 行号)元组用于排序
        """
        import re
        match = re.match(r'([A-Z]+)(\d+)', cell_coord)
        if match:
            col_str, row_str = match.groups()
            # 将列字母转换为数字
            col_num = 0
            for char in col_str:
                col_num = col_num * 26 + (ord(char) - ord('A') + 1)
            return (col_num, int(row_str))
        return (0, 0)
    
    def _merge_adjacent_cells_to_regions(self, sorted_differences):
        """
        将相邻的单元格差异合并为区域
        """
        if not sorted_differences:
            return []
        
        # 对于cell_value类型，需要特别处理涉及公式的单元格
        if sorted_differences and sorted_differences[0].get('type') == 'cell_value':
            # 检查是否涉及公式，如果涉及公式则不进行区域合并
            has_formula = any(diff.get('template_formula') or diff.get('task_formula') for diff in sorted_differences)
            if has_formula:
                # 涉及公式时，每个单元格单独处理
                return sorted_differences
        
        # 首先根据公式类型分组，然后再尝试形成矩形区域
        regions = self._form_formula_aware_rectangular_regions(sorted_differences)
        
        # 如果没有形成矩形区域，则使用原来的相邻合并逻辑
        if not regions:
            regions = []
            current_region = [sorted_differences[0]]
            
            for i in range(1, len(sorted_differences)):
                current_diff = sorted_differences[i]
                previous_diff = sorted_differences[i-1]
                
                # 检查是否相邻且公式类型相同
                if (self._are_cells_adjacent(previous_diff['cell'], current_diff['cell']) and 
                    self._have_same_formula_type(previous_diff, current_diff)):
                    current_region.append(current_diff)
                else:
                    # 不相邻或公式类型不同，结束当前区域
                    regions.append(current_region if len(current_region) > 1 else current_region[0])
                    current_region = [current_diff]
            
            # 添加最后一个区域
            regions.append(current_region if len(current_region) > 1 else current_region[0])
        
        # 尝试进一步合并区域为矩形区域
        merged_regions = self._merge_rectangular_regions(regions)
        
        return merged_regions
    
    def _have_same_formula_type(self, diff1, diff2):
        """
        检查两个差异是否具有相同的公式类型
        """
        # 如果不是公式类型的差异，返回True
        if diff1['type'] != 'cell_formula' or diff2['type'] != 'cell_formula':
            return True
        
        # 获取公式字符串
        formula1 = diff1.get('template_formula', '') or diff1.get('task_formula', '')
        formula2 = diff2.get('template_formula', '') or diff2.get('task_formula', '')
        
        # 提取公式函数名进行比较
        func1 = self._extract_formula_function(formula1)
        func2 = self._extract_formula_function(formula2)
        
        return func1 == func2
    
    def _extract_formula_function(self, formula):
        """
        从公式字符串中提取函数名
        """
        if not formula:
            return ''
        
        # 移除等号
        if formula.startswith('='):
            formula = formula[1:]
        
        # 提取第一个函数名
        import re
        match = re.match(r'^([A-Z]+)', formula)
        if match:
            return match.group(1)
        return ''
    
    def _form_formula_aware_rectangular_regions(self, differences):
        """
        根据公式类型形成矩形区域
        """
        if not differences:
            return []
        
        # 按公式类型分组
        formula_groups = {}
        other_differences = []
        
        for diff in differences:
            if diff['type'] == 'cell_formula':
                formula = diff.get('template_formula', '') or diff.get('task_formula', '')
                func_name = self._extract_formula_function(formula)
                key = ('cell_formula', func_name)
                if key not in formula_groups:
                    formula_groups[key] = []
                formula_groups[key].append(diff)
            else:
                other_differences.append(diff)
        
        # 对每个公式类型组形成矩形区域
        regions = []
        processed = set()
        
        for key, group in formula_groups.items():
            # 为每个公式类型组形成矩形区域
            group_regions = self._form_rectangular_regions(group)
            regions.extend(group_regions)
            
            # 标记已处理的单元格
            for region in group_regions:
                if isinstance(region, list):
                    for diff in region:
                        processed.add(diff['cell'])
                else:
                    processed.add(region['cell'])
        
        # 处理其他类型的差异
        remaining_differences = [diff for diff in other_differences if diff['cell'] not in processed]
        if remaining_differences:
            other_regions = self._form_rectangular_regions(remaining_differences)
            regions.extend(other_regions)
        
        return regions
    
    def _form_rectangular_regions(self, differences):
        """
        尝试将单元格差异组织成矩形区域
        """
        if not differences:
            return []
        
        # 按坐标分组
        coords = {}
        for diff in differences:
            coord = diff['cell']
            parsed = self._parse_cell_coordinate(coord)
            coords[coord] = {'diff': diff, 'col': parsed[0], 'row': parsed[1]}
        
        # 按行列排序
        sorted_coords = sorted(coords.keys(), key=lambda x: (coords[x]['row'], coords[x]['col']))
        
        # 尝试识别矩形区域
        regions = []
        processed = set()
        
        # 首先尝试识别大的连续矩形区域
        all_regions = self._find_all_rectangular_regions(coords, processed)
        regions.extend(all_regions)
        
        # 处理剩余的未处理单元格
        remaining_differences = [coords[coord]['diff'] for coord in sorted_coords if coord not in processed]
        for diff in remaining_differences:
            coord = diff['cell']
            if coord not in processed:
                regions.append(diff)
                processed.add(coord)
        
        return regions
    
    def _find_all_rectangular_regions(self, coords, processed):
        """
        查找所有可能的矩形区域（优化版本）
        """
        regions = []
        
        # 创建一个二维网格来表示哪些单元格存在
        grid = {}
        for coord, info in coords.items():
            col, row = info['col'], info['row']
            if row not in grid:
                grid[row] = set()
            grid[row].add(col)
        
        # 按行排序
        sorted_rows = sorted(grid.keys())
        
        # 查找最大的不重叠矩形区域
        used_cells = set()
        
        # 对于每个未使用的单元格，尝试找到包含它的最大矩形区域
        for row in sorted_rows:
            if row in grid:
                cols = sorted(grid[row])
                i = 0
                while i < len(cols):
                    col = cols[i]
                    coord = self._coordinate_to_cell(col, row)
                    
                    # 如果这个单元格已经被使用，跳过
                    if coord in used_cells:
                        i += 1
                        continue
                    
                    # 找到包含这个单元格的最大矩形区域
                    region_cells = self._find_max_rectangle_around_cell(coords, row, col, used_cells)
                    
                    if len(region_cells) >= 1:  # 允许单个单元格
                        regions.append(region_cells)
                        # 标记这些单元格为已使用
                        for cell_coord in [diff['cell'] for diff in region_cells]:
                            used_cells.add(cell_coord)
                    
                    i += 1
        
        # 标记所有已使用的单元格为已处理
        processed.update(used_cells)
        
        return regions
    
    def _find_max_rectangle_around_cell(self, coords, start_row, start_col, used_cells):
        """
        找到包含指定单元格的最大矩形区域
        """
        # 首先尝试向右扩展找到连续的列
        right_col = start_col
        while True:
            next_col = right_col + 1
            coord = self._coordinate_to_cell(next_col, start_row)
            if coord in coords and coord not in used_cells:
                right_col = next_col
            else:
                break
        
        # 尝试向左扩展
        left_col = start_col
        while True:
            prev_col = left_col - 1
            coord = self._coordinate_to_cell(prev_col, start_row)
            if coord in coords and coord not in used_cells:
                left_col = prev_col
            else:
                break
        
        # 现在向上和向下扩展行
        top_row = start_row
        bottom_row = start_row
        
        # 向下扩展
        current_row = start_row + 1
        while True:
            # 检查这一行是否包含从left_col到right_col的所有列
            all_columns_present = True
            for col in range(left_col, right_col + 1):
                coord = self._coordinate_to_cell(col, current_row)
                if coord not in coords or coord in used_cells:
                    all_columns_present = False
                    break
            
            if all_columns_present:
                bottom_row = current_row
                current_row += 1
            else:
                break
        
        # 向上扩展
        current_row = start_row - 1
        while True:
            # 检查这一行是否包含从left_col到right_col的所有列
            all_columns_present = True
            for col in range(left_col, right_col + 1):
                coord = self._coordinate_to_cell(col, current_row)
                if coord not in coords or coord in used_cells:
                    all_columns_present = False
                    break
            
            if all_columns_present:
                top_row = current_row
                current_row -= 1
            else:
                break
        
        # 收集这个矩形区域中的所有单元格
        region_cells = []
        for row in range(top_row, bottom_row + 1):
            for col in range(left_col, right_col + 1):
                coord = self._coordinate_to_cell(col, row)
                if coord in coords and coord not in used_cells:
                    region_cells.append(coords[coord]['diff'])
        
        return region_cells
    
    def _coordinate_to_cell(self, col, row):
        """
        将列号和行号转换为单元格坐标（如 (1, 1) -> 'A1'）
        """
        # 将列号转换为字母
        col_str = ""
        col_num = col
        while col_num > 0:
            col_num -= 1
            col_str = chr(col_num % 26 + ord('A')) + col_str
            col_num //= 26
        
        return f"{col_str}{row}"
    
    def _merge_rectangular_regions(self, regions):
        """
        将相邻的区域进一步合并为矩形区域
        """
        if not regions or len(regions) <= 1:
            return regions
        
        # 将区域转换为坐标范围
        region_ranges = []
        for region in regions:
            if isinstance(region, list):
                # 区域列表
                coords = [self._parse_cell_coordinate(diff['cell']) for diff in region]
                min_col = min(coord[0] for coord in coords)
                max_col = max(coord[0] for coord in coords)
                min_row = min(coord[1] for coord in coords)
                max_row = max(coord[1] for coord in coords)
                region_ranges.append({
                    'type': 'range',
                    'min_col': min_col,
                    'max_col': max_col,
                    'min_row': min_row,
                    'max_row': max_row,
                    'cells': region
                })
            else:
                # 单个单元格
                coord = self._parse_cell_coordinate(region['cell'])
                region_ranges.append({
                    'type': 'single',
                    'col': coord[0],
                    'row': coord[1],
                    'cell': region
                })
        
        # 尝试合并相邻的区域范围
        merged_ranges = []
        current_range = region_ranges[0]
        
        for i in range(1, len(region_ranges)):
            next_range = region_ranges[i]
            
            # 检查是否可以合并为矩形区域
            if self._can_merge_ranges(current_range, next_range):
                # 合并范围
                current_range = self._merge_two_ranges(current_range, next_range)
            else:
                # 不能合并，保存当前范围
                merged_ranges.append(current_range)
                current_range = next_range
        
        # 添加最后一个范围
        merged_ranges.append(current_range)
        
        # 将合并后的范围转换回区域格式
        final_regions = []
        for range_info in merged_ranges:
            if range_info['type'] == 'merged':
                final_regions.append(range_info['cells'])
            elif range_info['type'] == 'range':
                final_regions.append(range_info['cells'])
            else:
                final_regions.append(range_info['cell'])
        
        return final_regions
    
    def _can_merge_ranges(self, range1, range2):
        """
        检查两个区域范围是否可以合并为矩形区域
        """
        # 如果都是范围类型，检查是否可以合并
        if range1['type'] in ['range', 'merged'] and range2['type'] in ['range', 'merged']:
            # 检查是否在同一行或同一列且连续
            r1_min_col, r1_max_col = range1['min_col'], range1['max_col']
            r1_min_row, r1_max_row = range1['min_row'], range1['max_row']
            r2_min_col, r2_max_col = range2['min_col'], range2['max_col']
            r2_min_row, r2_max_row = range2['min_row'], range2['max_row']
            
            # 检查是否可以水平合并（在同一行范围内）
            if r1_min_row == r2_min_row and r1_max_row == r2_max_row:
                # 检查列是否连续
                return r1_max_col + 1 == r2_min_col or r2_max_col + 1 == r1_min_col
            
            # 检查是否可以垂直合并（在同一列范围内）
            if r1_min_col == r2_min_col and r1_max_col == r2_max_col:
                # 检查行是否连续
                return r1_max_row + 1 == r2_min_row or r2_max_row + 1 == r1_min_row
        
        return False
    
    def _merge_two_ranges(self, range1, range2):
        """
        合并两个区域范围
        """
        # 合并坐标范围
        min_col = min(range1['min_col'], range2['min_col'])
        max_col = max(range1['max_col'], range2['max_col'])
        min_row = min(range1['min_row'], range2['min_row'])
        max_row = max(range1['max_row'], range2['max_row'])
        
        # 合并单元格列表
        cells = []
        if range1['type'] in ['range', 'merged']:
            cells.extend(range1['cells'])
        else:
            cells.append(range1['cell'])
            
        if range2['type'] in ['range', 'merged']:
            cells.extend(range2['cells'])
        else:
            cells.append(range2['cell'])
        
        return {
            'type': 'merged',
            'min_col': min_col,
            'max_col': max_col,
            'min_row': min_row,
            'max_row': max_row,
            'cells': cells
        }
    
    def _are_cells_adjacent(self, cell1, cell2):
        """
        检查两个单元格是否相邻（在同一行或同一列且连续）
        """
        coord1 = self._parse_cell_coordinate(cell1)
        coord2 = self._parse_cell_coordinate(cell2)
        
        col1, row1 = coord1
        col2, row2 = coord2
        
        # 同一行且列相邻，或同一列且行相邻
        return (row1 == row2 and abs(col1 - col2) == 1) or (col1 == col2 and abs(row1 - row2) == 1)
    
    def _create_scoring_point_for_diff(self, diff):
        """
        为单个差异点创建评分点（复用原有逻辑）
        """
        # 根据差异类型设置不同的分值
        points_map = {
            'missing_sheet': 5,
            'extra_sheet': 2,
            'missing_cell': 1,
            'cell_value': 3,
            'cell_format': 1,
            'cell_alignment': 1,
            'cell_border': 1,
            'number_format': 1,
            'conditional_format': 2,
            'cell_formula': 4,
            'missing_filter': 3,
            'filter_range': 2,
            'filter_conditions': 2,
            'missing_sort': 3,
            'sort_range': 2,
            'sort_conditions': 2,
            'chart_count': 3,
            'missing_chart': 3,
            'chart_type': 2,
            'chart_title': 1,
            'chart_x_axis': 1,
            'chart_y_axis': 1,
            'chart_legend': 1,
            'chart_data_series': 2,
            'chart_position': 1,
            'subtotal_count': 3,
            'missing_subtotal': 3,
            'subtotal_cell': 2,
            'subtotal_function': 2,
            'pivot_table_count': 5,
            'missing_pivot_table': 5,
            'pivot_table_name': 2,
            'pivot_table_source': 3,
            'pivot_table_row_fields': 2,
            'pivot_table_col_fields': 2,
            'pivot_table_data_fields': 2,
            'pivot_table_location': 1
        }
        
        # 设置默认分值
        points = points_map.get(diff['type'], 1)
        
        return {
            'name': f'{diff["type"]}-{diff.get("sheet", "")}-{diff.get("cell", "")}',
            'description': diff.get('description', ''),
            'points': points,
            'is_auto': True,
            'auto_criteria': {
                'type': diff['type'],
                'sheet': diff.get('sheet', ''),
                'cell': diff.get('cell', '')
            },
            'cell_address': f'{diff.get("sheet", "")}!{diff.get("cell", "")}' if diff.get("cell") else diff.get("sheet", ""),
            'difference_type': diff.get('type', '未知类型'),
            'question_content': '',
            'answer_content': ''
        }