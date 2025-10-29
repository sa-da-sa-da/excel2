import os
import uuid
from werkzeug.utils import secure_filename

def allowed_file(filename, allowed_extensions):
    """
    检查文件扩展名是否允许
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions

def save_file(file, upload_folder, allowed_extensions=None):
    """
    保存上传的文件
    """
    if allowed_extensions and not allowed_file(file.filename, allowed_extensions):
        raise ValueError('不允许的文件类型')
    
    # 确保文件名安全
    filename = secure_filename(file.filename)
    
    # 生成唯一文件名以避免冲突
    unique_filename = f"{uuid.uuid4().hex}_{filename}"
    
    # 确保上传目录存在
    os.makedirs(upload_folder, exist_ok=True)
    
    # 保存文件
    file_path = os.path.join(upload_folder, unique_filename)
    file.save(file_path)
    
    return unique_filename, file_path

def delete_file(file_path):
    """
    删除文件
    """
    if os.path.exists(file_path):
        os.remove(file_path)

def get_file_size(file_path):
    """
    获取文件大小
    """
    if os.path.exists(file_path):
        return os.path.getsize(file_path)
    return 0