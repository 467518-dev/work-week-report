# 研发小组复盘与计划 — 产品需求文档 (PRD)

**版本**: 1.0  
**日期**: 2026-06-16  
**状态**: 开发中  

---

## 1. 产品概述

### 1.1 产品定位
研发部内部周报管理与 KPI 考核系统，用于研发部 7 个小组（硬件开发组、嵌入式软件开发组、项目经理组、ID结构开发组、软硬件测试组、资料组、模具组）的每周工作复盘与计划填报、项目进度追踪、公司任务分配、KPI 考核数据管理，以及自动生成 Excel 汇总报表和 PPT 汇报材料。

### 1.2 产品目标
- 替代纸质/邮件周报，统一在线填报入口
- 自动汇总各小组周报数据，一键导出 Excel 和 PPT
- 关联 KPI 考核体系，月度自动计算 KPI 得分
- 提供数据仪表盘，直观展示各组完成情况
- 部署于内网服务器，保障数据安全

### 1.3 核心价值
| 角色 | 价值 |
|------|------|
| 管理员 | 全局查阅各小组进度，分配公司任务，导出汇报材料 |
| 小组组长 | 在线填写周报，跟踪上周计划完成情况 |
| 项目经理 | 填写项目状态，汇报项目进度 |
| 管理层 | 通过仪表盘/KPI 看板掌握研发部整体状况 |

---

## 2. 背景与问题

### 2.1 当前痛点
1. **周报分散**：各组长通过邮件或本地文档提交周报，管理员需要手动汇总，耗时且易遗漏
2. **缺乏延续性**：本周计划与上周完成无关联，组长每周重复填写，无法追踪未完成项
3. **数据孤岛**：周报数据与 KPI 考核脱节，KPI 评分依赖人工统计，周期长、易出错
4. **汇报材料重复制作**：每次周会/月会需要手动制作 Excel 汇总和 PPT 汇报材料
5. **缺乏可视化**：无法及时看到各小组的完成进度对比和趋势

### 2.2 解决思路
- 在线周报系统，支持草稿/提交/审批流程
- 新建周报时自动继承上周"本周计划"作为"上周完成"，确保任务可追溯
- 内置 KPI 定义与计算引擎，从周报和项目数据自动提取 KPI 实际值
- 一键导出 Excel（10 个 Sheet）和 PPT（每个项目一页）
- 仪表盘实时展示统计数据、完成率、KPI 趋势图

---

## 3. 用户角色

### 3.1 管理员 (admin)
- 管理用户、小组
- 分配公司级任务到各小组
- 审批已提交的周报
- 查看全部周报
- 导出 Excel / PPT
- 计算和录入 KPI 分数

### 3.2 小组组长 (group_leader)
- 填写本组周报（本周计划 + 上周完成情况）
- 提交周报到审批流程
- 查看本组历史周报
- 查看数据仪表盘（仅限本组）

### 3.3 项目经理 (project_manager)
- 管理项目列表（CRUD）
- 填写项目每周状态（已完成、进行中、待完成任务数 + 状态描述）
- 上传项目截图
- 查看 KPI 看板、仪表盘

---

## 4. 功能模块

### 4.1 认证与权限
| 功能 | 说明 | 角色 |
|------|------|------|
| 登录/退出 | JWT 令牌认证，8 小时有效期 | 所有 |
| 个人设置 | 修改密码、个人信息 | 所有 |
| 路由守卫 | 未登录自动跳转登录页 | 系统 |

### 4.2 周报管理（研发小组复盘与计划）
| 功能 | 说明 | 角色 |
|------|------|------|
| 周报填写 | 可编辑表格，区分"上周完成"和"本周计划"两部分，带分隔线 | 组长 |
| 自动继承 | 新建周报时自动继承上周的"本周计划"作为本周的"上周完成" | 系统 |
| 草稿保存 | 输入内容可随时保存为草稿 | 组长 |
| 提交 | 提交后不可修改，等待管理员审批 | 组长 |
| 审批通过 | 管理员审批，状态变更为"已通过" | 管理员 |
| 历史周报查看 | 按周次查询已提交/已通过的周报详情 | 所有 |

