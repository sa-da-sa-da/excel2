# Excel自动评分系统Web应用架构设计

## 1. 整体架构概述

本系统将采用前后端分离的架构模式，后端提供RESTful API接口，前端通过Vue.js构建响应式界面。

### 技术栈选择：
- 后端：Python Flask + openpyxl + pandas
- 前端：Vue3 + Element Plus
- 数据库：SQLite（用于用户管理和权限控制）
- 文件存储：本地文件系统（可扩展至云存储）

## 2. 系统功能模块

### 2.1 用户管理系统
- 用户角色：管理员、学生
- 认证方式：JWT Token
- 权限控制：基于角色的访问控制(RBAC)

### 2.2 Excel处理引擎
- 基于已有的设计文档实现核心功能：
  - 数据提取层（Data Extractor）
    - 使用openpyxl库提取Excel文件中的结构化数据
    - 提取内容包括：单元格值、公式、格式、合并单元格、排序信息、筛选信息、图表、数据透视表
    - 支持两种模式提取：data_only=False获取公式，data_only=True获取计算值
    - 输出统一的数据结构，便于后续模块处理
  
  - 对比层（Comparator）
    - 数据录入与编辑模块：对比单元格值、合并单元格、行列操作
    - 公式与函数模块：对比公式格式、函数类型、参数、引用类型，支持等效公式识别
    - 格式设置模块：对比字体、对齐、边框、数字格式等
    - 数据处理模块：对比排序关键字、筛选条件、分类汇总
    - 图表制作模块：对比图表类型、数据源、标题与坐标轴
    - 数据透视表模块：对比数据源、行/列字段、值字段及汇总方式
  
  - 评分层（Scorer）
    - 根据各模块的匹配度和预设权重计算模块得分和总分
    - 支持自定义评分规则和权重配置
    - 提供分项得分和总分计算
  
  - 报告层（Reporter）
    - 使用pandas生成详细的评分报告
    - 包含基础信息（文件名、总分、是否及格）
    - 包含模块得分（各知识点模块的具体得分）
    - 包含错误详情（按模块分类的错误）
    - 支持导出为Excel格式的报告

### 2.3 文件管理模块
- 模板文件上传与管理
  - 支持教师上传标准答案模板文件
  - 提供模板文件预览和管理功能
  - 支持模板版本控制和历史记录
  - 验证模板文件格式和内容的有效性
- 学生文件上传与处理
  - 支持单个或批量上传学生Excel文件
  - 文件命名规范检查（如"学号_姓名.xlsx"）
  - 文件类型和大小限制验证
  - 自动分类和组织学生文件
- 报告文件生成与下载
  - 自动生成个人评分报告
  - 支持批量生成班级评分汇总报告
  - 提供多种报告格式（Excel、PDF）
  - 报告文件的安全存储和访问控制

### 2.4 Web界面模块
#### 管理员界面：
- 批量上传学生Excel文件
  - 拖拽上传区域
  - 批量导入进度显示
  - 文件验证与错误提示
- 查看所有学生的评分报告
  - 表格式列表视图
  - 支持排序、筛选和搜索
  - 详情页展示完整评分结果
- 下载综合评分报表
  - 班级成绩分布统计
  - 知识点掌握情况分析
  - 批量导出功能
- 管理模板文件
  - 模板上传与预览
  - 模板配置（评分权重、考核点设置）
  - 模板版本管理
- 用户管理
  - 学生账号批量导入
  - 权限分配与管理
  - 用户信息维护

#### 学生界面：
- 上传自己的Excel文件
  - 简洁的上传界面
  - 文件格式检查
  - 上传历史记录
- 查看个人评分结果
  - 总分与各模块得分可视化展示
  - 错误详情与改进建议
  - 历史提交对比
- 下载个人评分报告
  - 格式化的评分报告
  - 支持多种下载格式

## 3. API接口设计

### 3.1 认证相关接口
- POST /api/auth/login - 用户登录
  - 请求参数：username, password
  - 返回：JWT token, 用户角色和基本信息
  - 状态码：200(成功), 401(认证失败)
- POST /api/auth/logout - 用户登出
  - 请求头：Authorization Bearer token
  - 返回：登出状态
  - 状态码：200(成功), 401(未授权)

