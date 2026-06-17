import os
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from sqlalchemy.orm import Session
from app.config import settings
from app.models.group import Group
from app.models.weekly_report import WeeklyReport, WeeklyReportItem
from app.models.company_task import CompanyTask
from app.models.project import Project, ProjectStatusReport
from app.models.kpi import KpiMonthlyScore, KpiDefinition


def generate_excel(year: int, week_number: int, db: Session) -> str:
    wb = Workbook()

    h_font = Font(name="微软雅黑", bold=True, size=11, color="FFFFFF")
    h_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    h_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
    c_font = Font(name="微软雅黑", size=10)
    c_align = Alignment(vertical="center", wrap_text=True)
    border = Border(left=Side(style="thin"), right=Side(style="thin"),
                    top=Side(style="thin"), bottom=Side(style="thin"))
    green_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
    red_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")

    def write_header(ws, headers, row=1):
        for col, h in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col, value=h)
            cell.font = h_font
            cell.fill = h_fill
            cell.alignment = h_align
            cell.border = border

    def write_cell(ws, row, col, value):
        cell = ws.cell(row=row, column=col, value=value)
        cell.font = c_font
        cell.alignment = c_align
        cell.border = border
        return cell

    # Sheet 1: 公司重点任务
    ws1 = wb.active
    ws1.title = "公司重点任务"
    headers1 = ["战略层面", "战略地图", "项目负责人", "协助人", "策略编号",
                "公司行动计划", "部门行动计划", "关键里程碑", "完成时间",
                "负责人", "协助人", "状态", "所属组"]
    write_header(ws1, headers1)
    tasks = db.query(CompanyTask).filter(CompanyTask.year == year).order_by(CompanyTask.sort_order).all()
    for i, t in enumerate(tasks):
        r = i + 2
        write_cell(ws1, r, 1, t.strategy_level)
        write_cell(ws1, r, 2, t.strategy_map)
        write_cell(ws1, r, 3, t.project_owner)
        write_cell(ws1, r, 4, t.assistant)
        write_cell(ws1, r, 5, t.strategy_code)
        write_cell(ws1, r, 6, t.company_action)
        write_cell(ws1, r, 7, t.dept_action)
        write_cell(ws1, r, 8, t.milestone_output)
        write_cell(ws1, r, 9, str(t.deadline) if t.deadline else "")
        write_cell(ws1, r, 10, t.responsible_person)
        write_cell(ws1, r, 11, t.task_assistant)
        write_cell(ws1, r, 12, t.status)
        group = db.query(Group).filter(Group.id == t.group_id).first() if t.group_id else None
        write_cell(ws1, r, 13, group.name if group else "")

    width1 = [15, 30, 12, 10, 12, 30, 30, 20, 15, 12, 10, 10, 12]
    for i, w in enumerate(width1, 1):
        ws1.column_dimensions[get_column_letter(i)].width = w

    # Sheet 2~8: 各小组
    groups = db.query(Group).order_by(Group.sort_order).all()
    headers2 = ["编号", "周次", "归属", "重点任务", "行动计划", "输出资料",
                "时间导向", "完成时间", "责任人", "权重", "自评分", "完成状态",
                "未完成原因", "备注"]
    for g in groups:
        ws = wb.create_sheet(title=g.name)
        report = db.query(WeeklyReport).filter(
            WeeklyReport.group_id == g.id,
            WeeklyReport.year == year,
            WeeklyReport.week_number == week_number
        ).first()

        ws.merge_cells(f"A1:N1")
        title_cell = ws["A1"]
        title_cell.value = f"研发部 {g.name} 第{week_number}周工作复盘"
        title_cell.font = Font(name="微软雅黑", bold=True, size=14)
        title_cell.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 36

        write_header(ws, headers2, row=2)
        items = sorted(report.items, key=lambda x: x.sort_order) if report and report.items else []
        for i, item in enumerate(items):
            r = i + 3
            write_cell(ws, r, 1, item.item_number)
            write_cell(ws, r, 2, report.week_label if report else "")
            write_cell(ws, r, 3, g.name)
            write_cell(ws, r, 4, item.task_name)
            write_cell(ws, r, 5, item.action_plan)
            write_cell(ws, r, 6, item.output_doc)
            write_cell(ws, r, 7, item.time_orientation)
            write_cell(ws, r, 8, str(item.deadline) if item.deadline else "")
            write_cell(ws, r, 9, item.responsible_person)
            write_cell(ws, r, 10, item.weight)
            write_cell(ws, r, 11, item.self_score)
            sc = write_cell(ws, r, 12, item.completion_status)
            if item.completion_status == "completed":
                sc.fill = green_fill
            elif item.completion_status == "not_started":
                sc.fill = red_fill
            write_cell(ws, r, 13, item.incomplete_reason)
            write_cell(ws, r, 14, item.remark)

        width2 = [8, 8, 12, 25, 35, 15, 10, 12, 10, 8, 8, 10, 20, 15]
        for i, w in enumerate(width2, 1):
            ws.column_dimensions[get_column_letter(i)].width = w

    # Sheet 9: 项目进度
    ws_project = wb.create_sheet(title="项目进度")
    headers_p = ["项目名称", "开始时间", "结束时间", "已完成任务", "进行中任务",
                 "待完成任务", "状态描述", "周次", "年份"]
    write_header(ws_project, headers_p)
    reports = db.query(ProjectStatusReport).filter(
        ProjectStatusReport.year == year, ProjectStatusReport.week_number == week_number
    ).all()
    for i, rp in enumerate(reports):
        r = i + 2
        project = db.query(Project).filter(Project.id == rp.project_id).first()
        write_cell(ws_project, r, 1, project.name if project else "")
        write_cell(ws_project, r, 2, str(project.start_date) if project and project.start_date else "")
        write_cell(ws_project, r, 3, str(project.end_date) if project and project.end_date else "")
        write_cell(ws_project, r, 4, rp.completed_count)
        write_cell(ws_project, r, 5, rp.in_progress_count)
        write_cell(ws_project, r, 6, rp.pending_count)
        write_cell(ws_project, r, 7, rp.status_description)
        write_cell(ws_project, r, 8, rp.week_number)
        write_cell(ws_project, r, 9, rp.year)

    width_p = [25, 15, 15, 12, 12, 12, 40, 8, 8]
    for i, w in enumerate(width_p, 1):
        ws_project.column_dimensions[get_column_letter(i)].width = w

    # Sheet 10: KPI考核
    ws_kpi = wb.create_sheet(title="KPI考核")
    headers_k = ["KPI指标", "计算公式", "评分标准", "目标值", "基准值",
                 "单位", "本月实际值", "本月得分", "权重得分", "频率"]
    write_header(ws_kpi, headers_k)
    kpis = db.query(KpiDefinition).order_by(KpiDefinition.sort_order).all()
    month = date(year, 1, 1).month
    if week_number:
        from app.utils.date_utils import get_month_from_week
        month = get_month_from_week(year, week_number)
    for i, k in enumerate(kpis):
        r = i + 2
        score = db.query(KpiMonthlyScore).filter(
            KpiMonthlyScore.kpi_id == k.id,
            KpiMonthlyScore.year == year,
            KpiMonthlyScore.month == month
        ).first() if month else None
        write_cell(ws_kpi, r, 1, k.name)
        write_cell(ws_kpi, r, 2, k.formula)
        write_cell(ws_kpi, r, 3, k.scoring_standard)
        write_cell(ws_kpi, r, 4, k.target_value)
        write_cell(ws_kpi, r, 5, k.baseline_value)
        write_cell(ws_kpi, r, 6, k.unit)
        write_cell(ws_kpi, r, 7, score.actual_result if score else "")
        write_cell(ws_kpi, r, 8, score.score if score else "")
        write_cell(ws_kpi, r, 9, score.weight_score if score else "")
        write_cell(ws_kpi, r, 10, k.frequency)
    width_k = [30, 20, 25, 12, 12, 8, 12, 10, 10, 10]
    for i, w in enumerate(width_k, 1):
        ws_kpi.column_dimensions[get_column_letter(i)].width = w

    month_label = f"{month:02d}" if month else ""
    filename = f"周报{year}-{week_number:02d}.xlsx"
    export_dir = os.path.join(str(settings.EXPORT_DIR), "excel")
    os.makedirs(export_dir, exist_ok=True)
    filepath = os.path.join(export_dir, filename)
    wb.save(filepath)
    return filepath