### 4.3 公司任务管理
| 功能 | 说明 | 角色 |
|------|------|------|
| 添加/编辑/删除任务 | 包括战略层面、地图、策略编号、公司/部门行动计划、负责人、所属组 | 管理员 |
| 按年份筛选 | 查看指定年份的公司任务 | 管理员 |

### 4.4 项目管理
| 功能 | 说明 | 角色 |
|------|------|------|
| 项目 CRUD | 添加/编辑/删除项目（名称、起止时间、描述、状态） | 管理员/项目经理 |
| 项目状态填写 | 每周填报各项目的已完成/进行中/待完成任务数 + 状态描述 | 项目经理 |
| 项目截图 | 附件上传，用于 PPT 生成 | 项目经理 |

### 4.5 KPI 考核
| 功能 | 说明 | 角色 |
|------|------|------|
| KPI 定义管理 | 5 项指标：准交率、新产品转化率、定制产品转化率、BOM错误次数、试产通过率 | 预设 |
| KPI 分数计算 | 从项目状态数据自动计算实际值，根据评分标准算分 | 管理员 |
| KPI 分数录入 | 支持管理员手动录入实际值，系统自动算分 | 管理员 |
| KPI 看板 | 卡片 + 表格展示各指标的实际值、得分、目标值、趋势 | 所有 |
| 月度 KPI 权重得分 | 自动计算加权得分：得分 × 月度权重 | 系统 |

### 4.6 数据仪表盘
| 功能 | 说明 | 角色 |
|------|------|------|
| 小组筛选 | 按小组、年份、周次查询 | 所有 |
| 统计卡片 | 总任务数、本周计划数、上周完成数、完成率、平均自评分、已完成数 | 所有 |
| 任务状态分布 | 已完成/进行中/待开始/未开展的进度条分布图 | 所有 |
| 归属分布 | 本周计划 vs 上周完成的比例对比 | 所有 |
| 任务明细表 | 当前小组在该周的详细任务列表 | 所有 |
| KPI 本月概览 | 各 KPI 指标的得分进度条 | 所有 |
| 完成趋势图 | ECharts 折线图展示近 6 个月平均 KPI 得分趋势 | 所有 |

### 4.7 月汇总
| 功能 | 说明 | 角色 |
|------|------|------|
| 月度汇总 | 按年/月汇总各小组的周报完成率、KPI 权重总分 | 所有 |
| 详情展示 | 包含周次范围、各小组任务数/完成数/完成率/提交次数 | 所有 |

### 4.8 导出管理
| 功能 | 说明 | 角色 |
|------|------|------|
| 导出 Excel | 生成包含 10 个 Sheet 的 Excel 文件：公司任务 + 7个小组 + 项目进度 + KPI考核 | 管理员 |
| 导出 PPT | 基于模板，为每个活跃项目生成一页幻灯片（含文本和截图） | 管理员 |
| 导出历史 | 查看过往导出记录，支持重新下载 | 管理员 |

### 4.9 系统管理
| 功能 | 说明 | 角色 |
|------|------|------|
| 用户管理 | 添加/编辑/删除/禁用用户 | 管理员 |
| 小组管理 | 编辑小组名称、排序 | 管理员 |
| 全部周报 | 查看所有小组的周报，支持审批操作 | 管理员 |

---

## 5. 系统架构

### 5.1 技术栈
| 层次 | 技术 | 选型理由 |
|------|------|----------|
| 后端框架 | Python FastAPI + Uvicorn | 异步性能好，自动生成 OpenAPI 文档 |
| 数据库 | SQLite (SQLAlchemy ORM) | 内网单机部署，零配置 |
| 前端框架 | Vue 3 + Vite | 轻量快速，HMR 开发体验好 |
| UI 组件库 | Element Plus | 表格/表单/对话框等后台场景丰富 |
| 状态管理 | Pinia | Vue 3 官方推荐 |
| 路由 | Vue Router 4 | SPA 路由管理，支持导航守卫 |
| 图表 | ECharts | 免费、功能全面 |
| Excel | openpyxl | 支持 xlsx 格式，样式丰富 |
| PPT | python-pptx | 基于模板生成，支持图片替换 |
| 认证 | JWT (python-jose + passlib) | 无状态，前后端分离 |