### 3.2 管理员接口
- GET /api/admin/users - 获取用户列表
  - 参数：page, limit, search, role
  - 返回：用户列表、总数、分页信息
- POST /api/admin/users - 创建用户
  - 请求体：username, password, role, email等用户信息
  - 返回：创建的用户信息
- PUT /api/admin/users/{id} - 更新用户信息
  - 请求体：需要更新的用户字段
  - 返回：更新后的用户信息
- DELETE /api/admin/users/{id} - 删除用户
  - 返回：删除状态
- POST /api/admin/templates - 上传模板文件
  - 请求体：multipart/form-data格式，包含template_file和description
  - 返回：上传的模板信息
- GET /api/admin/templates - 获取模板文件列表
  - 参数：page, limit, search
  - 返回：模板列表、总数、分页信息
- POST /api/admin/process/batch - 批量处理学生文件
  - 请求体：template_id, files[]（多个学生文件）
  - 返回：批处理任务ID和状态
- GET /api/admin/reports - 获取所有报告列表
  - 参数：page, limit, search, template_id, date_range
  - 返回：报告列表、总数、分页信息
- GET /api/admin/reports/{id} - 获取指定报告详情
  - 返回：报告详细信息，包括评分细节

### 3.3 学生接口
- POST /api/student/upload - 上传学生文件
  - 请求体：multipart/form-data格式，包含student_file
  - 返回：上传文件信息和状态
- POST /api/student/process - 处理单个文件
  - 请求体：file_id, template_id
  - 返回：处理任务ID和状态
- GET /api/student/reports - 获取个人报告列表
  - 参数：page, limit, date_range
  - 返回：个人报告列表、总数、分页信息
- GET /api/student/reports/{id} - 获取指定报告详情
  - 返回：报告详细信息，包括评分细节和改进建议

## 4. 数据库设计

### 4.1 用户表(users)
| 字段名 | 类型 | 描述 |
|--------|------|------|
| id | INTEGER | 主键 |
| username | VARCHAR(50) | 用户名 |
| password_hash | VARCHAR(128) | 密码哈希 |
| role | VARCHAR(20) | 角色(admin/student) |
| created_at | DATETIME | 创建时间 |

### 4.2 模板文件表(templates)
| 字段名 | 类型 | 描述 |
|--------|------|------|
| id | INTEGER | 主键 |
| filename | VARCHAR(100) | 文件名 |
| file_path | VARCHAR(200) | 文件路径 |
| description | TEXT | 描述 |
| created_at | DATETIME | 创建时间 |

### 4.3 学生文件表(student_files)
| 字段名 | 类型 | 描述 |
|--------|------|------|
| id | INTEGER | 主键 |
| user_id | INTEGER | 关联用户ID |
| filename | VARCHAR(100) | 文件名 |
| file_path | VARCHAR(200) | 文件路径 |
| uploaded_at | DATETIME | 上传时间 |

### 4.4 报告表(reports)
| 字段名 | 类型 | 描述 |
|--------|------|------|
| id | INTEGER | 主键 |
| user_id | INTEGER | 关联用户ID |
| template_id | INTEGER | 关联模板ID |
| file_id | INTEGER | 关联文件ID |
| score_details | JSON | 评分详情 |
| total_score | FLOAT | 总分 |
| report_path | VARCHAR(200) | 报告文件路径 |
| generated_at | DATETIME | 生成时间 |

## 5. 目录结构规划

```
excel/
├── backend/                 # 后端代码
│   ├── app/                 # Flask应用
│   │   ├── api/             # API路由
│   │   ├── models/          # 数据模型
│   │   ├── services/        # 业务逻辑
│   │   ├── utils/           # 工具函数
│   │   └── config.py        # 配置文件
│   ├── uploads/             # 上传文件存储目录
│   ├── reports/             # 报告文件存储目录
│   ├── templates/           # 模板文件存储目录
│   └── run.py               # 应用入口
├── frontend/                # 前端代码
│   ├── public/              # 静态资源
│   └── src/                 # Vue源码
│       ├── components/      # 组件
│       ├── views/           # 页面视图
│       ├── router/          # 路由配置
│       ├── store/           # 状态管理
│       └── App.vue          # 根组件
├── requirements.txt         # Python依赖
├── package.json             # Node.js依赖
└── README.md                # 项目说明
```

