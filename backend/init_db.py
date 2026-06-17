from app.database import engine, SessionLocal, Base
from app.models.group import Group
from app.models.user import User
from app.models.kpi import KpiDefinition
from app.models.weekly_report import WeeklyReport, WeeklyReportItem
from app.models.company_task import CompanyTask
from app.models.project import Project, ProjectStatusReport
from app.models.attachment import Attachment
from app.models.export_history import ExportHistory
from app.services.auth_service import get_password_hash

Base.metadata.create_all(bind=engine)
db = SessionLocal()

try:
    if db.query(Group).count() == 0:
        groups_data = [
            Group(name="硬件开发组", name_en="hardware_dev", sort_order=1),
            Group(name="嵌入式软件开发组", name_en="embedded_sw", sort_order=2),
            Group(name="项目经理组", name_en="project_mgr", sort_order=3),
            Group(name="ID结构开发组", name_en="id_structure", sort_order=4),
            Group(name="软硬件测试组", name_en="testing", sort_order=5),
            Group(name="资料组", name_en="documentation", sort_order=6),
            Group(name="模具组", name_en="mold", sort_order=7),
        ]
        db.add_all(groups_data)
        db.commit()
        print("✅ 7 个小组已创建")

    if db.query(User).count() == 0:
        admin = User(username="admin", password_hash=get_password_hash("admin123"),
                     display_name="管理员", role="admin")
        db.add(admin)
        db.commit()
        print("✅ Admin 用户已创建（admin / admin123）")

        groups = db.query(Group).order_by(Group.sort_order).all()
        demo_leaders = [
            ("zhang_san", "张三", "group_leader", 0),
            ("li_si", "李四", "group_leader", 1),
            ("wang_wu", "王五", "project_manager", 2),
            ("zhao_liu", "赵六", "group_leader", 3),
            ("sun_qi", "孙七", "group_leader", 4),
            ("zhou_ba", "周八", "group_leader", 5),
            ("wu_jiu", "吴九", "group_leader", 6),
        ]
        for username, name, role, idx in demo_leaders:
            if idx < len(groups):
                user = User(username=username, password_hash=get_password_hash("123456"),
                            display_name=name, role=role, group_id=groups[idx].id)
                db.add(user)
        db.commit()
        print("✅ 演示用户已创建（密码: 123456）")

    if db.query(KpiDefinition).count() == 0:
        kpis = [
            KpiDefinition(name="研发项目准交率≥90%", formula="准时完成项目数/立项项目数*100%",
                          scoring_standard="目标90%；每少1%减8分，低于80%得0分",
                          annual_weight=0.3, monthly_weight=0.4,
                          target_value=90, baseline_value=80, unit="%", frequency="monthly", sort_order=1),
            KpiDefinition(name="新产品转化率达到80%", formula="实际销售金额/预期销售额*100%",
                          scoring_standard="目标60%；每少1%减4分，低于40%得0分",
                          annual_weight=0.2, target_value=60, baseline_value=40, unit="%",
                          frequency="quarterly", sort_order=2),
            KpiDefinition(name="定制产品转化率100%", formula="实际完成合同/定制合同*100%",
                          scoring_standard="目标80%；每少1%减4分，低于60%得0分",
                          annual_weight=0.2, target_value=80, baseline_value=60, unit="%",
                          frequency="quarterly", sort_order=3),
            KpiDefinition(name="设计资料与BOM输出错误次数0次/月",
                          formula="BOM实际错误次数",
                          scoring_standard="目标0次；每多1次减40分，高于1次得0分",
                          annual_weight=0.15, monthly_weight=0.3,
                          target_value=0, baseline_value=1, unit="次", frequency="monthly", sort_order=4),
            KpiDefinition(name="新品试产通过率", formula="2次内通过试产数量/试产总数量*100%",
                          scoring_standard="目标100%；每少1%减1分，低于60%得0分",
                          annual_weight=0.15, monthly_weight=0.3,
                          target_value=100, baseline_value=60, unit="%", frequency="monthly", sort_order=5),
        ]
        db.add_all(kpis)
        db.commit()
        print("✅ 5 项 KPI 指标已创建")

    print("🎉 数据库初始化完成！")
except Exception as e:
    print(f"❌ 初始化失败: {e}")
    db.rollback()
finally:
    db.close()
