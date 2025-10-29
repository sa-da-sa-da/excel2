import os
import uuid
from flask import request, jsonify, current_app, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime, date
from .. import db
from ..models.user import User
from ..models.template import Template
from ..models.student_file import StudentFile
from ..models.report import Report
from ..models.assignment import Assignment
from ..models.submission import Submission
from ..models.scoring_point import ScoringPoint, ScoringItem, ScoringItemPoint
from ..services.excel_processor import ExcelProcessor
from . import api_bp

# 管理员权限验证装饰器
def admin_required(f):
    def decorator(*args, **kwargs):
        try:
            current_user_id = get_jwt_identity()
            print(f"当前用户ID: {current_user_id}, 类型: {type(current_user_id)}")
            
            # 确保current_user_id是整数类型
            if isinstance(current_user_id, str):
                current_user_id = int(current_user_id)
            
            user = User.query.get(current_user_id)
            print(f"查询到的用户: {user}")
            
            if not user:
                print("用户不存在")
                return jsonify({'message': '用户不存在'}), 404
            
            if user.role != 'admin':
                print(f"用户角色不是管理员: {user.role}")
                return jsonify({'message': '需要管理员权限'}), 403
                
            print("权限验证通过")
            return f(*args, **kwargs)
        except Exception as e:
            print(f"权限验证异常: {e}")
            return jsonify({'message': f'权限验证失败: {str(e)}'}), 403
    decorator.__name__ = f.__name__
    return decorator

