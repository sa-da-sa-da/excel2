import os
import sys
from app import create_app, db
from app.models.scoring_point import ScoringPoint
from app.models.difference_point import DifferencePoint
from sqlalchemy import text

def migrate_scoring_points_table():
    app = create_app()
    with app.app_context():
        # 检查表是否存在
        if not db.inspect(db.engine).has_table('scoring_points'):
            print("表 scoring_points 不存在，创建新表...")
            db.create_all()
            print("表创建完成")
        else:
            print("表 scoring_points 已存在")
            
        # 检查表是否存在
        if not db.inspect(db.engine).has_table('difference_points'):
            print("表 difference_points 不存在，创建新表...")
            db.create_all()
            print("表创建完成")
        else:
            print("表 difference_points 已存在")
        print("迁移完成")

if __name__ == "__main__":
    migrate_scoring_points_table()