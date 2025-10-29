import os
import uuid
from flask import request, jsonify, current_app, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from .. import db
from ..models.assignment import Assignment
from ..models.student_file import StudentFile
from ..models.submission import Submission
from ..models.report import Report
from ..models.user import User
from ..models.task_file import TaskFile
from ..models.template import Template
from ..models.scoring_point import ScoringItem
from ..services.excel_processor import ExcelProcessor
from . import api_bp

# 学生统计接口
@api_bp.route('/student/stats', methods=['GET'])
@jwt_required()
def get_student_stats():
    try:
        current_user_id = get_jwt_identity()
        if isinstance(current_user_id, str):
            current_user_id = int(current_user_id)
        
        # 获取学生上传的文件数量
        uploaded_count = StudentFile.query.filter_by(user_id=current_user_id).count()
        
        # 获取生成的报告数量
        report_count = Report.query.filter_by(user_id=current_user_id, is_hidden=False).count()
        
        # 计算平均分
        reports = Report.query.filter_by(user_id=current_user_id, is_hidden=False).all()
        if reports:
            total_score = sum(report.total_score for report in reports)
            average_score = round(total_score / len(reports), 1)
        else:
            average_score = 0
        
        # 获取任务完成数
        submission_count = Submission.query.filter_by(user_id=current_user_id).count()
        
        return jsonify({
            'uploaded': uploaded_count,
            'reports': report_count,
            'averageScore': average_score,
            'submissions': submission_count
        }), 200
    except Exception as e:
        return jsonify({'message': f'获取统计数据失败: {str(e)}'}), 500

@api_bp.route('/student/upload', methods=['POST'])
@jwt_required()
def student_upload_file():
    try:
        current_user_id = get_jwt_identity()
        if isinstance(current_user_id, str):
            current_user_id = int(current_user_id)
        
        # 检查是否有文件上传
        if 'file' not in request.files:
            return jsonify({'message': '没有文件'}), 400
        
        file = request.files['file']
        if file.filename == '' or file.filename is None:
            return jsonify({'message': '没有选择文件'}), 400
        
        assignment_id = request.form.get('assignment_id')
        if not assignment_id:
            return jsonify({'message': '缺少任务ID'}), 400
        
        # 获取任务信息
        assignment = Assignment.query.get_or_404(assignment_id)
        
        # 获取原始文件名
        original_filename = file.filename if file.filename is not None else 'student_file.xlsx'
        
        # 生成系统唯一的文件名
        unique_filename = f"{uuid.uuid4()}_{original_filename}"
        
        # 确保上传目录存在
        upload_dir = current_app.config['UPLOAD_FOLDER']
        os.makedirs(upload_dir, exist_ok=True)
        
        # 生成文件路径
        file_path = os.path.join(upload_dir, unique_filename)
        
        # 保存文件
        file.save(file_path)
        
        # 创建学生文件记录
        student_file = StudentFile(
            user_id=current_user_id,
            original_filename=original_filename,
            unique_filename=unique_filename,
            file_path=file_path
        )
        
        db.session.add(student_file)
        db.session.flush()  # 获取文件ID但不提交事务
        
        # 检查是否已存在该任务的提交记录
        existing_submission = Submission.query.filter_by(
            assignment_id=assignment_id,
            user_id=current_user_id
        ).first()
        
        if existing_submission:
            # 如果已存在，更新提交记录
            existing_submission.file_id = student_file.id
            existing_submission.status = 'pending'
            submission = existing_submission
        else:
            # 创建提交记录
            submission = Submission(
                assignment_id=assignment_id,
                user_id=current_user_id,
                file_id=student_file.id,
                status='pending'
            )
            db.session.add(submission)
        
        db.session.flush()  # 获取提交ID但不提交事务
        
        # 使用Excel处理器处理文件（基于评分点）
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
        
        # 检查是否已存在该提交的报告
        existing_report = Report.query.filter_by(file_id=student_file.id).first()
        
        if existing_report:
            # 如果已存在，更新报告记录
            existing_report.score_details = result
            existing_report.total_score = result["scores"]["total"] if "total" in result["scores"] else result["scores"]["total_score"]
            report = existing_report
        else:
            # 创建报告记录
            report = Report(
                user_id=current_user_id,
                template_id=assignment.template_id,
                file_id=student_file.id,
                assignment_id=assignment_id,  # 关联任务
                score_details=result,
                total_score=result["scores"]["total"] if "total" in result["scores"] else result["scores"]["total_score"],
                report_path=f"/reports/report_{student_file.id}.xlsx"  # 简化处理，实际应生成报告文件
            )
            db.session.add(report)
        
        # 更新提交状态
        submission.status = 'processed'
        
        # 提交所有更改
        db.session.commit()
        
        return jsonify({
            'message': '文件提交并处理完成',
            'submission': submission.to_dict(),
            'report': report.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'文件提交失败: {str(e)}'}), 500