### 5.2 项目结构
```
weekly-report-system/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI 入口，路由注册
│   │   ├── config.py                  # 配置（密钥、路径等）
│   │   ├── database.py                # SQLAlchemy 引擎/会话
│   │   ├── dependencies.py            # JWT 依赖注入
│   │   ├── models/                    # 数据模型
│   │   │   ├── user.py               # 用户模型
│   │   │   ├── group.py              # 小组模型
│   │   │   ├── weekly_report.py      # 周报 + 条目模型
│   │   │   ├── company_task.py       # 公司任务模型
│   │   │   ├── project.py            # 项目 + 项目状态模型
│   │   │   ├── kpi.py                # KPI 定义 + 月度得分模型
│   │   │   ├── attachment.py         # 附件模型
│   │   │   └── export_history.py     # 导出历史模型
│   │   ├── schemas/                   # Pydantic 校验模式
│   │   ├── routers/                   # API 路由
│   │   │   ├── auth.py               # 登录/注册
│   │   │   ├── users.py              # 用户管理
│   │   │   ├── groups.py             # 小组管理
│   │   │   ├── weekly_reports.py     # 周报 CRUD + 提交/审批
│   │   │   ├── company_tasks.py      # 公司任务 CRUD
│   │   │   ├── projects.py           # 项目 CRUD + 状态报告
│   │   │   ├── kpi.py                # KPI 定义/分数/计算
│   │   │   ├── attachments.py        # 文件上传/下载
│   │   │   ├── dashboard.py          # 仪表盘数据接口
│   │   │   ├── export.py             # Excel/PPT 导出
│   │   │   └── monthly.py            # 月汇总接口
│   │   ├── services/
│   │   │   ├── auth_service.py       # JWT 生成/验证
│   │   │   ├── excel_service.py      # Excel 生成（10 个 Sheet）
│   │   │   └── ppt_service.py        # PPT 模板生成
│   │   └── utils/
│   │       ├── permissions.py        # 角色/权限校验
│   │       ├── file_handler.py       # 文件存储工具
│   │       └── date_utils.py         # 日期/周次工具函数
│   ├── uploads/                      # 上传文件目录
│   ├── exports/                      # 导出文件目录
│   ├── templates/                    # PPT 模板
│   ├── data/                         # SQLite 数据库
│   ├── init_db.py                    # 数据库初始化（种子数据）
│   └── run.py                        # 启动脚本
│
├── frontend/
│   ├── src/
│   │   ├── api/                      # API 接口封装
│   │   ├── layouts/                  # 布局组件（登录/主框架）
│   │   ├── pages/                    # 页面组件
│   │   ├── router/                   # 前端路由
│   │   ├── stores/                   # Pinia 状态
│   │   └── App.vue                   # 根组件
│   └── vite.config.js                # Vite 配置
```

### 5.3 前端路由表
| 路径 | 页面 | 权限 |
|------|------|------|
| `/login` | 登录页 | 公开 |
| `/workspace/fill` | 周报填写 | 所有 |
| `/workspace/history` | 历史周报 | 所有 |
| `/admin/users` | 用户管理 | admin |
| `/admin/groups` | 小组管理 | admin |
| `/admin/company-tasks` | 公司任务 | admin |
| `/admin/reports` | 全部周报 | admin |
| `/admin/export` | 导出管理 | admin |
| `/projects` | 项目管理 | 所有 |
| `/projects/status` | 项目状态填写 | 所有 |
| `/kpi` | KPI 看板 | 所有 |
| `/dashboard` | 数据仪表盘 | 所有 |
| `/monthly` | 月汇总 | 所有 |
| `/settings` | 个人设置 | 所有 |

---

## 6. 数据模型

### 6.1 用户 (users)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| username | String(50) | 登录名，唯一 |
| password_hash | String(128) | bcrypt 哈希 |
| display_name | String(50) | 显示名 |
| role | String(20) | admin / group_leader / project_manager |
| group_id | Integer FK | 所属小组 |
| email | String(100) | 邮箱 |
| is_active | Boolean | 是否启用 |

### 6.2 小组 (groups)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| name | String(50) | 中文名 |
| name_en | String(50) | 英文名 |
| sort_order | Integer | 排序号 |
| leader_id | Integer FK | 组长 |

