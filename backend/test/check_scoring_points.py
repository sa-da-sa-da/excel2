import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '.'))

from app import create_app, db
from app.models.scoring_point import ScoringPoint

def check_scoring_points():
    app = create_app()
    with app.app_context():
        points = ScoringPoint.query.all()
        print(f'Total scoring points: {len(points)}')
        for point in points:
            print(f'{point.id}: {point.name} - {point.description}')
            print(f'  cell_address: {point.cell_address}')
            print(f'  difference_type: {point.difference_type}')
            print(f'  question_content: {point.question_content}')
            print(f'  answer_content: {point.answer_content}')
            print('---')

if __name__ == '__main__':
    check_scoring_points()