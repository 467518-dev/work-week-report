from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.models.user import User
from app.models.kpi import KpiDefinition, KpiMonthlyScore
from app.models.weekly_report import WeeklyReport, WeeklyReportItem
from app.models.project import Project, ProjectStatusReport
from app.dependencies import get_current_user
from app.utils.permissions import verify_role

router = APIRouter(prefix="/kpi", tags=["KPI考核"])

@router.get("/definitions")
def list_definitions(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    kpis = db.query(KpiDefinition).order_by(KpiDefinition.sort_order).all()
    return [{"id": k.id, "name": k.name, "formula": k.formula,
             "scoring_standard": k.scoring_standard,
             "annual_weight": k.annual_weight, "quarterly_weight": k.quarterly_weight,
             "monthly_weight": k.monthly_weight,
             "target_value": k.target_value, "baseline_value": k.baseline_value,
             "unit": k.unit, "frequency": k.frequency} for k in kpis]

@router.get("/scores")
def list_scores(year: Optional[int] = Query(None), month: Optional[int] = Query(None),
                db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(KpiMonthlyScore)
    if year: query = query.filter(KpiMonthlyScore.year == year)
    if month: query = query.filter(KpiMonthlyScore.month == month)
    scores = query.all()
    result = []
    for s in scores:
        kpi = db.query(KpiDefinition).filter(KpiDefinition.id == s.kpi_id).first()
        result.append({"id": s.id, "kpi_id": s.kpi_id,
                       "kpi_name": kpi.name if kpi else "",
                       "year": s.year, "month": s.month,
                       "actual_result": s.actual_result, "score": s.score,
                       "weight_score": s.weight_score,
                       "data_detail": s.data_detail,
                       "updated_at": s.updated_at})
    return result

@router.post("/calculate")
def calculate_kpi(year: int, month: int, db: Session = Depends(get_db),
                  current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    kpis = db.query(KpiDefinition).all()
    results = []
    for kpi in kpis:
        actual = _calc_actual(kpi, year, month, db)
        score = _calc_score(actual, kpi)
        weight = kpi.monthly_weight if kpi.monthly_weight else kpi.annual_weight / 12
        weight_score = score * weight / 100

        existing = db.query(KpiMonthlyScore).filter(
            KpiMonthlyScore.kpi_id == kpi.id,
            KpiMonthlyScore.year == year,
            KpiMonthlyScore.month == month
        ).first()
        if existing:
            existing.actual_result = actual
            existing.score = score
            existing.weight_score = weight_score
        else:
            existing = KpiMonthlyScore(kpi_id=kpi.id, year=year, month=month,
                                       actual_result=actual, score=score,
                                       weight_score=weight_score)
            db.add(existing)
        db.commit()
        results.append({"kpi_id": kpi.id, "kpi_name": kpi.name, "actual": actual,
                        "score": score, "weight_score": weight_score})
    return {"year": year, "month": month, "results": results}


@router.put("/scores")
def upsert_score(data: dict, db: Session = Depends(get_db),
                 current_user: User = Depends(get_current_user)):
    verify_role(current_user, "admin")
    kpi_id = data.get("kpi_id")
    year = data.get("year")
    month = data.get("month")
    actual_result = data.get("actual_result")
    if not all([kpi_id, year, month, actual_result is not None]):
        raise HTTPException(status_code=400, detail="缺少必填参数")

    kpi = db.query(KpiDefinition).filter(KpiDefinition.id == kpi_id).first()
    if not kpi:
        raise HTTPException(status_code=404, detail="KPI 指标不存在")

    score = _calc_score(actual_result, kpi)
    weight = kpi.monthly_weight if kpi.monthly_weight else kpi.annual_weight / 12
    weight_score = score * weight / 100

    existing = db.query(KpiMonthlyScore).filter(
        KpiMonthlyScore.kpi_id == kpi_id,
        KpiMonthlyScore.year == year,
        KpiMonthlyScore.month == month
    ).first()
    if existing:
        existing.actual_result = actual_result
        existing.score = score
        existing.weight_score = weight_score
    else:
        existing = KpiMonthlyScore(kpi_id=kpi_id, year=year, month=month,
                                   actual_result=actual_result, score=score,
                                   weight_score=weight_score)
        db.add(existing)
    db.commit()
    db.refresh(existing)
    return {"id": existing.id, "kpi_id": kpi_id, "actual_result": actual_result,
            "score": score, "weight_score": weight_score, "message": "保存成功"}


def _calc_actual(kpi: KpiDefinition, year: int, month: int, db: Session) -> float:
    """Calculate actual KPI value based on kpi definition.

    Each KPI has a different calculation logic:
    - id 1: 研发项目准交率 = completed_projects / total_projects * 100
    - id 2: 新产品转化率 = manual input (return 0 for auto-calc, admin should input)
    - id 3: 定制产品转化率 = manual input (return 0 for auto-calc, admin should input)
    - id 4: BOM错误次数 = manual input (return 0 for auto-calc, admin should input)
    - id 5: 新品试产通过率 = manual input (return 0 for auto-calc, admin should input)
    """
    from app.utils.date_utils import get_weeks_in_month
    weeks = get_weeks_in_month(year, month)

    if kpi.id == 1:
        # 研发项目准交率: projects with zero pending tasks / total active projects
        total = db.query(ProjectStatusReport).filter(
            ProjectStatusReport.year == year,
            ProjectStatusReport.week_number.in_(weeks)
        ).count()
        completed = db.query(ProjectStatusReport).filter(
            ProjectStatusReport.year == year,
            ProjectStatusReport.week_number.in_(weeks),
            ProjectStatusReport.pending_count == 0
        ).count()
        return round((completed / total * 100), 2) if total > 0 else 0

    # KPI 2-5 require manual input, return 0 for auto-calculation
    # Admin should use the upsert_score endpoint to input actual values
    return 0


def _calc_score(actual: float, kpi: KpiDefinition) -> float:
    """Calculate score based on actual value vs target/baseline.

    For most KPIs: higher is better (e.g., completion rate).
    For BOM error count (kpi id 4): lower is better (0 is target).
    """
    target = kpi.target_value if kpi.target_value is not None else 100
    baseline = kpi.baseline_value if kpi.baseline_value is not None else 0

    if kpi.id == 4:
        # BOM errors: 0 errors = 100, baseline errors = 0
        if actual <= target:
            return 100
        if actual >= baseline:
            return 0
        return round((baseline - actual) / (baseline - target) * 100, 2)

    # Standard: higher actual is better
    if actual >= target:
        return 100
    if actual <= baseline:
        return 0
    return round((actual - baseline) / (target - baseline) * 100, 2)
