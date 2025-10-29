from app import create_app
from app.models.template import Template
import os

app = create_app()

with app.app_context():
    template = Template.query.first()
    if template:
        print('Template record:')
        print(f'ID: {template.id}')
        print(f'Original filename: {template.original_filename}')
        print(f'File path: {template.file_path}')
        print(f'File exists: {os.path.exists(template.file_path)}')
    else:
        print('No template records found')