import openpyxl
from openpyxl.utils import get_column_letter
import pandas as pd
import numpy as np
import os
from ..models.template import Template
from ..models.student_file import StudentFile

class ExcelProcessor:
    """
    Excel文件处理器
    实现从设计文档中定义的核心功能：
    1. 数据提取层（Data Extractor）
    2. 对比层（Comparator）
    3. 评分层（Scorer）
    4. 报告层（Reporter）
    """
    
    def __init__(self):
        # 默认权重配置
        self.weights = {
            "data_entry": 0.1,
            "formulas": 0.3,
            "formats": 0.1,
            "data_processing": 0.2,
            "charts": 0.2,
            "pivot_tables": 0.1
        }
    
    def extract_excel_data(self, file_path):
        """
        提取Excel文件中的结构化数据
        """
        try:
            # 打开工作簿，分别获取公式和值
            workbook_formulas = openpyxl.load_workbook(file_path, data_only=False)  # 获取公式
            workbook_values = openpyxl.load_workbook(file_path, data_only=True)     # 获取计算后的值
            
            # 存储所有工作表的数据
            workbook_data = {}
            
            # 遍历所有工作表
            for sheet_name in workbook_formulas.sheetnames:
                sheet_formulas = workbook_formulas[sheet_name]
                sheet_values = workbook_values[sheet_name] if sheet_name in workbook_values.sheetnames else sheet_formulas
                
                # 提取工作表数据
                sheet_data = {
                    "cells": {},
                    "max_row": sheet_formulas.max_row,
                    "max_column": sheet_formulas.max_column
                }
                
                # 提取每个单元格的信息
                for row in range(1, sheet_formulas.max_row + 1):
                    for col in range(1, sheet_formulas.max_column + 1):
                        cell_formulas = sheet_formulas.cell(row=row, column=col)
                        cell_values = sheet_values.cell(row=row, column=col)
                        sheet_data["cells"][f"{get_column_letter(col)}{row}"] = self._extract_cell_info(cell_formulas, cell_values)
                
                # 提取合并单元格信息
                try:
                    for merged_range in sheet_formulas.merged_cells.ranges:
                        for row in range(merged_range.min_row, merged_range.max_row + 1):
                            for col in range(merged_range.min_col, merged_range.max_col + 1):
                                coord = f"{get_column_letter(col)}{row}"
                                if coord in sheet_data["cells"]:
                                    sheet_data["cells"][coord]["merged_range"] = str(merged_range)
                except Exception:
                    # 忽略合并单元格提取错误
                    pass
                
                # 提取筛选信息
                try:
                    sheet_data["filter_info"] = self._extract_filter_info(sheet_formulas)
                except Exception:
                    # 忽略筛选信息提取错误
                    sheet_data["filter_info"] = {}
                
                # 提取排序信息
                try:
                    sheet_data["sort_info"] = self._extract_sort_info(sheet_formulas)
                except Exception:
                    # 忽略排序信息提取错误
                    sheet_data["sort_info"] = {}
                
                # 提取图表信息
                try:
                    sheet_data["chart_info"] = self._extract_chart_info(sheet_formulas)
                except Exception:
                    # 忽略图表信息提取错误
                    sheet_data["chart_info"] = []
                
                # 提取分类汇总信息
                try:
                    sheet_data["subtotal_info"] = self._extract_subtotal_info(sheet_formulas)
                except Exception:
                    # 忽略分类汇总信息提取错误
                    sheet_data["subtotal_info"] = []
                
                # 提取数据透视表信息
                try:
                    sheet_data["pivot_table_info"] = self._extract_pivot_table_info(sheet_formulas)
                except Exception:
                    # 忽略数据透视表信息提取错误
                    sheet_data["pivot_table_info"] = []
                
                workbook_data[sheet_name] = sheet_data
            
            return workbook_data
            
        except Exception as e:
            raise Exception(f"提取Excel数据时出错: {str(e)}")
    
    def _extract_pivot_table_info(self, sheet):
        """
        提取数据透视表信息
        """
        pivot_tables = []
        
        try:
            # 遍历所有数据透视表
            for i, pivot_table in enumerate(sheet._pivots):
                pivot_info = {
                    "id": i,
                    "name": pivot_table.name if hasattr(pivot_table, 'name') else f"数据透视表{i+1}",
                }
                
                # 提取数据源信息
                if hasattr(pivot_table, 'cache') and pivot_table.cache:
                    cache = pivot_table.cache
                    if hasattr(cache, 'source') and cache.source:
                        source = cache.source
                        if hasattr(source, 'reference') and source.reference:
                            pivot_info["source"] = str(source.reference)
                
                # 提取字段信息
                if hasattr(pivot_table, 'rowFields'):
                    pivot_info["row_fields"] = [field.name for field in pivot_table.rowFields if hasattr(field, 'name')]
                
                if hasattr(pivot_table, 'colFields'):
                    pivot_info["col_fields"] = [field.name for field in pivot_table.colFields if hasattr(field, 'name')]
                
                if hasattr(pivot_table, 'dataFields'):
                    pivot_info["data_fields"] = [field.name for field in pivot_table.dataFields if hasattr(field, 'name')]
                
                # 提取位置信息
                if hasattr(pivot_table, 'location') and pivot_table.location:
                    location = pivot_table.location
                    if hasattr(location, 'ref'):
                        pivot_info["location"] = str(location.ref)
                
                pivot_tables.append(pivot_info)
            
            return pivot_tables
            
        except Exception as e:
            # 忽略数据透视表信息提取错误
            return []
    
    def _extract_subtotal_info(self, sheet):
        """
        提取分类汇总信息
        """
        subtotals = []
        
        try:
            # 遍历所有行，查找SUBTOTAL函数
            for row in range(1, sheet.max_row + 1):
                for col in range(1, sheet.max_column + 1):
                    cell = sheet.cell(row=row, column=col)
                    coord = f"{get_column_letter(col)}{row}"
                    
                    # 检查单元格是否包含SUBTOTAL函数
                    if cell.value and isinstance(cell.value, str) and cell.value.startswith("="):
                        formula = cell.value.upper()
                        if "SUBTOTAL(" in formula:
                            # 提取SUBTOTAL函数信息
                            subtotal_info = {
                                "cell": coord,
                                "formula": cell.value,
                                "function_num": self._extract_subtotal_function_num(formula)
                            }
                            subtotals.append(subtotal_info)
            
            return subtotals
            
        except Exception as e:
            # 忽略分类汇总信息提取错误
            return []
    
    def _extract_subtotal_function_num(self, formula):
        """
        提取SUBTOTAL函数的功能编号
        """
        try:
            # 查找SUBTOTAL函数中的功能编号
            import re
            match = re.search(r'SUBTOTAL\((\d+)', formula)
            if match:
                return int(match.group(1))
            return None
        except Exception:
            return None
    
    def _extract_chart_info(self, sheet):
        """
        提取图表信息
        """
        charts = []
        
        try:
            # 遍历所有图表
            for i, chart in enumerate(sheet._charts):
                chart_info = {
                    "id": i,
                    "type": chart.__class__.__name__ if hasattr(chart, '__class__') else "Unknown",
                }
                
                # 提取图表标题
                if hasattr(chart, 'title') and chart.title:
                    if hasattr(chart.title, 'tx') and chart.title.tx:
                        if hasattr(chart.title.tx, 'rich') and chart.title.tx.rich:
                            if hasattr(chart.title.tx.rich, 'p') and chart.title.tx.rich.p:
                                if len(chart.title.tx.rich.p) > 0:
                                    if hasattr(chart.title.tx.rich.p[0], 'add_r') and chart.title.tx.rich.p[0].add_r:
                                        if len(chart.title.tx.rich.p[0].add_r) > 0:
                                            chart_info["title"] = chart.title.tx.rich.p[0].add_r[0].t
                    elif hasattr(chart.title, 'text') and chart.title.text:
                        chart_info["title"] = chart.title.text
                
                # 提取X轴信息
                if hasattr(chart, 'x_axis') and chart.x_axis:
                    if hasattr(chart.x_axis, 'title') and chart.x_axis.title:
                        if hasattr(chart.x_axis.title, 'text') and chart.x_axis.title.text:
                            chart_info["x_axis"] = chart.x_axis.title.text
                
                # 提取Y轴信息
                if hasattr(chart, 'y_axis') and chart.y_axis:
                    if hasattr(chart.y_axis, 'title') and chart.y_axis.title:
                        if hasattr(chart.y_axis.title, 'text') and chart.y_axis.title.text:
                            chart_info["y_axis"] = chart.y_axis.title.text
                
                # 提取图例信息
                if hasattr(chart, 'legend') and chart.legend:
                    if hasattr(chart.legend, 'position'):
                        chart_info["legend"] = chart.legend.position
                
                # 提取数据系列数量
                if hasattr(chart, 'series'):
                    chart_info["data_series_count"] = len(chart.series)
                
                # 提取图表位置信息
                if hasattr(chart, 'anchor'):
                    anchor = chart.anchor
                    if hasattr(anchor, '_from') and hasattr(anchor, 'to'):
                        chart_info["position"] = {
                            "from": {
                                "col": anchor._from.col if hasattr(anchor._from, 'col') else 0,
                                "row": anchor._from.row if hasattr(anchor._from, 'row') else 0
                            },
                            "to": {
                                "col": anchor.to.col if hasattr(anchor.to, 'col') else 0,
                                "row": anchor.to.row if hasattr(anchor.to, 'row') else 0
                            }
                        }
                
                charts.append(chart_info)
            
            return charts
            
        except Exception as e:
            # 忽略图表信息提取错误
            return []
    
    def _extract_cell_info(self, cell_formulas, cell_values):
        """
        提取单元格信息，包括值、公式、格式等
        """
        # 获取单元格坐标
        row = cell_formulas.row
        col = cell_formulas.column
        coord = f"{get_column_letter(col)}{row}"
        
        # 正确提取公式和值
        cell_value = cell_values.value
        cell_formula = cell_formulas.value if isinstance(cell_formulas.value, str) and cell_formulas.value.startswith('=') else None
        
        # 提取基础信息
        cell_info = {
            "value": cell_value,
            "formula": cell_formula,
            "format": {
                "font": (
                    cell_formulas.font.name if cell_formulas.font.name else None,
                    cell_formulas.font.size if cell_formulas.font.size else None,
                    cell_formulas.font.bold if cell_formulas.font.bold else False,
                    cell_formulas.font.italic if cell_formulas.font.italic else False
                ),
                "alignment": (
                    cell_formulas.alignment.horizontal if cell_formulas.alignment.horizontal else None,
                    cell_formulas.alignment.vertical if cell_formulas.alignment.vertical else None
                ),
                "border": self._extract_border_info(cell_formulas.border),
                "number_format": cell_formulas.number_format if cell_formulas.number_format else None
            },
            "merged_range": None
        }
        
        # 提取条件格式信息
        conditional_formats = self._extract_conditional_formats(cell_formulas.parent, row, col, coord)
        if conditional_formats:
            cell_info["conditional_formats"] = conditional_formats
            
        return cell_info
    
    def _extract_conditional_formats(self, sheet, row, col, coord):
        """
        提取条件格式信息
        """
        conditional_formats = []
        
        try:
            # 遍历所有条件格式规则
            for conditional_format in sheet.conditional_formatting:
                # 检查当前单元格是否在条件格式应用范围内
                if hasattr(conditional_format, 'sqref'):
                    # 检查单元格是否在条件格式的范围之内
                    try:
                        from openpyxl.utils import range_boundaries, coordinate_to_tuple
                        # 获取条件格式应用的范围
                        sqref = conditional_format.sqref
                        # 检查当前单元格是否在范围内
                        if sqref:
                            # 正确解析范围并检查单元格是否在范围内
                            for range_str in str(sqref).split():
                                if self._is_cell_in_range(coord, range_str):
                                    # 提取条件格式规则信息
                                    for rule in conditional_format.rules:
                                        rule_info = {
                                            "type": rule.type if hasattr(rule, 'type') else "unknown",
                                            "formula": [str(f) for f in rule.formula] if hasattr(rule, 'formula') else [],
                                            "dxf": self._extract_dxf_info(rule.dxf) if hasattr(rule, 'dxf') else None
                                        }
                                        conditional_formats.append(rule_info)
                    except Exception:
                        # 忽略范围解析错误
                        pass
        except Exception as e:
            # 忽略条件格式提取错误，不影响主要功能
            pass
            
        return conditional_formats
    
    def _is_cell_in_range(self, cell_coord, range_str):
        """
        检查单元格是否在指定范围内
        """
        try:
            from openpyxl.utils import range_boundaries, coordinate_to_tuple
            # 解析范围
            min_col, min_row, max_col, max_row = range_boundaries(range_str)
            # 解析单元格坐标
            cell_row, cell_col = coordinate_to_tuple(cell_coord)
            # 检查单元格是否在范围内（确保所有值都不是None）
            if min_row is not None and max_row is not None and min_col is not None and max_col is not None:
                return min_row <= cell_row <= max_row and min_col <= cell_col <= max_col
            else:
                # 如果解析失败，回退到简单的字符串检查
                return cell_coord in range_str
        except Exception:
            # 如果解析失败，回退到简单的字符串检查
            return cell_coord in range_str
    
    def _extract_dxf_info(self, dxf):
        """
        提取DXF（差分格式）信息
        """
        if not dxf:
            return None
            
        dxf_info = {}
        
        # 提取字体信息
        if hasattr(dxf, 'font') and dxf.font:
            dxf_info["font"] = {
                "name": dxf.font.name if hasattr(dxf.font, 'name') else None,
                "size": dxf.font.size if hasattr(dxf.font, 'size') else None,
                "bold": dxf.font.bold if hasattr(dxf.font, 'bold') else False,
                "italic": dxf.font.italic if hasattr(dxf.font, 'italic') else False,
                "color": str(dxf.font.color.rgb) if hasattr(dxf.font, 'color') and hasattr(dxf.font.color, 'rgb') else None
            }
        
        # 提取填充信息
        if hasattr(dxf, 'fill') and dxf.fill:
            dxf_info["fill"] = self._extract_fill_info(dxf.fill)
        
        # 提取边框信息
        if hasattr(dxf, 'border') and dxf.border:
            dxf_info["border"] = self._extract_border_info(dxf.border)
            
        return dxf_info
    
    def _extract_fill_info(self, fill):
        """
        提取填充信息
        """
        if not fill:
            return None
            
        fill_info = {
            "patternType": fill.patternType if hasattr(fill, 'patternType') else None,
            "fgColor": str(fill.fgColor.rgb) if hasattr(fill, 'fgColor') and hasattr(fill.fgColor, 'rgb') else None,
            "bgColor": str(fill.bgColor.rgb) if hasattr(fill, 'bgColor') and hasattr(fill.bgColor, 'rgb') else None
        }
        
        return fill_info
    
    def _extract_border_info(self, border):
        """
        提取边框信息
        """
        # 简化处理，实际可以根据需要扩展
        if border and border.left and border.right and border.top and border.bottom:
            if border.left.style and border.right.style and border.top.style and border.bottom.style:
                return "all_solid"
            elif border.left.style or border.right.style or border.top.style or border.bottom.style:
                return "partial_solid"
        return "none"
    
    def compare_data_entry(self, template_data, student_data, sheet_name):
        """
        数据录入与编辑模块对比
        """
        errors = []
        total = 0
        match = 0
        
        # 确保工作表存在
        if sheet_name not in template_data:
            return {"match_ratio": 0, "errors": [f"模板中工作表 {sheet_name} 不存在"]}
        
        if sheet_name not in student_data:
            return {"match_ratio": 0, "errors": [f"学生文件中工作表 {sheet_name} 不存在"]}
        
        # 1. 单元格值对比
        for coord, template_cell in template_data[sheet_name]["cells"].items():
            student_cell = student_data[sheet_name]["cells"].get(coord)
            total += 1
            if not student_cell:
                errors.append(f"单元格{coord}缺失")
                continue
            
            # 检查模板单元格是否有公式
            template_has_formula = template_cell["formula"] is not None
            student_has_formula = student_cell["formula"] is not None
            
            # 如果模板单元格有公式，学生单元格也必须有公式
            if template_has_formula and not student_has_formula:
                errors.append(f"单元格{coord}缺少公式：预期使用公式'{template_cell['formula']}'")
                continue
            
            # 如果模板单元格没有公式但学生单元格有公式，这可能是正确的（额外功能）
            # 但如果模板要求手动输入值，学生使用了公式，这也可能被视为错误，取决于具体要求
            
            # 文本严格匹配，数值允许微小误差
            if isinstance(template_cell["value"], str):
                if template_cell["value"] != student_cell["value"]:
                    if template_has_formula:
                        errors.append(f"单元格{coord}公式结果错误：预期'{template_cell['value']}'，实际'{student_cell['value']}'，公式'{template_cell['formula']}'")
                    else:
                        errors.append(f"单元格{coord}值错误：预期'{template_cell['value']}'，实际'{student_cell['value']}'")
                else:
                    match += 1
            elif isinstance(template_cell["value"], (int, float)):
                if student_cell["value"] is None:
                    if template_cell["value"] != 0:  # 如果模板值不为0但学生值为None，则错误
                        if template_has_formula:
                            errors.append(f"单元格{coord}公式结果错误：预期{template_cell['value']}，实际为空，公式'{template_cell['formula']}'")
                        else:
                            errors.append(f"单元格{coord}值错误：预期{template_cell['value']}，实际为空")
                    else:
                        match += 1
                elif not np.isclose(template_cell["value"], student_cell["value"], atol=1e-3):
                    if template_has_formula:
                        errors.append(f"单元格{coord}公式结果错误：预期{template_cell['value']}，实际{student_cell['value']}，公式'{template_cell['formula']}'")
                    else:
                        errors.append(f"单元格{coord}数值错误：预期{template_cell['value']}，实际{student_cell['value']}")
                else:
                    match += 1
            else:
                # 其他类型直接比较
                if template_cell["value"] != student_cell["value"]:
                    if template_has_formula:
                        errors.append(f"单元格{coord}公式结果错误：预期'{template_cell['value']}'，实际'{student_cell['value']}'，公式'{template_cell['formula']}'")
                    else:
                        errors.append(f"单元格{coord}值错误：预期'{template_cell['value']}'，实际'{student_cell['value']}'")
                else:
                    match += 1
        
        # 2. 合并单元格对比
        template_merged = [v["merged_range"] for v in template_data[sheet_name]["cells"].values() if v["merged_range"]]
        student_merged = [v["merged_range"] for v in student_data[sheet_name]["cells"].values() if v["merged_range"]]
        if set(template_merged) != set(student_merged):
            errors.append(f"合并单元格不匹配：预期{template_merged}，实际{student_merged}")
        
        # 匹配度 = 匹配的单元格数 / 总单元格数
        match_ratio = match / total if total > 0 else 1.0  # 如果没有单元格要比较，则认为完全匹配
        return {"match_ratio": match_ratio, "errors": errors}
    
    def compare_formulas(self, template_data, student_data, sheet_name):
        """
        公式与函数模块对比
        """
        errors = []
        total = 0  # 需对比公式的单元格总数
        exact_match = 0  # 公式完全匹配
        equiv_match = 0  # 公式不同但结果相同（等效）
        
        # 确保工作表存在
        if sheet_name not in template_data:
            return {"match_ratio": 0, "errors": [f"模板中工作表 {sheet_name} 不存在"]}
        
        if sheet_name not in student_data:
            return {"match_ratio": 0, "errors": [f"学生文件中工作表 {sheet_name} 不存在"]}
        
        # 统计模板中有公式的单元格数
        template_formula_cells = {coord: cell for coord, cell in template_data[sheet_name]["cells"].items() if cell["formula"] is not None}
        
        if not template_formula_cells:
            # 如果模板中没有公式，认为完全匹配
            return {"match_ratio": 1.0, "errors": []}
        
        for coord, template_cell in template_formula_cells.items():
            total += 1
            student_cell = student_data[sheet_name]["cells"].get(coord)
            if not student_cell or student_cell["formula"] is None:
                errors.append(f"单元格{coord}缺少公式：预期'{template_cell['formula']}'")
                continue
            
            # 1. 公式完全匹配检查（格式+函数+参数+引用）
            if template_cell["formula"] == student_cell["formula"]:
                exact_match += 1
                continue
            
            # 2. 等效公式检查（结果相同但公式不同）
            if template_cell["value"] == student_cell["value"]:
                equiv_match += 1
                errors.append(f"单元格{coord}公式不一致但结果正确：预期'{template_cell['formula']}'，实际'{student_cell['formula']}'")
            else:
                errors.append(f"单元格{coord}公式错误：预期'{template_cell['formula']}'，实际'{student_cell['formula']}'，结果不匹配")
        
        # 匹配度 = （完全匹配数 + 等效匹配数×0.7） / 总公式数（按考试标准，等效给70%分）
        match_ratio = (exact_match + equiv_match * 0.7) / total if total > 0 else 1.0
        return {"match_ratio": match_ratio, "errors": errors}
    


    def _extract_conditional_formatting(self, sheet):
        """提取条件格式信息"""
        conditional_formats = []
        
        for conditional_formatting in sheet.conditional_formatting:
            for rule in conditional_formatting.rules:
                format_info = {
                    'type': rule.type,  # 条件类型
                    'formula': rule.formula if hasattr(rule, 'formula') else None,
                    'priority': rule.priority if hasattr(rule, 'priority') else None,
                    'format_properties': {
                        'fill_color': rule.dxf.fill.bgColor.rgb if rule.dxf and rule.dxf.fill else None,
                        'font_color': rule.dxf.font.color.rgb if rule.dxf and rule.dxf.font else None,
                    }
                }
                conditional_formats.append(format_info)
        
        return conditional_formats

    def compare_formats(self, template_data, student_data, sheet_name):
        """
        格式设置模块对比
        """
        errors = []
        total_format_items = 0  # 总格式项数（每个单元格含多个格式项）
        match_items = 0         # 匹配的格式项数
        
        # 确保工作表存在
        if sheet_name not in template_data:
            return {"match_ratio": 0, "errors": [f"模板中工作表 {sheet_name} 不存在"]}
        
        if sheet_name not in student_data:
            return {"match_ratio": 0, "errors": [f"学生文件中工作表 {sheet_name} 不存在"]}
        
        for coord, template_cell in template_data[sheet_name]["cells"].items():
            student_cell = student_data[sheet_name]["cells"].get(coord)
            if not student_cell:
                continue
            
            # 1. 字体对比（名称、大小、加粗、斜体）
            total_format_items += 1
            if template_cell["format"]["font"] != student_cell["format"]["font"]:
                errors.append(f"单元格{coord}字体错误：预期{template_cell['format']['font']}，实际{student_cell['format']['font']}")
            else:
                match_items += 1
            
            # 2. 对齐方式对比
            total_format_items += 1
            if template_cell["format"]["alignment"] != student_cell["format"]["alignment"]:
                errors.append(f"单元格{coord}对齐错误：预期{template_cell['format']['alignment']}，实际{student_cell['format']['alignment']}")
            else:
                match_items += 1
            
            # 3. 边框对比（简化为是否匹配预设样式）
            total_format_items += 1
            if template_cell["format"]["border"] != student_cell["format"]["border"]:
                errors.append(f"单元格{coord}边框错误：预期{template_cell['format']['border']}，实际{student_cell['format']['border']}")
            else:
                match_items += 1
        
        # 匹配度 = 匹配的格式项数 / 总格式项数
        match_ratio = match_items / total_format_items if total_format_items > 0 else 1.0
        return {"match_ratio": match_ratio, "errors": errors}
    
    def compare_data_processing(self, template_data, student_data, sheet_name):
        """
        数据处理模块（排序/筛选/分类汇总）对比
        """
        errors = []
        match_ratio = 0
        check_items = 0  # 检查项总数
        match_items = 0  # 匹配项数
        
        # 确保工作表存在
        if sheet_name not in template_data:
            return {"match_ratio": 0, "errors": [f"模板中工作表 {sheet_name} 不存在"]}
        
        if sheet_name not in student_data:
            return {"match_ratio": 0, "errors": [f"学生文件中工作表 {sheet_name} 不存在"]}
        
        # 1. 排序对比
        template_sort = template_data[sheet_name].get("sort_info")
        student_sort = student_data[sheet_name].get("sort_info")
        if template_sort:
            check_items += 1
            if not student_sort:
                errors.append("未执行排序操作")
            else:
                # 对比排序范围和关键字
                if template_sort["range"] != student_sort["range"]:
                    errors.append(f"排序范围错误：预期{template_sort['range']}，实际{student_sort['range']}")
                elif template_sort["keys"] != student_sort["keys"]:
                    errors.append(f"排序关键字错误：预期{template_sort['keys']}，实际{student_sort['keys']}")
                else:
                    match_items += 1
        
        # 2. 筛选对比（类似排序逻辑）
        template_filter = template_data[sheet_name].get("filter_info")
        student_filter = student_data[sheet_name].get("filter_info")
        if template_filter:
            check_items += 1
            if not student_filter:
                errors.append("未执行筛选操作")
            else:
                # 对比筛选范围和条件
                if template_filter["range"] != student_filter["range"]:
                    errors.append(f"筛选范围错误：预期{template_filter['range']}，实际{student_filter['range']}")
                elif template_filter["conditions"] != student_filter["conditions"]:
                    errors.append(f"筛选条件错误：预期{template_filter['conditions']}，实际{student_filter['conditions']}")
                else:
                    match_items += 1
        
        match_ratio = match_items / check_items if check_items > 0 else 1.0
        return {"match_ratio": match_ratio, "errors": errors}
    
    def compare_charts(self, template_data, student_data, sheet_name):
        """
        图表制作模块对比
        """
        errors = []
        
        # 确保工作表存在
        if sheet_name not in template_data:
            return {"match_ratio": 0, "errors": [f"模板中工作表 {sheet_name} 不存在"]}
        
        if sheet_name not in student_data:
            return {"match_ratio": 0, "errors": [f"学生文件中工作表 {sheet_name} 不存在"]}
        
        template_charts = template_data[sheet_name]["charts"]
        student_charts = student_data[sheet_name]["charts"]
        
        # 1. 图表数量对比
        if len(template_charts) != len(student_charts):
            errors.append(f"图表数量错误：预期{len(template_charts)}个，实际{len(student_charts)}个")
            return {"match_ratio": 0, "errors": errors}
        
        # 如果都没有图表，认为完全匹配
        if len(template_charts) == 0:
            return {"match_ratio": 1.0, "errors": []}
        
        # 2. 逐个图表对比
        match_charts = 0
        for i, (t_chart, s_chart) in enumerate(zip(template_charts, student_charts)):
            chart_errors = []
            # 图表类型
            if t_chart.get("type") != s_chart.get("type"):
                chart_errors.append(f"类型错误：预期{t_chart.get('type')}，实际{s_chart.get('type')}")
            # 数据源
            if t_chart.get("data_range") != s_chart.get("data_range"):
                chart_errors.append(f"数据源错误：预期{t_chart.get('data_range')}，实际{s_chart.get('data_range')}")
            # 标题
            if t_chart.get("title") != s_chart.get("title"):
                chart_errors.append(f"标题错误：预期'{t_chart.get('title')}'，实际'{s_chart.get('title')}'")
            
            if not chart_errors:
                match_charts += 1
            else:
                errors.append(f"图表{i+1}错误：{'; '.join(chart_errors)}")
        
        # 匹配度 = 匹配的图表数 / 总图表数
        match_ratio = match_charts / len(template_charts) if template_charts else 1.0
        return {"match_ratio": match_ratio, "errors": errors}
    
    def compare_pivot_tables(self, template_data, student_data, sheet_name):
        """
        数据透视表模块对比
        """
        errors = []
        
        # 确保工作表存在
        if sheet_name not in template_data:
            return {"match_ratio": 0, "errors": [f"模板中工作表 {sheet_name} 不存在"]}
        
        if sheet_name not in student_data:
            return {"match_ratio": 0, "errors": [f"学生文件中工作表 {sheet_name} 不存在"]}
        
        template_pivots = template_data[sheet_name]["pivot_tables"]
        student_pivots = student_data[sheet_name]["pivot_tables"]
        
        # 1. 数据透视表数量对比
        if len(template_pivots) != len(student_pivots):
            errors.append(f"数据透视表数量错误：预期{len(template_pivots)}个，实际{len(student_pivots)}个")
            return {"match_ratio": 0, "errors": errors}
        
        # 如果都没有数据透视表，认为完全匹配
        if len(template_pivots) == 0:
            return {"match_ratio": 1.0, "errors": []}
        
        # 2. 逐个透视表对比
        match_pivots = 0
        for i, (t_pivot, s_pivot) in enumerate(zip(template_pivots, student_pivots)):
            pivot_errors = []
            # 数据源
            if t_pivot.get("data_source") != s_pivot.get("data_source"):
                pivot_errors.append(f"数据源错误：预期{t_pivot.get('data_source')}，实际{s_pivot.get('data_source')}")
            # 行/列字段
            if t_pivot.get("row_fields") != s_pivot.get("row_fields"):
                pivot_errors.append(f"行字段错误：预期{t_pivot.get('row_fields')}，实际{s_pivot.get('row_fields')}")
            # 值字段及汇总方式
            if t_pivot.get("value_fields") != s_pivot.get("value_fields"):
                pivot_errors.append(f"值字段错误：预期{t_pivot.get('value_fields')}，实际{s_pivot.get('value_fields')}")
            
            if not pivot_errors:
                match_pivots += 1
            else:
                errors.append(f"数据透视表{i+1}错误：{'; '.join(pivot_errors)}")
        
        # 匹配度 = 匹配的透视表数 / 总透视表数
        match_ratio = match_pivots / len(template_pivots) if template_pivots else 1.0
        return {"match_ratio": match_ratio, "errors": errors}
    
    def calculate_score(self, comparison_results):
        """
        评分层：按权重计算得分
        """
        scores = {}
        total_score = 0.0
        
        for module, result in comparison_results.items():
            # 模块得分 = 匹配度 × 100 × 权重
            module_score = result["match_ratio"] * 100 * self.weights.get(module, 0)
            scores[module] = {
                "match_ratio": result["match_ratio"],
                "score": round(module_score, 1)
            }
            total_score += module_score
        
        scores["total"] = round(total_score, 1)
        return scores
    
    def generate_report(self, all_results, report_path):
        """
        报告层：生成含知识点详情的评分报告
        """
        # 使用pandas创建DataFrame
        report_data = []
        
        for result in all_results:
            row = {
                "文件名": result["filename"],
                "总分": result["scores"]["total"],
                "是否及格": "是" if result["scores"]["total"] >= 60 else "否"
            }
            
            # 添加各模块得分
            for module, score_info in result["scores"].items():
                if module != "total":
                    row[f"{module}_得分"] = score_info["score"]
            
            # 添加错误详情
            error_details = []
            for module, errors in result["errors"].items():
                if errors:
                    error_details.append(f"{module}: {'; '.join(errors)}")
            
            row["错误详情"] = "; ".join(error_details) if error_details else "无"
            report_data.append(row)
        
        # 创建DataFrame并保存为Excel
        df = pd.DataFrame(report_data)
        df.to_excel(report_path, index=False)
        
        return report_path
    
    def process_single_file(self, template_path, student_file_path):
        """
        处理单个学生文件
        """
        try:
            # 1. 提取模板数据
            template_data = self.extract_excel_data(template_path)
            
            # 2. 提取学生文件数据
            student_data = self.extract_excel_data(student_file_path)
            
            # 确定要比较的工作表名称
            sheet_names = list(template_data.keys())
            if not sheet_names:
                sheet_names = list(student_data.keys()) if student_data else ["Sheet1"]
            if not sheet_names:
                sheet_names = ["Sheet1"]
            
            sheet_name = sheet_names[0]  # 使用第一个工作表
            
            # 3. 各模块对比
            comparisons = {
                "data_entry": self.compare_data_entry(template_data, student_data, sheet_name),
                "formulas": self.compare_formulas(template_data, student_data, sheet_name),
                "formats": self.compare_formats(template_data, student_data, sheet_name),
                "data_processing": self.compare_data_processing(template_data, student_data, sheet_name),
                "charts": self.compare_charts(template_data, student_data, sheet_name),
                "pivot_tables": self.compare_pivot_tables(template_data, student_data, sheet_name)
            }
            
            # 4. 计算得分
            scores = self.calculate_score(comparisons)
            
            # 5. 返回结果
            return {
                "scores": scores,
                "errors": {k: v["errors"] for k, v in comparisons.items()}
            }
        except Exception as e:
            raise Exception(f"处理文件时出错: {str(e)}")
    
    def process_single_file_with_scoring_points(self, template_path, student_file_path, template_id):
        """
        基于评分点处理单个学生文件
        """
        try:
            from ..models.scoring_point import ScoringPoint, ScoringItem, ScoringItemPoint
            from .. import db
            
            # 1. 提取模板数据
            template_data = self.extract_excel_data(template_path)
            
            # 2. 提取学生文件数据
            student_data = self.extract_excel_data(student_file_path)
            
            # 3. 获取该模板的所有组合得分项（只处理组合得分项，不处理单独的评分点）
            scoring_items = ScoringItem.query.filter_by(template_id=template_id, is_active=True).all()
            
            # 4. 根据组合得分项进行评分
            total_score = 0.0
            max_score = 0.0
            scoring_results = []
            error_details = []  # 收集错误详情
            
            # 只处理组合得分项
            for item in scoring_items:
                max_score += item.total_points
                # 检查组合得分项中的所有评分点是否都正确
                all_correct = True
                item_error_details = []
                item_correct_details = []  # 收集正确的详情
                
                # 获取组合得分项包含的评分点
                item_points = ScoringItemPoint.query.filter_by(scoring_item_id=item.id).all()
                for item_point in item_points:
                    point = ScoringPoint.query.get(item_point.scoring_point_id)
                    if point:
                        is_correct = self.check_scoring_point(point, template_data, student_data)
                        if not is_correct:
                            all_correct = False
                            item_error_details.append(f"组合得分项 '{item.name}' 中的评分点 '{point.name}' 未通过检查")
                        else:
                            # 只记录未通过检查的评分点，通过的评分点不记录以减少冗余信息
                            item_correct_details.append(f"组合得分项 '{item.name}' 中的评分点 '{point.name}' 检查通过")
                
                if all_correct:
                    total_score += item.total_points
                    scoring_results.append({
                        "id": item.id,
                        "name": item.name,
                        "points": item.total_points,
                        "earned": item.total_points,
                        "correct": True,
                        "type": "scoring_item"
                    })
                    # 可选：记录通过的组合得分项
                    # error_details.extend(item_correct_details)
                else:
                    scoring_results.append({
                        "id": item.id,
                        "name": item.name,
                        "points": item.total_points,
                        "earned": 0,
                        "correct": False,
                        "type": "scoring_item"
                    })
                    # 添加错误详情
                    error_details.extend(item_error_details)
            
            # 5. 计算总分（使用实际得分总和，而不是百分制）
            final_score = total_score
            
            # 6. 返回结果
            return {
                "scores": {
                    "total": round(final_score, 1),  # 使用实际得分作为总分
                    "max_score": max_score,  # 添加最大得分信息
                    "details": scoring_results
                },
                "errors": error_details  # 返回错误详情
            }
        except Exception as e:
            raise Exception(f"基于评分点处理文件时出错: {str(e)}")
    
    def check_scoring_point(self, point, template_data, student_data):
        """
        检查单个评分点是否正确
        """
        try:
            # 根据评分点类型进行检查
            if point.difference_type == "单元格值":
                return self.check_cell_value(point, template_data, student_data)
            elif point.difference_type == "公式":
                return self.check_cell_formula(point, template_data, student_data)
            elif point.difference_type == "字体格式":
                return self.check_cell_font_format(point, template_data, student_data)
            elif point.difference_type == "对齐方式":
                return self.check_cell_alignment(point, template_data, student_data)
            elif point.difference_type == "边框格式":
                return self.check_cell_border(point, template_data, student_data)
            elif point.difference_type == "筛选功能":
                return self.check_filter_function(point, template_data, student_data)
            elif point.difference_type == "筛选范围":
                return self.check_filter_range(point, template_data, student_data)
            else:
                # 默认返回正确（简化处理）
                return True
        except Exception as e:
            print(f"评分点检查出错: {point.name}, 错误: {str(e)}")
            # 出错时默认返回错误
            return False
    
    def check_cell_value(self, point, template_data, student_data):
        """
        检查单元格值是否正确
        """
        try:
            if not point.cell_address:
                print(f"评分点 {point.name} 没有单元格地址")
                return False
            
            # 解析单元格地址
            parts = point.cell_address.split('!')
            if len(parts) != 2:
                print(f"评分点 {point.name} 单元格地址格式不正确: {point.cell_address}")
                return False
                
            sheet_name = parts[0]
            cell_coord = parts[1]
            
            # 确保工作表存在
            if sheet_name not in template_data or sheet_name not in student_data:
                print(f"评分点 {point.name} 工作表不存在: {sheet_name}")
                return False
            
            # 获取模板和学生文件中的单元格值
            template_sheet = template_data[sheet_name]
            student_sheet = student_data[sheet_name]
            
            template_cell = template_sheet["cells"].get(cell_coord)
            student_cell = student_sheet["cells"].get(cell_coord)
            
            if not template_cell or not student_cell:
                print(f"评分点 {point.name} 单元格不存在: {cell_coord}")
                return False
            
            # 比较值
            template_value = template_cell["value"]
            student_value = student_cell["value"]
            
            print(f"评分点 {point.name} 模板值: {template_value}, 学生值: {student_value}")
            
            # 文本严格匹配，数值允许微小误差
            if isinstance(template_value, str):
                result = template_value == student_value
                print(f"评分点 {point.name} 文本比较结果: {result}")
                return result
            elif isinstance(template_value, (int, float)):
                if student_value is None:
                    result = template_value == 0  # 如果模板值为0但学生值为None，则认为正确
                    print(f"评分点 {point.name} 数值比较结果 (学生值为None): {result}")
                    return result
                elif isinstance(student_value, (int, float)):
                    result = np.isclose(template_value, student_value, atol=1e-3)
                    print(f"评分点 {point.name} 数值比较结果: {result}")
                    return result
                else:
                    print(f"评分点 {point.name} 数值类型不匹配")
                    return False
            else:
                # 其他类型直接比较
                # 处理None值的情况
                if template_value is None and student_value is None:
                    result = True
                elif template_value is None:
                    result = student_value == "" or student_value == 0
                elif student_value is None:
                    result = template_value == "" or template_value == 0
                else:
                    result = template_value == student_value
                    
                print(f"评分点 {point.name} 其他类型比较结果: {result}")
                return result
        except Exception as e:
            print(f"单元格值检查出错: {point.name}, 错误: {str(e)}")
            return False
    
    def check_cell_formula(self, point, template_data, student_data):
        """
        检查单元格公式是否正确
        """
        try:
            if not point.cell_address:
                print(f"评分点 {point.name} 没有单元格地址")
                return False
            
            # 解析单元格地址
            parts = point.cell_address.split('!')
            if len(parts) != 2:
                print(f"评分点 {point.name} 单元格地址格式不正确: {point.cell_address}")
                return False
                
            sheet_name = parts[0]
            cell_coord = parts[1]
            
            # 确保工作表存在
            if sheet_name not in template_data or sheet_name not in student_data:
                print(f"评分点 {point.name} 工作表不存在: {sheet_name}")
                return False
            
            # 获取模板和学生文件中的单元格公式
            template_sheet = template_data[sheet_name]
            student_sheet = student_data[sheet_name]
            
            template_cell = template_sheet["cells"].get(cell_coord)
            student_cell = student_sheet["cells"].get(cell_coord)
            
            if not template_cell or not student_cell:
                print(f"评分点 {point.name} 单元格不存在: {cell_coord}")
                return False
            
            # 比较公式
            template_formula = template_cell["formula"]
            student_formula = student_cell["formula"]
            
            print(f"评分点 {point.name} 模板公式: {template_formula}, 学生公式: {student_formula}")
            
            # 如果模板没有公式，学生也不应该有公式
            if template_formula is None and student_formula is None:
                result = True
            elif template_formula is not None and student_formula is not None:
                result = template_formula == student_formula
            else:
                # 一个有公式一个没有公式，认为不正确
                result = False
                
            print(f"评分点 {point.name} 公式比较结果: {result}")
            return result
        except Exception as e:
            print(f"单元格公式检查出错: {point.name}, 错误: {str(e)}")
            return False
    
    def check_cell_font_format(self, point, template_data, student_data):
        """
        检查单元格字体格式是否正确
        """
        try:
            if not point.cell_address:
                return False
            
            # 解析单元格地址
            parts = point.cell_address.split('!')
            if len(parts) != 2:
                return False
                
            sheet_name = parts[0]
            cell_coord = parts[1]
            
            # 确保工作表存在
            if sheet_name not in template_data or sheet_name not in student_data:
                return False
            
            # 获取模板和学生文件中的单元格格式
            template_sheet = template_data[sheet_name]
            student_sheet = student_data[sheet_name]
            
            template_cell = template_sheet["cells"].get(cell_coord)
            student_cell = student_sheet["cells"].get(cell_coord)
            
            if not template_cell or not student_cell:
                return False
            
            # 比较字体格式
            template_font = template_cell["format"]["font"]
            student_font = student_cell["format"]["font"]
            
            return template_font == student_font
        except Exception:
            return False
    
    def check_cell_alignment(self, point, template_data, student_data):
        """
        检查单元格对齐方式是否正确
        """
        try:
            if not point.cell_address:
                return False
            
            # 解析单元格地址
            parts = point.cell_address.split('!')
            if len(parts) != 2:
                return False
                
            sheet_name = parts[0]
            cell_coord = parts[1]
            
            # 确保工作表存在
            if sheet_name not in template_data or sheet_name not in student_data:
                return False
            
            # 获取模板和学生文件中的单元格格式
            template_sheet = template_data[sheet_name]
            student_sheet = student_data[sheet_name]
            
            template_cell = template_sheet["cells"].get(cell_coord)
            student_cell = student_sheet["cells"].get(cell_coord)
            
            if not template_cell or not student_cell:
                return False
            
            # 比较对齐方式
            template_alignment = template_cell["format"]["alignment"]
            student_alignment = student_cell["format"]["alignment"]
            
            return template_alignment == student_alignment
        except Exception:
            return False
    
    def check_cell_border(self, point, template_data, student_data):
        """
        检查单元格边框格式是否正确
        """
        try:
            if not point.cell_address:
                return False
            
            # 解析单元格地址
            parts = point.cell_address.split('!')
            if len(parts) != 2:
                return False
                
            sheet_name = parts[0]
            cell_coord = parts[1]
            
            # 确保工作表存在
            if sheet_name not in template_data or sheet_name not in student_data:
                return False
            
            # 获取模板和学生文件中的单元格格式
            template_sheet = template_data[sheet_name]
            student_sheet = student_data[sheet_name]
            
            template_cell = template_sheet["cells"].get(cell_coord)
            student_cell = student_sheet["cells"].get(cell_coord)
            
            if not template_cell or not student_cell:
                return False
            
            # 比较边框格式
            template_border = template_cell["format"]["border"]
            student_border = student_cell["format"]["border"]
            
            return template_border == student_border
        except Exception:
            return False
    
    def check_filter_function(self, point, template_data, student_data):
        """
        检查筛选功能是否正确
        """
        try:
            if not point.cell_address:
                return False
            
            sheet_name = point.cell_address
            
            # 确保工作表存在
            if sheet_name not in template_data or sheet_name not in student_data:
                return False
            
            # 获取模板和学生文件中的筛选信息
            template_sheet = template_data[sheet_name]
            student_sheet = student_data[sheet_name]
            
            template_filter = template_sheet.get("filter_info", {})
            student_filter = student_sheet.get("filter_info", {})
            
            # 检查是否有筛选功能
            has_template_filter = bool(template_filter)
            has_student_filter = bool(student_filter)
            
            return has_template_filter == has_student_filter
        except Exception:
            return False
    
    def check_filter_range(self, point, template_data, student_data):
        """
        检查筛选范围是否正确
        """
        try:
            if not point.cell_address:
                return False
            
            sheet_name = point.cell_address
            
            # 确保工作表存在
            if sheet_name not in template_data or sheet_name not in student_data:
                return False
            
            # 获取模板和学生文件中的筛选信息
            template_sheet = template_data[sheet_name]
            student_sheet = student_data[sheet_name]
            
            template_filter = template_sheet.get("filter_info", {})
            student_filter = student_sheet.get("filter_info", {})
            
            # 检查筛选范围
            template_range = template_filter.get("range", "")
            student_range = student_filter.get("range", "")
            
            return template_range == student_range
        except Exception:
            return False
    
    def process_batch_files(self, template_path, student_files_dir):
        """
        批量处理学生文件
        """
        try:
            # 1. 提取模板数据
            template_data = self.extract_excel_data(template_path)
            
            # 确定要比较的工作表名称
            sheet_names = list(template_data.keys())
            if not sheet_names:
                sheet_names = ["Sheet1"]
            sheet_name = sheet_names[0]  # 使用第一个工作表
            
            # 2. 批量处理考生文件
            all_results = []
            
            for filename in os.listdir(student_files_dir):
                if filename.endswith('.xlsx') and not filename.startswith('~$'):
                    student_file_path = os.path.join(student_files_dir, filename)
                    
                    try:
                        # 2.1 提取考生文件数据
                        student_data = self.extract_excel_data(student_file_path)
                        
                        # 2.2 各模块对比
                        comparisons = {
                            "data_entry": self.compare_data_entry(template_data, student_data, sheet_name),
                            "formulas": self.compare_formulas(template_data, student_data, sheet_name),
                            "formats": self.compare_formats(template_data, student_data, sheet_name),
                            "data_processing": self.compare_data_processing(template_data, student_data, sheet_name),
                            "charts": self.compare_charts(template_data, student_data, sheet_name),
                            "pivot_tables": self.compare_pivot_tables(template_data, student_data, sheet_name)
                        }
                        
                        # 2.3 计算得分
                        scores = self.calculate_score(comparisons)
                        
                        # 2.4 收集结果（含错误详情）
                        all_results.append({
                            "filename": filename,
                            "scores": scores,
                            "errors": {k: v["errors"] for k, v in comparisons.items()}
                        })
                    except Exception as e:
                        # 处理单个文件出错不影响其他文件
                        all_results.append({
                            "filename": filename,
                            "scores": {"total": 0},
                            "errors": {"processing_error": [f"处理文件时出错: {str(e)}"]}
                        })
            
            return all_results
        except Exception as e:
            raise Exception(f"批量处理文件时出错: {str(e)}")
    
    def _extract_filter_info(self, sheet):
        """
        提取筛选信息
        """
        filter_info = {}
        
        try:
            # 检查是否有自动筛选
            if sheet.auto_filter:
                filter_info = {
                    "range": str(sheet.auto_filter.ref) if hasattr(sheet.auto_filter, 'ref') else None,
                    "filters": {}
                }
                
                # 提取各列的筛选条件
                if hasattr(sheet.auto_filter, 'filterColumn'):
                    for filter_column in sheet.auto_filter.filterColumn:
                        col_id = filter_column.colId
                        filters = []
                        
                        # 提取筛选条件
                        if hasattr(filter_column, 'filters'):
                            for filter_item in filter_column.filters.filter:
                                filters.append({
                                    "val": filter_item.val if hasattr(filter_item, 'val') else None
                                })
                        
                        # 提取自定义筛选条件
                        if hasattr(filter_column, 'customFilters'):
                            for custom_filter in filter_column.customFilters.customFilter:
                                filters.append({
                                    "operator": custom_filter.operator if hasattr(custom_filter, 'operator') else None,
                                    "val": custom_filter.val if hasattr(custom_filter, 'val') else None
                                })
                        
                        filter_info["filters"][col_id] = filters
            
            return filter_info
            
        except Exception as e:
            # 忽略筛选信息提取错误
            return {}
    
    def _extract_sort_info(self, sheet):
        """
        提取排序信息
        """
        sort_info = {}
        
        try:
            # 检查是否有排序信息
            if hasattr(sheet, 'sort_state') and sheet.sort_state:
                sort_info = {
                    "ref": str(sheet.sort_state.ref) if hasattr(sheet.sort_state, 'ref') else None,
                    "sort_conditions": []
                }
                
                # 提取排序条件
                if hasattr(sheet.sort_state, 'sortCondition'):
                    for sort_condition in sheet.sort_state.sortCondition:
                        condition = {
                            "ref": str(sort_condition.ref) if hasattr(sort_condition, 'ref') else None,
                            "descending": sort_condition.descending if hasattr(sort_condition, 'descending') else False
                        }
                        sort_info["sort_conditions"].append(condition)
            
            return sort_info
            
        except Exception as e:
            # 忽略排序信息提取错误
            return {}
