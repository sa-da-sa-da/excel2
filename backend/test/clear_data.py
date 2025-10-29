import os
import sys
from app import create_app, db
from app.models.student_file import StudentFile
from app.models.template import Template
from app.models.assignment import Assignment
from app.models.submission import Submission
from app.models.report import Report
from app.models.task_file import TaskFile
#from app.models.scoring_point import ScorePoint

def clear_data():
    app = create_app()
    with app.app_context():
        try:
            # 按正确的顺序删除数据以避免外键约束问题
            print("开始清空数据...")
            
            # 1. 删除报告数据
            report_count = Report.query.count()
            Report.query.delete()
            print(f"已删除 {report_count} 条报告数据")
            
            # 2. 删除提交数据
            submission_count = Submission.query.count()
            Submission.query.delete()
            print(f"已删除 {submission_count} 条提交数据")
            
            # 3. 删除任务数据
            assignment_count = Assignment.query.count()
            Assignment.query.delete()
            print(f"已删除 {assignment_count} 条任务数据")
            
            # 4. 删除学生文件数据
            student_file_count = StudentFile.query.count()
            StudentFile.query.delete()
            print(f"已删除 {student_file_count} 条学生文件数据")
            
            # 5. 删除模板数据
            template_count = Template.query.count()
            Template.query.delete()
            print(f"已删除 {template_count} 条模板数据")

            # 6. 删除任务数据
            taskflie_count = TaskFile.query.count()
            TaskFile.query.delete()
            print(f"已删除 {taskflie_count} 条任务数据")
            
            # 7. 删除得分点数据
           # ScorePoint_count = ScorePoint.query.count()
          #  ScorePoint.query.delete()
          #  print(f"已删除 {ScorePoint_count} 条得分点数据")

            # 提交更改
            db.session.commit()
            print("所有数据清空完成！")
            
        except Exception as e:
            db.session.rollback()
            print(f"清空数据时出错: {e}")

if __name__ == "__main__":
    clear_data()