# 用户管理接口
@api_bp.route('/admin/users', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_users():
    users = User.query.all()
    return jsonify([user.to_dict() for user in users]), 200

@api_bp.route('/admin/users', methods=['POST'])
@jwt_required()
@admin_required
def admin_create_user():
    data = request.get_json()
    
    # 验证输入
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({'message': '账号和密码不能为空'}), 400
    
    # 检查账号是否已存在
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': '账号已存在'}), 400
    
    # 创建用户
    user = User(
        username=data['username'],
        nickname=data.get('nickname'),
        role=data.get('role', 'student'),
        school=data.get('school'),
        grade=data.get('grade'),
        class_name=data.get('class_name'),
        school_type=data.get('school_type')
    )
    user.set_password(data['password'])
    
    db.session.add(user)
    db.session.commit()
    
    return jsonify(user.to_dict()), 201

# 批量上传用户接口
@api_bp.route('/admin/users/bulk-upload', methods=['POST'])
@jwt_required()
@admin_required
def admin_bulk_upload_users():
    try:
        # 检查是否有文件上传
        if 'file' not in request.files:
            return jsonify({'message': '没有文件'}), 400
        
        file = request.files['file']
        if file.filename == '' or file.filename is None:
            return jsonify({'message': '没有选择文件'}), 400
        
        # 检查文件类型
        if not file.filename.endswith(('.xlsx', '.xls')):
            return jsonify({'message': '只支持xlsx或xls文件'}), 400
        
        # 读取Excel文件
        import pandas as pd
        from io import BytesIO
        
        # 将文件内容读取到内存中
        file_content = file.read()
        df = pd.read_excel(BytesIO(file_content))
        
        # 验证必要的列
        required_columns = ['username', 'password']
        for col in required_columns:
            if col not in df.columns:
                return jsonify({'message': f'缺少必要的列: {col}'}), 400
        
        # 处理每一行数据
        success_count = 0
        failed_count = 0
        errors = []
        
        # 使用enumerate获取行号
        for row_index, (index, row) in enumerate(df.iterrows(), start=1):
            try:
                # 行号从2开始（第一行是标题）
                row_number = row_index + 1
                
                # 确保用户名和密码是字符串类型
                username = str(row['username']) if row['username'] is not None else ''
                password = str(row['password']) if row['password'] is not None else ''
                
                # 检查账号是否已存在
                if User.query.filter_by(username=username).first():
                    failed_count += 1
                    errors.append({
                        'row': row_number,
                        'message': f"账号 {username} 已存在"
                    })
                    continue
                
                # 创建用户
                user = User(
                    username=username,
                    nickname=str(row.get('nickname', '')) if row.get('nickname') is not None else '',
                    role=str(row.get('role', 'student')) if row.get('role') is not None else 'student',
                    password_hash='',  # 初始化为空
                    school=str(row.get('school', '')) if row.get('school') is not None else '',
                    grade=str(row.get('grade', '')) if row.get('grade') is not None else '',
                    class_name=str(row.get('class_name', '')) if row.get('class_name') is not None else '',
                    school_type=str(row.get('school_type', '')) if row.get('school_type') is not None else ''
                )
                user.set_password(password)
                
                db.session.add(user)
                success_count += 1
            except Exception as e:
                row_number = row_index + 1
                failed_count += 1
                errors.append({
                    'row': row_number,
                    'message': str(e)
                })
        
        # 提交所有更改
        db.session.commit()
        
        return jsonify({
            'success': success_count,
            'failed': failed_count,
            'errors': errors
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'批量上传失败: {str(e)}'}), 500

# 下载用户导入模板
@api_bp.route('/admin/users/template', methods=['GET'])
@jwt_required()
@admin_required
def admin_download_user_template():
    try:
        import pandas as pd
        from io import BytesIO
        
        # 创建模板数据（只包含标题行）
        template_data = {
            'username': [''],  # 用户名
            'password': [''],  # 密码
            'nickname': [''],  # 昵称
            'role': ['student'],  # 角色（默认学生）
            'school': [''],  # 学校
            'grade': [''],  # 年级
            'class_name': [''],  # 班级
            'school_type': ['']  # 学校类型
        }
        
        df = pd.DataFrame(template_data)
        
        # 将DataFrame写入内存中的Excel文件
        output = BytesIO()
        df.to_excel(output, index=False, sheet_name='用户导入模板')
        output.seek(0)
        
        # 创建响应
        from flask import Response
        response = Response(
            output.getvalue(),
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            headers={'Content-Disposition': 'attachment; filename=user_template.xlsx'}
        )
        return response
        
    except Exception as e:
        print(f"Error in admin_download_user_template: {str(e)}")  # 添加错误日志
        import traceback
        traceback.print_exc()  # 打印详细的错误堆栈
        return jsonify({'message': f'模板下载失败: {str(e)}'}), 500

@api_bp.route('/admin/users/<int:user_id>', methods=['PUT'])
@jwt_required()
@admin_required
def admin_update_user(user_id):
    user = User.query.get_or_404(user_id)
    data = request.get_json()
    
    # 更新用户信息
    if 'username' in data:
        # 检查账号是否已存在（排除自己）
        existing_user = User.query.filter_by(username=data['username']).first()
        if existing_user and existing_user.id != user_id:
            return jsonify({'message': '账号已存在'}), 400
        user.username = data['username']
    
    if 'nickname' in data:
        user.nickname = data['nickname']
    
    if 'role' in data:
        user.role = data['role']
    
    if 'password' in data:
        user.set_password(data['password'])
    
    if 'school' in data:
        user.school = data['school']
    
    if 'grade' in data:
        user.grade = data['grade']
    
    if 'class_name' in data:
        user.class_name = data['class_name']
    
    if 'school_type' in data:
        user.school_type = data['school_type']
    
    db.session.commit()
    return jsonify(user.to_dict()), 200

@api_bp.route('/admin/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def admin_delete_user(user_id):
    user = User.query.get_or_404(user_id)
    
    # 不能删除自己
    current_user_id = get_jwt_identity()
    if isinstance(current_user_id, str):
        current_user_id = int(current_user_id)
    if user_id == current_user_id:
        return jsonify({'message': '不能删除自己'}), 400
    
    db.session.delete(user)
    db.session.commit()
    return jsonify({'message': '用户删除成功'}), 200

# 管理员统计接口
@api_bp.route('/admin/stats', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_stats():
    try:
        # 获取用户总数
        user_count = User.query.count()
        
        # 获取模板数量
        template_count = Template.query.filter_by(file_type='template').count()
        
        # 获取报告总数
        report_count = Report.query.count()
        
        # 获取今日报告数
        today = date.today()
        today_report_count = Report.query.filter(
            db.func.date(Report.generated_at) == today
        ).count()
        
        # 获取任务数量
        assignment_count = Assignment.query.count()
        
        # 获取学生文件数量
        student_file_count = StudentFile.query.count()
        
        return jsonify({
            'users': user_count,
            'templates': template_count,
            'reports': report_count,
            'today_reports': today_report_count,
            'assignments': assignment_count,
            'student_files': student_file_count
        }), 200
    except Exception as e:
        return jsonify({'message': f'获取统计数据失败: {str(e)}'}), 500

# 文件管理接口（模板文件和任务文件作为一条记录）
@api_bp.route('/admin/files', methods=['POST'])
@jwt_required()
@admin_required
def admin_upload_files():
    # 处理文件上传
    template_file = request.files.get('template_file')
    task_file = request.files.get('task_file')
    
    if not template_file:
        return jsonify({'message': '没有模板文件'}), 400
    
    if template_file.filename == '' or template_file.filename is None:
        return jsonify({'message': '没有选择模板文件'}), 400
    
    if not task_file:
        return jsonify({'message': '没有任务文件'}), 400
    
    if task_file.filename == '' or task_file.filename is None:
        return jsonify({'message': '没有选择任务文件'}), 400
    
    # 获取描述
    description = request.form.get('description', '')
    
    # 获取原始文件名
    template_original_filename = template_file.filename if template_file.filename is not None else 'template.xlsx'
    task_original_filename = task_file.filename if task_file.filename is not None else 'task.xlsx'
    
    # 生成系统唯一的文件名
    template_unique_filename = f"{uuid.uuid4()}_{template_original_filename}"
    task_unique_filename = f"{uuid.uuid4()}_{task_original_filename}"
    
    # 初始化文件路径变量
    template_file_path = None
    task_file_path = None
    
    try:
        # 保存模板文件
        template_dir = current_app.config['TEMPLATE_FOLDER']
        os.makedirs(template_dir, exist_ok=True)
        
        template_file_path = os.path.join(template_dir, template_unique_filename)
        template_file.save(template_file_path)
        
        # 保存任务文件
        task_file_path = os.path.join(template_dir, task_unique_filename)
        task_file.save(task_file_path)
        
        # 创建模板文件记录
        template_record = Template(
            original_filename=template_original_filename,
            unique_filename=template_unique_filename,
            file_path=template_file_path,
            description=description,
            file_type='template'
        )
        
        db.session.add(template_record)
        db.session.flush()  # 获取模板文件ID但不提交
        
        # 创建任务文件记录
        task_record = Template(
            original_filename=task_original_filename,
            unique_filename=task_unique_filename,
            file_path=task_file_path,
            description=description,
            file_type='task_file'
        )
        
        db.session.add(task_record)
        db.session.flush()  # 获取任务文件ID但不提交
        
        # 关联模板文件和任务文件
        template_record.task_file_id = task_record.id
        
        db.session.commit()
        
        return jsonify(template_record.to_dict()), 201
        
    except Exception as e:
        db.session.rollback()
        # 删除已保存的文件
        if template_file_path and os.path.exists(template_file_path):
            os.remove(template_file_path)
        if task_file_path and os.path.exists(task_file_path):
            os.remove(task_file_path)
        return jsonify({'message': f'文件上传失败: {str(e)}'}), 500

@api_bp.route('/admin/files', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_files():
    # 只获取模板文件（包含关联的任务文件）
    templates = Template.query.filter_by(file_type='template').all()
    return jsonify([template.to_dict() for template in templates]), 200

@api_bp.route('/admin/files/<int:file_id>', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_file(file_id):
    # 获取单个模板文件（包含关联的任务文件）
    template = Template.query.get_or_404(file_id)
    return jsonify(template.to_dict()), 200

@api_bp.route('/admin/files/<int:file_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def admin_delete_file(file_id):
    template = Template.query.get_or_404(file_id)
    
    # 删除关联的任务文件
    if template.task_file:
        task_file = template.task_file
        if os.path.exists(task_file.file_path):
            os.remove(task_file.file_path)
        db.session.delete(task_file)
    
    # 删除模板文件
    if os.path.exists(template.file_path):
        os.remove(template.file_path)
    db.session.delete(template)
    
    db.session.commit()
    return jsonify({'message': '文件删除成功'}), 200

# 评分点管理接口（在文件管理中设置评分点）
@api_bp.route('/admin/files/<int:file_id>/scoring-points', methods=['POST'])
@jwt_required()
@admin_required
def admin_create_scoring_point(file_id):
    template = Template.query.get_or_404(file_id)
    data = request.get_json()
    
    # 验证输入
    if not data or not data.get('name') or data.get('points') is None:
        return jsonify({'message': '评分点名称和分值不能为空'}), 400
    
    # 创建评分点
    scoring_point = ScoringPoint(
        template_id=file_id,
        name=data['name'],
        description=data.get('description', ''),
        points=data['points'],
        category=data.get('category', ''),
        criteria=data.get('criteria', ''),
        is_auto=data.get('is_auto', False),
        auto_criteria=data.get('auto_criteria'),
        cell_address=data.get('cell_address', ''),
        difference_type=data.get('difference_type', ''),
        question_content=data.get('question_content', ''),
        answer_content=data.get('answer_content', ''),
        order_index=data.get('order_index', 0)
    )
    
    db.session.add(scoring_point)
    db.session.commit()
    
    return jsonify(scoring_point.to_dict()), 201

@api_bp.route('/admin/files/<int:file_id>/scoring-points', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_scoring_points(file_id):
    # 获取分页参数
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)  # 默认每页50条
    # 获取筛选参数
    cell_address = request.args.get('cell_address')
    difference_type = request.args.get('difference_type')
    is_auto = request.args.get('is_auto')
    
    # 构建查询
    query = ScoringPoint.query.filter_by(template_id=file_id)
    
    # 应用筛选条件
    if cell_address:
        query = query.filter(ScoringPoint.cell_address.contains(cell_address))
    
    if difference_type:
        query = query.filter_by(difference_type=difference_type)
    
    if is_auto is not None:
        is_auto_bool = is_auto.lower() in ['true', '1', 'yes']
        query = query.filter_by(is_auto=is_auto_bool)
    
    # 应用分页
    scoring_points = query.order_by(ScoringPoint.order_index).paginate(
        page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'data': [sp.to_dict() for sp in scoring_points.items],
        'total': scoring_points.total,
        'pages': scoring_points.pages,
        'current_page': page,
        'per_page': per_page
    }), 200

@api_bp.route('/admin/scoring-points/<int:scoring_point_id>', methods=['PUT'])
@jwt_required()
@admin_required
def admin_update_scoring_point(scoring_point_id):
    scoring_point = ScoringPoint.query.get_or_404(scoring_point_id)
    data = request.get_json()
    
    # 更新评分点信息
    if 'name' in data:
        scoring_point.name = data['name']
    
    if 'description' in data:
        scoring_point.description = data['description']
    
    if 'points' in data:
        scoring_point.points = data['points']
    
    if 'category' in data:
        scoring_point.category = data['category']
    
    if 'criteria' in data:
        scoring_point.criteria = data['criteria']
    
    if 'order_index' in data:
        scoring_point.order_index = data['order_index']
    
    if 'is_active' in data:
        scoring_point.is_active = data['is_active']
    
    if 'is_auto' in data:
        scoring_point.is_auto = data['is_auto']
    
    if 'auto_criteria' in data:
        scoring_point.auto_criteria = data['auto_criteria']
    
    if 'cell_address' in data:
        scoring_point.cell_address = data['cell_address']
    
    if 'difference_type' in data:
        scoring_point.difference_type = data['difference_type']
    
    if 'question_content' in data:
        scoring_point.question_content = data['question_content']
    
    if 'answer_content' in data:
        scoring_point.answer_content = data['answer_content']
    
    db.session.commit()
    return jsonify(scoring_point.to_dict()), 200

@api_bp.route('/admin/files/<int:file_id>/scoring-points/batch-update', methods=['PUT'])
@jwt_required()
@admin_required
def admin_batch_update_scoring_points(file_id):
    data = request.get_json()
    
    # 验证输入
    if not data or not data.get('scoring_points'):
        return jsonify({'message': '评分点数据不能为空'}), 400
    
    scoring_points_data = data['scoring_points']
    
    try:
        for sp_data in scoring_points_data:
            scoring_point_id = sp_data.get('id')
            if not scoring_point_id:
                continue
                
            scoring_point = ScoringPoint.query.get(scoring_point_id)
            if not scoring_point:
                continue
                
            # 更新评分点信息
            if 'name' in sp_data:
                scoring_point.name = sp_data['name']
            
            if 'description' in sp_data:
                scoring_point.description = sp_data['description']
            
            if 'points' in sp_data:
                scoring_point.points = sp_data['points']
            
            if 'category' in sp_data:
                scoring_point.category = sp_data['category']
            
            if 'criteria' in sp_data:
                scoring_point.criteria = sp_data['criteria']
            
            if 'order_index' in sp_data:
                scoring_point.order_index = sp_data['order_index']
            
            if 'is_active' in sp_data:
                scoring_point.is_active = sp_data['is_active']
            
            if 'is_auto' in sp_data:
                scoring_point.is_auto = sp_data['is_auto']
            
            if 'auto_criteria' in sp_data:
                scoring_point.auto_criteria = sp_data['auto_criteria']
            
            if 'cell_address' in sp_data:
                scoring_point.cell_address = sp_data['cell_address']
            
            if 'difference_type' in sp_data:
                scoring_point.difference_type = sp_data['difference_type']
            
            if 'question_content' in sp_data:
                scoring_point.question_content = sp_data['question_content']
            
            if 'answer_content' in sp_data:
                scoring_point.answer_content = sp_data['answer_content']
        
        db.session.commit()
        
        return jsonify({'message': '批量更新评分点成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'批量更新评分点失败: {str(e)}'}), 500

# 得分项管理接口
@api_bp.route('/admin/files/<int:file_id>/scoring-items', methods=['POST'])
@jwt_required()
@admin_required
def admin_create_scoring_item(file_id):
    template = Template.query.get_or_404(file_id)
    data = request.get_json()
    
    # 验证输入
    if not data or not data.get('name') or data.get('total_points') is None:
        return jsonify({'message': '得分项名称和总分不能为空'}), 400
    
    # 创建得分项
    scoring_item = ScoringItem(
        template_id=file_id,
        name=data['name'],
        description=data.get('description', ''),
        total_points=data['total_points'],
        order_index=data.get('order_index', 0)
    )
    
    db.session.add(scoring_item)
    db.session.flush()  # 获取ID但不提交
    
    # 处理包含的评分点
    if 'scoring_points' in data:
        scoring_points_data = data['scoring_points']
        for i, sp_data in enumerate(scoring_points_data):
            scoring_item_point = ScoringItemPoint(
                scoring_item_id=scoring_item.id,
                scoring_point_id=sp_data['scoring_point_id'],
                points=sp_data['points'],
                order_index=i
            )
            db.session.add(scoring_item_point)
    
    db.session.commit()
    
    return jsonify(scoring_item.to_dict()), 201

@api_bp.route('/admin/files/<int:file_id>/scoring-items', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_scoring_items(file_id):
    scoring_items = ScoringItem.query.filter_by(template_id=file_id).order_by(ScoringItem.order_index).all()
    result = []
    for item in scoring_items:
        item_dict = item.to_dict()
        # 获取包含的评分点
        item_points = ScoringItemPoint.query.filter_by(scoring_item_id=item.id).order_by(ScoringItemPoint.order_index).all()
        item_dict['scoring_points'] = [ip.to_dict() for ip in item_points]
        result.append(item_dict)
    return jsonify(result), 200

@api_bp.route('/admin/scoring-items/<int:scoring_item_id>', methods=['PUT'])
@jwt_required()
@admin_required
def admin_update_scoring_item(scoring_item_id):
    scoring_item = ScoringItem.query.get_or_404(scoring_item_id)
    data = request.get_json()
    
    # 更新得分项信息
    if 'name' in data:
        scoring_item.name = data['name']
    
    if 'description' in data:
        scoring_item.description = data['description']
    
    if 'total_points' in data:
        scoring_item.total_points = data['total_points']
    
    if 'order_index' in data:
        scoring_item.order_index = data['order_index']
    
    if 'is_active' in data:
        scoring_item.is_active = data['is_active']
    
    # 处理包含的评分点（如果提供）
    if 'scoring_points' in data:
        # 删除现有的关联
        ScoringItemPoint.query.filter_by(scoring_item_id=scoring_item_id).delete()
        
        # 添加新的关联
        scoring_points_data = data['scoring_points']
        for i, sp_data in enumerate(scoring_points_data):
            scoring_item_point = ScoringItemPoint(
                scoring_item_id=scoring_item.id,
                scoring_point_id=sp_data['scoring_point_id'],
                points=sp_data['points'],
                order_index=i
            )
            db.session.add(scoring_item_point)
    
    db.session.commit()
    return jsonify(scoring_item.to_dict()), 200

@api_bp.route('/admin/scoring-items/<int:scoring_item_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def admin_delete_scoring_item(scoring_item_id):
    scoring_item = ScoringItem.query.get_or_404(scoring_item_id)
    
    # 删除关联的评分点
    ScoringItemPoint.query.filter_by(scoring_item_id=scoring_item_id).delete()
    
    db.session.delete(scoring_item)
    db.session.commit()
    
    return jsonify({'message': '得分项删除成功'}), 200

# 任务管理接口（专注于任务发布）
@api_bp.route('/admin/assignments', methods=['POST'])
@jwt_required()
@admin_required
def admin_create_assignment():
    data = request.get_json()
    
    # 验证输入
    if not data or not data.get('title') or not data.get('file_id'):
        return jsonify({'message': '任务标题和文件不能为空'}), 400
    
    # 检查文件是否存在
    template = Template.query.get(data['file_id'])
    if not template:
        return jsonify({'message': '文件不存在'}), 400
    
    # 获取当前用户ID
    current_user_id = get_jwt_identity()
    if isinstance(current_user_id, str):
        current_user_id = int(current_user_id)
    
    # 处理截止时间
    deadline = None
    if data.get('deadline'):
        try:
            # 将字符串转换为datetime对象
            deadline = datetime.strptime(data['deadline'], '%Y-%m-%d %H:%M:%S')
        except ValueError:
            # 如果格式不正确，可以设置为None或返回错误
            deadline = None
    
    # 处理发布目标
    target_type = data.get('target_type', 'all')  # all, school, grade, class, student
    target_id = data.get('target_id')
    
    # 创建任务
    assignment = Assignment(
        title=data['title'],
        description=data.get('description', ''),
        template_id=data['file_id'],
        created_by=current_user_id,
        deadline=deadline,
        target_type=target_type,
        target_id=target_id
    )
    
    db.session.add(assignment)
    db.session.commit()
    
    return jsonify(assignment.to_dict()), 201

@api_bp.route('/admin/assignments', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_assignments():
    assignments = Assignment.query.all()
    return jsonify([assignment.to_dict() for assignment in assignments]), 200

@api_bp.route('/admin/assignments/<int:assignment_id>', methods=['PUT'])
@jwt_required()
@admin_required
def admin_update_assignment(assignment_id):
    assignment = Assignment.query.get_or_404(assignment_id)
    data = request.get_json()
    
    # 更新任务信息
    if 'title' in data:
        assignment.title = data['title']
    
    if 'description' in data:
        assignment.description = data['description']
    
    if 'file_id' in data:
        # 检查文件是否存在
        template = Template.query.get(data['file_id'])
        if not template:
            return jsonify({'message': '文件不存在'}), 400
        assignment.template_id = data['file_id']
    
    if 'deadline' in data:
        try:
            # 将字符串转换为datetime对象
            assignment.deadline = datetime.strptime(data['deadline'], '%Y-%m-%d %H:%M:%S')
        except ValueError:
            # 如果格式不正确，设置为None
            assignment.deadline = None
    
    if 'target_type' in data:
        assignment.target_type = data['target_type']
    
    if 'target_id' in data:
        assignment.target_id = data['target_id']
    
    db.session.commit()
    return jsonify(assignment.to_dict()), 200

@api_bp.route('/admin/assignments/<int:assignment_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def admin_delete_assignment(assignment_id):
    assignment = Assignment.query.get_or_404(assignment_id)
    
    db.session.delete(assignment)
    db.session.commit()
    
    return jsonify({'message': '任务删除成功'}), 200

# 教师端重新处理文件接口
@api_bp.route('/admin/reprocess/<int:file_id>', methods=['POST'])
@jwt_required()
@admin_required
def admin_reprocess_file(file_id):
    try:
        # 获取学生文件
        student_file = StudentFile.query.get_or_404(file_id)
        
        # 查找相关的提交和报告
        submission = Submission.query.filter_by(file_id=file_id).first()
        if not submission:
            return jsonify({'message': '未找到相关提交记录'}), 404
            
        assignment = Assignment.query.get(submission.assignment_id)
        if not assignment:
            return jsonify({'message': '未找到相关任务'}), 404
            
        # 删除旧的报告
        old_report = Report.query.filter_by(file_id=file_id).first()
        if old_report:
            db.session.delete(old_report)
        
        # 使用Excel处理器重新处理文件
        processor = ExcelProcessor()
        # 检查是否有组合得分项，如果有则使用基于评分点的处理方法
        scoring_items = ScoringItem.query.filter_by(template_id=assignment.template_id, is_active=True).all()
        if scoring_items:
            # 使用基于评分点的处理方法
            result = processor.process_single_file_with_scoring_points(
                assignment.template.file_path, 
                student_file.file_path,
                assignment.template_id
            )
        else:
            # 使用传统的处理方法
            result = processor.process_single_file(
                assignment.template.file_path, 
                student_file.file_path
            )
        
        # 创建新的报告记录
        new_report = Report(
            user_id=student_file.user_id,
            template_id=assignment.template_id,
            file_id=student_file.id,
            assignment_id=assignment.id,  # 关联任务
            score_details=result,
            total_score=result["scores"]["total"] if "total" in result["scores"] else result["scores"]["total_score"],
            report_path=f"/reports/report_{student_file.id}.xlsx"  # 简化处理，实际应生成报告文件
        )
        
        db.session.add(new_report)
        db.session.commit()
        
        return jsonify({
            'message': '文件重新处理完成',
            'report': new_report.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'文件重新处理失败: {str(e)}'}), 500

# 报告管理接口
@api_bp.route('/admin/reports', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_all_reports():
    reports = Report.query.all()
    return jsonify([report.to_dict() for report in reports]), 200

@api_bp.route('/admin/reports/<int:report_id>', methods=['GET'])
@jwt_required()
@admin_required
def admin_get_report(report_id):
    report = Report.query.get_or_404(report_id)
    return jsonify(report.to_dict()), 200

@api_bp.route('/admin/reports/<int:report_id>', methods=['DELETE'])
@jwt_required()
@admin_required
def admin_delete_report(report_id):
    try:
        # 获取报告
        report = Report.query.get_or_404(report_id)
        
        # 获取相关的学生文件和提交记录
        student_file = report.student_file
        submission = Submission.query.filter_by(file_id=student_file.id).first()
        
        # 删除文件（如果存在）
        if student_file and os.path.exists(student_file.file_path):
            os.remove(student_file.file_path)
        
        # 删除提交记录
        if submission:
            db.session.delete(submission)
        
        # 删除报告
        db.session.delete(report)
        
        # 删除学生文件记录
        if student_file:
            db.session.delete(student_file)
        
        # 提交所有更改
        db.session.commit()
        
        return jsonify({'message': '报告及相关数据删除成功'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'删除失败: {str(e)}'}), 500

@api_bp.route('/admin/reports/batch-delete', methods=['POST'])
@jwt_required()
@admin_required
def admin_batch_delete_reports():
    try:
        data = request.get_json()
        report_ids = data.get('report_ids', [])
        
        if not report_ids:
            return jsonify({'message': '未提供报告ID'}), 400
        
        deleted_count = 0
        for report_id in report_ids:
            # 获取报告
            report = Report.query.get(report_id)
            if not report:
                continue
                
            # 获取相关的学生文件和提交记录
            student_file = report.student_file
            submission = Submission.query.filter_by(file_id=student_file.id).first()
            
            # 删除文件（如果存在）
            if student_file and os.path.exists(student_file.file_path):
                os.remove(student_file.file_path)
            
            # 删除提交记录
            if submission:
                db.session.delete(submission)
            
            # 删除报告
            db.session.delete(report)
            
            # 删除学生文件记录
            if student_file:
                db.session.delete(student_file)
            
            deleted_count += 1
        
        # 提交所有更改
        db.session.commit()
        
        return jsonify({'message': f'成功删除 {deleted_count} 个报告及相关数据'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'批量删除失败: {str(e)}'}), 500

# 文件下载接口
@api_bp.route('/admin/download/file/<int:file_id>', methods=['GET'])
@jwt_required()
@admin_required
def admin_download_file(file_id):
    try:
        template = Template.query.get_or_404(file_id)
        
        # 检查文件是否存在
        if not os.path.exists(template.file_path):
            return jsonify({'message': '文件不存在'}), 404
        
        # 生成下载文件名
        download_filename = template.original_filename
        
        # 发送文件
        return send_file(
            template.file_path,
            as_attachment=True,
            download_name=download_filename
        )
        
    except Exception as e:
        return jsonify({'message': f'下载文件失败: {str(e)}'}), 500

@api_bp.route('/admin/download/student-file/<int:student_file_id>', methods=['GET'])
@jwt_required()
@admin_required
def admin_download_student_file(student_file_id):
    try:
        student_file = StudentFile.query.get_or_404(student_file_id)
        
        # 检查文件是否存在
        if not os.path.exists(student_file.file_path):
            return jsonify({'message': '文件不存在'}), 404
        
        # 获取学生和任务信息
        user = User.query.get(student_file.user_id)
        submission = Submission.query.filter_by(file_id=student_file_id).first()
        assignment = Assignment.query.get(submission.assignment_id) if submission else None
        
        # 生成下载文件名：班级名_用户名_任务名
        class_name = user.class_name if user.class_name else 'unknown'
        username = user.username if user.username else 'unknown'
        assignment_title = assignment.title if assignment else 'submission'
        download_filename = f"{class_name}_{username}_{assignment_title}.{student_file.original_filename.split('.')[-1]}"
        
        # 发送文件
        return send_file(
            student_file.file_path,
            as_attachment=True,
            download_name=download_filename
        )
        
    except Exception as e:
        return jsonify({'message': f'下载文件失败: {str(e)}'}), 500

# 批量处理接口
@api_bp.route('/admin/process/batch', methods=['POST'])
@jwt_required()
@admin_required
def admin_batch_process():
    # 这里应该实现批量处理逻辑
    # 由于这是一个示例，我们返回模拟数据
    return jsonify({
        'message': '批量处理任务已启动',
        'task_id': 'batch_12345'
    }), 202

# 批量操作接口
@api_bp.route('/admin/files/<int:file_id>/scoring-points/batch-operations', methods=['POST'])
@jwt_required()
@admin_required
def admin_batch_operations_scoring_points(file_id):
    data = request.get_json()
    
    # 验证输入
    if not data or not data.get('operation'):
        return jsonify({'message': '操作类型不能为空'}), 400
    
    operation = data['operation']
    scoring_point_ids = data.get('scoring_point_ids', [])
    
    try:
        if operation == 'set_points':
            # 批量设置分值
            points = data.get('points', 0)
            ScoringPoint.query.filter(
                ScoringPoint.id.in_(scoring_point_ids),
                ScoringPoint.template_id == file_id
            ).update(
                {ScoringPoint.points: points},
                synchronize_session=False
            )
        elif operation == 'set_active':
            # 批量设置启用状态
            is_active = data.get('is_active', True)
            ScoringPoint.query.filter(
                ScoringPoint.id.in_(scoring_point_ids),
                ScoringPoint.template_id == file_id
            ).update(
                {ScoringPoint.is_active: is_active},
                synchronize_session=False
            )
        elif operation == 'delete':
            # 批量删除
            ScoringPoint.query.filter(
                ScoringPoint.id.in_(scoring_point_ids),
                ScoringPoint.template_id == file_id
            ).delete(synchronize_session=False)
        
        db.session.commit()
        
        return jsonify({'message': f'批量操作完成: {operation}'}), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'批量操作失败: {str(e)}'}), 500

# 差异点筛选接口
@api_bp.route('/admin/files/<int:file_id>/scoring-points/filter', methods=['GET'])
@jwt_required()
@admin_required
def admin_filter_scoring_points(file_id):
    # 获取筛选参数
    difference_type = request.args.get('difference_type')
    sheet_name = request.args.get('sheet_name')
    cell_address = request.args.get('cell_address')
    
    # 构建查询
    query = ScoringPoint.query.filter_by(template_id=file_id)
    
    if difference_type:
        query = query.filter_by(difference_type=difference_type)
    
    if sheet_name:
        # 这里假设cell_address格式为"Sheet1!B11"
        query = query.filter(ScoringPoint.cell_address.like(f"{sheet_name}!%"))
    
    if cell_address:
        query = query.filter_by(cell_address=cell_address)
    
    scoring_points = query.order_by(ScoringPoint.order_index).all()
    return jsonify([sp.to_dict() for sp in scoring_points]), 200

# 自动识别差异点并生成评分点建议
@api_bp.route('/admin/files/<int:file_id>/auto-detect', methods=['POST'])
@jwt_required()
@admin_required
def admin_auto_detect_differences(file_id):
    try:
        # 获取模板文件
        template = Template.query.get_or_404(file_id)
        
        # 检查是否有关联的任务文件
        if not template.task_file:
            return jsonify({'message': '没有关联的任务文件'}), 400
        
        # 获取请求参数
        use_region_merge = request.args.get('use_region_merge', 'false').lower() in ['true', '1', 'yes']
        
        # 使用文件对比服务识别差异
        from ..services.file_comparator import FileComparator
        comparator = FileComparator()
        
        # 对比文件
        differences = comparator.compare_files(
            template.file_path,
            template.task_file.file_path
        )
        
        # 生成评分点建议
        if use_region_merge:
            # 使用区域合并方法生成评分点
            scoring_point_suggestions = comparator.auto_generate_scoring_points_with_region_merge(differences)
        else:
            # 使用原有方法生成评分点
            scoring_point_suggestions = comparator.auto_generate_scoring_points(differences)
        
        # 删除现有的自动评分点
        ScoringPoint.query.filter_by(template_id=file_id, is_auto=True).delete()
        
        # 创建新的自动评分点
        new_scoring_points = []
        for i, suggestion in enumerate(scoring_point_suggestions):
            scoring_point = ScoringPoint(
                template_id=file_id,
                name=suggestion['name'],
                description=suggestion['description'],
                points=suggestion['points'],
                is_auto=True,
                auto_criteria=suggestion.get('auto_criteria', {}),
                cell_address=suggestion.get('cell_address', ''),
                difference_type=suggestion.get('difference_type', ''),
                question_content=suggestion.get('question_content', ''),
                answer_content=suggestion.get('answer_content', ''),
                order_index=i
            )
            db.session.add(scoring_point)
            new_scoring_points.append(scoring_point)
        
        db.session.commit()
        
        return jsonify({
            'message': f'自动生成了{len(new_scoring_points)}个评分点',
            'scoring_points': [sp.to_dict() for sp in new_scoring_points]
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'自动识别失败: {str(e)}'}), 500