### 6.3 周报 (weekly_reports)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| group_id | Integer FK | 所属小组 |
| year | Integer | 年份 |
| week_number | Integer | 周次 |
| week_label | String(20) | 标签（如"第25周"） |
| status | String(20) | draft / submitted / approved |
| submitted_by | Integer FK | 提交人 |
| submitted_at | DateTime | 提交时间 |

### 6.4 周报条目 (weekly_report_items)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| report_id | Integer FK | 所属周报 |
| item_number | Integer | 编号 |
| category | String(20) | this_week / last_week |
| task_name | String(200) | 任务名称 |
| action_plan | Text | 行动计划 |
| output_doc | String(200) | 输出资料 |
| time_orientation | String(50) | 时间导向 |
| deadline | Date | 完成时间 |
| responsible_person | String(50) | 责任人 |
| weight | Float | 权重 |
| self_score | Integer | 自评分(0-10) |
| completion_status | String(20) | pending / in_progress / completed / not_started |
| incomplete_reason | Text | 未完成原因 |
| sort_order | Integer | 排序 |

### 6.5 公司任务 (company_tasks)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| year | Integer | 年份 |
| strategy_level | String(100) | 战略层面 |
| strategy_map | Text | 战略地图 |
| project_owner | String(50) | 项目负责人 |
| assistant | String(50) | 协助人 |
| strategy_code | String(50) | 策略编号 |
| company_action | Text | 公司行动计划 |
| dept_action | Text | 部门行动计划 |
| milestone_output | String(200) | 关键里程碑 |
| deadline | Date | 完成时间 |
| responsible_person | String(50) | 负责人 |
| status | String(20) | pending / in_progress / completed |
| group_id | Integer FK | 所属组 |
| sort_order | Integer | 排序 |

### 6.6 项目 (projects)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| name | String(200) | 项目名称 |
| start_date | Date | 开始时间 |
| end_date | Date | 结束时间 |
| description | Text | 描述 |
| status | String(20) | active / completed / on_hold |
| manager_id | Integer FK | 项目经理 |

### 6.7 项目状态报告 (project_status_reports)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| project_id | Integer FK | 所属项目 |
| year | Integer | 年份 |
| week_number | Integer | 周次 |
| completed_count | Integer | 已完成任务数 |
| in_progress_count | Integer | 进行中任务数 |
| pending_count | Integer | 待完成任务数 |
| status_description | Text | 状态描述 |
| screenshot_path | String | 截图路径 |
| created_by | Integer FK | 填写人 |

### 6.8 KPI 定义 (kpi_definitions)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| name | String(200) | 指标名称 |
| formula | String(500) | 计算公式 |
| scoring_standard | String(500) | 评分标准 |
| annual_weight | Float | 年度权重 |
| quarterly_weight | Float | 季度权重 |
| monthly_weight | Float | 月度权重 |
| data_source_group_id | Integer | 数据来源组 |
| target_value | Float | 目标值 |
| baseline_value | Float | 基准值 |
| unit | String(20) | 单位 |
| frequency | String(20) | monthly / quarterly |

### 6.9 KPI 月度得分 (kpi_monthly_scores)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| kpi_id | Integer | 关联 KPI |
| year | Integer | 年份 |
| month | Integer | 月份 |
| actual_result | Float | 实际值 |
| score | Float | 得分 (0-100) |
| weight_score | Float | 权重得分 |
| data_detail | JSON | 数据详情 |
| updated_at | String(20) | 更新时间 |

### 6.10 导出历史 (export_history)
| 字段 | 类型 | 说明 |
|------|------|------|
| id | Integer | 主键 |
| export_type | String(20) | excel / ppt |
| year | Integer | 年份 |
| week_number | Integer | 周次 |
| file_path | String | 文件路径 |
| created_by | Integer FK | 创建人 |
| created_at | DateTime | 创建时间 |

---

## 7. 关键数据流程