## 6. 核心处理流程

### 6.1 管理员批量处理流程
1. 管理员上传模板文件
2. 管理员批量上传学生文件
3. 系统调用Excel处理引擎进行批量对比
4. 生成每个学生的评分报告
5. 生成综合评分报表
6. 管理员查看和下载报告

### 6.2 学生单个处理流程
1. 学生上传自己的Excel文件
2. 系统调用Excel处理引擎进行对比
3. 生成评分报告
4. 学生查看和下载报告

## 7. 安全考虑

- 文件类型验证：只允许.xlsx文件上传
- 文件大小限制：防止过大文件导致系统崩溃
- 路径遍历防护：确保文件存储在指定目录内
- JWT Token过期机制：防止令牌被盗用
- SQL注入防护：使用ORM框架参数化查询
- XSS防护：前端对用户输入进行转义处理


数据库表结构说明
1. users（用户表）
存储系统用户信息，包括管理员、教师和学生。
id: 用户唯一标识
username: 用户账号
password_hash: 密码哈希值
role: 用户角色（admin, teacher, student）
school/grade/class_name: 学校、年级、班级信息
nickname: 用户昵称
2. templates（模板表）
存储Excel模板文件信息，包括标准答案文件。
id: 模板唯一标识
original_filename: 原始文件名
unique_filename: 系统生成的唯一文件名
file_path: 文件存储路径
description: 文件描述
file_type: 文件类型（template或task_file）
task_file_id: 关联的任务文件ID
3. task_files（任务文件表）
存储任务文件信息（与templates表功能有重叠，可能是历史遗留）。
id: 任务文件唯一标识
original_filename: 原始文件名
unique_filename: 系统生成的唯一文件名
file_path: 文件存储路径
description: 文件描述
uploaded_by: 上传者ID
4. assignments（任务表）
存储发布的作业/考试任务信息。
id: 任务唯一标识
title: 任务标题
description: 任务描述
template_id: 关联的模板文件ID
created_by: 创建者（教师）ID
deadline: 截止时间
target_type/target_id: 发布目标（全体学生、特定班级等）
5. student_files（学生文件表）
存储学生上传的答题文件。
id: 文件唯一标识
user_id: 学生ID
original_filename: 原始文件名
unique_filename: 系统生成的唯一文件名
file_path: 文件存储路径
uploaded_at: 上传时间
6. submissions（提交记录表）
存储学生提交作业的记录。
id: 提交记录唯一标识
assignment_id: 关联的任务ID
user_id: 学生ID
file_id: 学生文件ID
submitted_at: 提交时间
status: 提交状态（pending, processed, error）
7. scoring_points（评分点表）
存储评分点信息，即每个需要检查的评分项。
id: 评分点唯一标识
template_id: 关联的模板ID
name: 评分点名称
description: 描述
points: 分值
is_auto: 是否为自动识别的评分点
cell_address: 单元格地址
difference_type: 差异类型
8. scoring_items（得分项表）
存储组合得分项信息，可将多个评分点组合成一个得分项。
id: 得分项唯一标识
template_id: 关联的模板ID
name: 得分项名称
description: 描述
total_points: 总分值
9. scoring_item_points（得分项与评分点关联表）
存储得分项与评分点的关联关系。
id: 关联记录唯一标识
scoring_item_id: 得分项ID
scoring_point_id: 评分点ID
points: 该评分点在得分项中的分值
10. difference_points（差异点表）
存储模板文件与任务文件之间的差异点信息。
id: 差异点唯一标识
assignment_id: 关联的任务ID
type: 差异类型
sheet_name: 工作表名称
cell_address: 单元格地址
description: 差异描述
template_value/task_value: 模板值和任务值
is_selected: 是否已被选中组成评分点
11. reports（报告表）
存储评分报告信息。
id: 报告唯一标识
user_id: 学生ID
template_id: 模板ID
file_id: 学生文件ID
assignment_id: 任务ID
score_details: 评分详情（JSON格式）
total_score: 总分
report_path: 报告文件路径
is_hidden: 是否隐藏
generated_at: 生成时间
这个数据库设计支持完整的Excel自动评分流程，从任务发布、学生提交、自动评分到报告生成的全流程数据管理。