@api_bp.route('/student/assignments', methods=['GET'])
@jwt_required()
def get_assignments():
    try:
        # 确保不尝试解析JSON数据
        if request.is_json and request.get_json(silent=True) is not None:
            # 如果有JSON数据，忽略它
            pass
            
        assignments = Assignment.query.all()
        return jsonify([assignment.to_dict() for assignment in assignments]), 200
    except Exception as e:
        return jsonify({'message': f'获取任务列表失败: {str(e)}'}), 500

@api_bp.route('/student/reports', methods=['GET'])
@jwt_required()
def get_student_reports():
    try:
        # 确保不尝试解析JSON数据
        if request.is_json and request.get_json(silent=True) is not None:
            # 如果有JSON数据，忽略它
            pass
            
        current_user_id = get_jwt_identity()
        if isinstance(current_user_id, str):
            current_user_id = int(current_user_id)
            
        # 只获取未隐藏的报告
        reports = Report.query.filter_by(user_id=current_user_id, is_hidden=False).all()
        return jsonify([report.to_dict() for report in reports]), 200
    except Exception as e:
        return jsonify({'message': f'获取报告失败: {str(e)}'}), 500

@api_bp.route('/student/reports/<int:report_id>', methods=['GET'])
@jwt_required()
def get_student_report(report_id):
    try:
        # 确保不尝试解析JSON数据
        if request.is_json and request.get_json(silent=True) is not None:
            # 如果有JSON数据，忽略它
            pass
            
        current_user_id = get_jwt_identity()
        if isinstance(current_user_id, str):
            current_user_id = int(current_user_id)
            
        # 只允许查看自己的未隐藏报告
        report = Report.query.filter_by(id=report_id, user_id=current_user_id, is_hidden=False).first_or_404()
        return jsonify(report.to_dict()), 200
    except Exception as e:
        return jsonify({'message': f'获取报告失败: {str(e)}'}), 500

@api_bp.route('/student/reports/<int:report_id>/hide', methods=['POST'])
@jwt_required()
def hide_student_report(report_id):
    try:
        current_user_id = get_jwt_identity()
        if isinstance(current_user_id, str):
            current_user_id = int(current_user_id)
            
        # 只允许隐藏自己的报告
        report = Report.query.filter_by(id=report_id, user_id=current_user_id).first_or_404()
        
        # 设置为隐藏
        report.is_hidden = True
        db.session.commit()
        
        return jsonify({'message': '报告已隐藏'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'message': f'隐藏报告失败: {str(e)}'}), 500