### 7.1 每周周报流程
```
周五前
  ├── 管理员分配公司任务到各小组 (如需要)
  ├── 各小组组长 → 选择年份/周次 → 点击"加载/创建"
  │     ├── 如果已有草稿 → 加载继续编辑
  │     └── 如果不存在 → 创建新周报
  │           └── 自动继承上周"本周计划"作为"上周完成"
  │                 → 自评分重置为 0，状态重置为"待开始"
  ├── 组长填写/更新条目
  │     ├── 上周完成（检查任务是否完成，更新状态/自评分/未完成原因）
  │     └── 本周计划（新增任务或调整）
  ├── 组长保存草稿 / 提交
  └── 管理员审批通过 → 状态变更为 approved
```

### 7.2 KPI 计算流程
```
月末
  ├── 系统汇总本月 4-5 周的周报/项目数据
  ├── 管理员点击"计算 KPI 分数"
  │     ├── 准交率 = 准时完成项目数 / 总项目数 × 100%
  │     ├── BOM错误次数 = 资料组录入的错误记录数
  │     └── 其他指标需手动录入实际值
  ├── 系统根据评分标准计算各指标得分 (0-100)
  ├── 加权得分 = 得分 × 月度权重 / 100
  └── 数据展示在 KPI 看板，也可导出到 Excel
```

### 7.3 Excel 导出结构
| Sheet | 内容 | 数据来源 |
|-------|------|----------|
| 公司重点任务 | 所有公司任务（含战略层面/负责人/状态等） | company_tasks |
| 硬件开发组 | 该组本周期任务明细 | weekly_report_items |
| 嵌入式软件开发组 | 同上 | weekly_report_items |
| 项目经理组 | 同上 | weekly_report_items |
| ID结构开发组 | 同上 | weekly_report_items |
| 软硬件测试组 | 同上 | weekly_report_items |
| 资料组 | 同上 | weekly_report_items |
| 模具组 | 同上 | weekly_report_items |
| 项目进度 | 各项目本周期任务计数/状态描述 | project_status_reports |
| KPI考核 | 各指标实际值/得分/权重得分 | kpi_monthly_scores |

### 7.4 PPT 生成流程
- 读取 `templates/项目状态报告.pptx` 模板
- 遍历活跃项目，每项目生成一页幻灯片
- 替换占位文本中的项目名、日期、任务计数
- 如有截图则替换占位图片，否则保留模板图片

---

## 8. 非功能性需求

### 8.1 安全性
- JWT 令牌认证，令牌有效期 8 小时
- 密码使用 bcrypt 哈希存储
- 权限校验：角色 + 小组级别（组长只能操作本组数据）
- 前端路由守卫，未登录自动跳转

### 8.2 性能
- 内网环境，用户量 ≤ 50 人，SQLite 足够
- 前端表格最大高度 600px，内部滚动
- Excel/PPT 导出采用同步方式，文件体积预计 < 5MB

### 8.3 可用性
- 提交后不可修改，防止误操作
- 非草稿状态自动禁用所有编辑控件
- 创建新周报时提示导入数量
- 表格区分"上周完成"和"本周计划"区域，绿色/蓝色分隔线

### 8.4 部署
- Python 3.10+ / Node.js 18+
- 内网单机部署：Uvicorn（后端）+ Nginx（静态资源 + 反向代理）
- SQLite 零配置，数据文件自动创建
- 上传和导出目录自动创建

---

## 9. 未来规划

| 优先级 | 功能 | 说明 |
|--------|------|------|
| P1 | Excel 导入 KPI 定义 | 从现有 `06研发部--2026年部门KPI及WBS分解.xlsx` 导入 |
| P1 | 附件管理完善 | 支持图片/文档上传到周报条目 |
| P2 | 邮件通知 | 周报提交/审批通知 |
| P2 | 钉钉/企业微信集成 | 自动推送周报提醒和审批消息 |
| P2 | 权限细化 | 支持按项目分配权限 |
| P3 | 移动端适配 | 基础移动端查看功能 |
| P3 | 数据备份 | 定时自动备份 SQLite 数据库 |

---

## 10. 附录

### 10.1 种子数据
| 小组 | 英文名 | 组长账号 |
|------|--------|----------|
| 硬件开发组 | hardware_dev | zhang_san / 123456 |
| 嵌入式软件开发组 | embedded_sw | li_si / 123456 |
| 项目经理组 | project_mgr | wang_wu / 123456 |
| ID结构开发组 | id_structure | zhao_liu / 123456 |
| 软硬件测试组 | testing | sun_qi / 123456 |
| 资料组 | documentation | zhou_ba / 123456 |
| 模具组 | mold | wu_jiu / 123456 |

