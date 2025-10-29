import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '.'))

from app import create_app, db
from app.models.user import User
from app.models.template import Template
from app.models.task_file import TaskFile
from app.models.student_file import StudentFile
from app.models.report import Report
from app.models.assignment import Assignment
from app.models.submission import Submission
from app.models.scoring_point import ScoringPoint, ScoringItem, ScoringItemPoint

def clear_data_except_users():
    app = create_app()
    with app.app_context():
        try:
            print("开始清除数据库数据（保留用户数据）...")
            
            # 删除评分项与评分点关联数据
            ScoringItemPoint.query.delete()
            print("已删除评分项与评分点关联数据")
            
            # 删除评分点数据
            ScoringPoint.query.delete()
            print("已删除评分点数据")
            
            # 删除评分项数据
            ScoringItem.query.delete()
            print("已删除评分项数据")
            
            # 删除提交数据
            Submission.query.delete()
            print("已删除提交数据")
            
            # 删除任务数据
            Assignment.query.delete()
            print("已删除任务数据")
            
            # 删除报告数据
            Report.query.delete()
            print("已删除报告数据")
            
            # 删除学生文件数据
            StudentFile.query.delete()
            print("已删除学生文件数据")
            
            # 删除任务文件数据
            TaskFile.query.delete()
            print("已删除任务文件数据")
            
            # 删除模板数据
            Template.query.delete()
            print("已删除模板数据")
            
            # 提交更改
            db.session.commit()
            print("数据清除完成！")
            
        except Exception as e:
            db.session.rollback()
            print(f"清除数据时出错: {e}")
            sys.exit(1)

if __name__ == '__main__':
    clear_data_except_users()