# 文件下载接口
@api_bp.route('/student/download/task-file/<int:task_file_id>', methods=['GET'])
@jwt_required()
def student_download_task_file(task_file_id):
    try:
        # 确保不尝试解析JSON数据
        if request.is_json and request.get_json(silent=True) is not None:
            # 如果有JSON数据，忽略它
            pass
            
        # 首先尝试从TaskFile表查找（兼容旧数据）
        task_file = TaskFile.query.get(task_file_id)
        
        # 如果找不到，尝试从Template表查找任务文件
        if not task_file:
            task_file = Template.query.filter_by(id=task_file_id, file_type='task_file').first()
        
        # 如果还是找不到，尝试从模板文件关联的任务文件中查找
        if not task_file:
            template = Template.query.filter_by(task_file_id=task_file_id).first()
            if template and template.task_file:
                task_file = template.task_file
        
        if not task_file:
            return jsonify({'message': '文件不存在'}), 404
        
        # 检查文件是否存在
        if not os.path.exists(task_file.file_path):
            return jsonify({'message': '文件不存在'}), 404
        
        # 获取当前用户信息用于文件命名
        current_user_id = get_jwt_identity()
        if isinstance(current_user_id, str):
            current_user_id = int(current_user_id)
        
        user = User.query.get(current_user_id)
        # 查找关联的任务
        assignment = Assignment.query.filter(
            (Assignment.task_file_id == task_file_id) | 
            (Assignment.template_id == task_file_id)
        ).first()
        
        # 生成下载文件名：用户名_任务名
        download_filename = f"{user.username}_{assignment.title if assignment else 'task'}.{task_file.original_filename.split('.')[-1]}"
        
        # 发送文件
        return send_file(
            task_file.file_path,
            as_attachment=True,
            download_name=download_filename
        )
        
    except Exception as e:
        return jsonify({'message': f'下载文件失败: {str(e)}'}), 500

@api_bp.route('/student/download/template/<int:template_id>', methods=['GET'])
@jwt_required()
def student_download_template(template_id):
    try:
        # 确保不尝试解析JSON数据
        if request.is_json and request.get_json(silent=True) is not None:
            # 如果有JSON数据，忽略它
            pass
            
        template = Template.query.get_or_404(template_id)
        
        # 检查文件是否存在
        if not os.path.exists(template.file_path):
            return jsonify({'message': '文件不存在'}), 404
        
        # 获取当前用户信息用于文件命名
        current_user_id = get_jwt_identity()
        if isinstance(current_user_id, str):
            current_user_id = int(current_user_id)
        
        user = User.query.get(current_user_id)
        
        # 生成下载文件名：用户名_模板名
        download_filename = f"{user.username}_template.{template.original_filename.split('.')[-1]}"
        
        # 发送文件
        return send_file(
            template.file_path,
            as_attachment=True,
            download_name=download_filename
        )
        
    except Exception as e:
        return jsonify({'message': f'下载模板文件失败: {str(e)}'}), 500

@api_bp.route('/student/download/student-file/<int:student_file_id>', methods=['GET'])
@jwt_required()
def student_download_student_file(student_file_id):
    try:
        # 确保不尝试解析JSON数据
        if request.is_json and request.get_json(silent=True) is not None:
            # 如果有JSON数据，忽略它
            pass
            
        student_file = StudentFile.query.get_or_404(student_file_id)
        
        # 检查文件是否存在
        if not os.path.exists(student_file.file_path):
            return jsonify({'message': '文件不存在'}), 404
        
        # 获取当前用户信息用于文件命名
        current_user_id = get_jwt_identity()
        if isinstance(current_user_id, str):
            current_user_id = int(current_user_id)
        
        user = User.query.get(current_user_id)
        submission = Submission.query.filter_by(file_id=student_file_id).first()
        assignment = Assignment.query.get(submission.assignment_id) if submission else None
        
        # 生成下载文件名：用户名_任务名
        download_filename = f"{user.username}_{assignment.title if assignment else 'submission'}.{student_file.original_filename.split('.')[-1]}"
        
        # 发送文件
        return send_file(
            student_file.file_path,
            as_attachment=True,
            download_name=download_filename
        )
        
    except Exception as e:
        return jsonify({'message': f'下载文件失败: {str(e)}'}), 500