管理员账号：admin / admin123

### 10.2 KPI 指标定义
| 指标 | 年度权重 | 月度权重 | 目标值 | 基准值 |
|------|----------|----------|--------|--------|
| 研发项目准交率≥90% | 30% | 40% | 90% | 80% |
| 新产品转化率达到80% | 20% | - | 60% | 40% |
| 定制产品转化率100% | 20% | - | 80% | 60% |
| 设计资料与BOM输出错误次数0次/月 | 15% | 30% | 0次 | 1次 |
| 新品试产通过率 | 15% | 30% | 100% | 60% |

### 10.3 接口概览
| 模块 | 端点 | 方法 | 说明 |
|------|------|------|------|
| 认证 | /api/v1/auth/login | POST | 用户登录 |
| 认证 | /api/v1/auth/me | GET | 当前用户信息 |
| 用户 | /api/v1/users | GET/POST | 用户列表/创建 |
| 用户 | /api/v1/users/{id} | PUT/DELETE | 编辑/删除用户 |
| 小组 | /api/v1/groups | GET/POST | 小组列表/创建 |
| 小组 | /api/v1/groups/{id} | PUT | 编辑小组 |
| 周报 | /api/v1/weekly-reports | GET | 列表查询（支持年份/周次/小组/状态筛选） |
| 周报 | /api/v1/weekly-reports | POST | 创建周报（含自动继承） |
| 周报 | /api/v1/weekly-reports/current | GET | 当前周状态 |
| 周报 | /api/v1/weekly-reports/{id} | GET | 周报详情 |
| 周报 | /api/v1/weekly-reports/{id}/items | PUT | 保存条目 |
| 周报 | /api/v1/weekly-reports/{id}/submit | POST | 提交周报 |
| 周报 | /api/v1/weekly-reports/{id}/approve | POST | 审批通过 |
| 公司任务 | /api/v1/company-tasks | GET/POST | 列表/创建 |
| 公司任务 | /api/v1/company-tasks/{id} | PUT/DELETE | 编辑/删除 |
| 项目 | /api/v1/projects | GET/POST | 列表/创建 |
| 项目 | /api/v1/projects/{id} | PUT | 编辑 |
| 项目状态 | /api/v1/projects/{id}/status-reports | GET/POST | 列表/创建 |
| 项目状态 | /api/v1/projects/status-reports/{id} | PUT | 编辑 |
| KPI | /api/v1/kpi/definitions | GET | 指标定义列表 |
| KPI | /api/v1/kpi/scores | GET | 月度得分列表 |
| KPI | /api/v1/kpi/scores | PUT | 录入/更新分数 |
| KPI | /api/v1/kpi/calculate | POST | 自动计算 KPI |
| 仪表盘 | /api/v1/dashboard/summary | GET | 全局概览 |
| 仪表盘 | /api/v1/dashboard/group | GET | 小组详情 |
| 仪表盘 | /api/v1/dashboard/kpi-overview | GET | KPI 月度概览 |
| 仪表盘 | /api/v1/dashboard/trend | GET | KPI 趋势数据 |
| 月汇总 | /api/v1/monthly/summary | GET | 月汇总数据 |
| 导出 | /api/v1/export/excel | POST | 导出 Excel |
| 导出 | /api/v1/export/ppt | POST | 导出 PPT |
| 导出 | /api/v1/export/history | GET | 导出历史 |
| 附件 | /api/v1/attachments/upload | POST | 文件上传 |
| 附件 | /api/v1/attachments/{related_type}/{related_id} | GET | 获取附件列表 |

### 10.4 数据库初始化命令
```bash
cd backend
python init_db.py
# ✅ 7 个小组已创建
# ✅ Admin 用户已创建（admin / admin123）
# ✅ 演示用户已创建（密码: 123456）
# ✅ 5 项 KPI 指标已创建
```

### 10.5 开发环境启动
```bash
# 后端
cd backend
python run.py
# 或 uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 前端
cd frontend
npm run dev
```
