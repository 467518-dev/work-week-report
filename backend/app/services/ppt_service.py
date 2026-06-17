import os
import tempfile
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.shapes import MSO_SHAPE_TYPE
from sqlalchemy.orm import Session
from app.config import settings
from app.models.project import Project, ProjectStatusReport

# Template placeholder keys — update these to match your PPT template
PLACEHOLDER_MAP = {
    "project_name": "E3灯泡机项目",
    "start_date": "2025-12-17",
    "end_date_1": "2026-04-10",
    "end_date_2": "2026-05-15",
    "end_date_3": "2026-06-30",
    "end_date_4": "2026-07-10",
    "completed_count": "22",
    "in_progress_count": "23",
}


def _replace_placeholders(text: str, project: Project, report: ProjectStatusReport = None) -> str:
    """Replace template placeholders with project data using a mapping table."""
    if not text:
        return text

    replacements = {
        PLACEHOLDER_MAP["project_name"]: project.name or "",
    }
    if project.start_date:
        replacements[PLACEHOLDER_MAP["start_date"]] = str(project.start_date)
    if project.end_date:
        for key in ("end_date_1", "end_date_2", "end_date_3", "end_date_4"):
            replacements[PLACEHOLDER_MAP[key]] = str(project.end_date)
    if report:
        replacements[PLACEHOLDER_MAP["completed_count"]] = str(report.completed_count or 0)
        replacements[PLACEHOLDER_MAP["in_progress_count"]] = str(report.in_progress_count or 0)

    # Sort by length descending to avoid partial replacements
    for old, new in sorted(replacements.items(), key=lambda x: -len(x[0])):
        text = text.replace(old, new)

    return text


def generate_ppt(year: int, week_number: int, db: Session) -> str:
    template_path = str(settings.PPT_TEMPLATE_PATH)
    if not os.path.exists(template_path):
        raise FileNotFoundError(f"PPT模板不存在: {template_path}")

    template_prs = Presentation(template_path)
    if not template_prs.slides:
        raise ValueError("模板中无幻灯片")

    template_slide = template_prs.slides[0]
    shapes_data = []
    for shape in template_slide.shapes:
        info = {"name": shape.name, "left": shape.left, "top": shape.top,
                "width": shape.width, "height": shape.height,
                "is_picture": (shape.shape_type == MSO_SHAPE_TYPE.PICTURE)}
        if shape.has_text_frame:
            texts = []
            for para in shape.text_frame.paragraphs:
                runs_text = [{"text": run.text, "size": run.font.size,
                              "bold": run.font.bold} for run in para.runs]
                texts.append(runs_text)
            info["texts"] = texts
        if info["is_picture"]:
            try:
                info["image_blob"] = shape.image.blob
            except Exception:
                info["image_blob"] = None
        shapes_data.append(info)

    output_prs = Presentation()
    blank_layout = output_prs.slide_layouts[6]

    now = f"{year}年第{week_number}周"
    projects = db.query(Project).filter(
        Project.status.in_(["active", "completed"])
    ).all()

    if not projects:
        slide = output_prs.slides.add_slide(blank_layout)
        txBox = slide.shapes.add_textbox(Inches(2), Inches(2), Inches(6), Inches(1))
        tf = txBox.text_frame
        tf.text = f"{now}\n暂无项目状态数据"

    for project in projects:
        report = db.query(ProjectStatusReport).filter(
            ProjectStatusReport.project_id == project.id,
            ProjectStatusReport.year == year,
            ProjectStatusReport.week_number == week_number,
        ).first()

        slide = output_prs.slides.add_slide(blank_layout)
        for sd in shapes_data:
            if sd["is_picture"]:
                if report and report.screenshot_path and os.path.exists(report.screenshot_path):
                    slide.shapes.add_picture(report.screenshot_path, sd["left"],
                                              sd["top"], sd["width"], sd["height"])
                elif sd.get("image_blob"):
                    tmp = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
                    tmp.write(sd["image_blob"])
                    tmp.close()
                    slide.shapes.add_picture(tmp.name, sd["left"], sd["top"],
                                             sd["width"], sd["height"])
                    os.unlink(tmp.name)
            else:
                shape = slide.shapes.add_shape(1, sd["left"], sd["top"],
                                               sd["width"], sd["height"])
                tf = shape.text_frame
                tf.word_wrap = True
                new_texts = sd.get("texts", [])
                if new_texts:
                    for pi, runs_data in enumerate(new_texts):
                        p = tf.paragraphs[0] if pi == 0 else tf.add_paragraph()
                        for run_data in runs_data:
                            run = p.add_run()
                            text = run_data.get("text", "")
                            text = _replace_placeholders(text, project, report)
                            run.text = text
                            if run_data.get("size"):
                                run.font.size = run_data["size"]
                            if run_data.get("bold"):
                                run.font.bold = run_data["bold"]

    filename = f"项目状态报告_{year}_W{week_number:02d}.pptx"
    export_dir = os.path.join(str(settings.EXPORT_DIR), "ppt")
    os.makedirs(export_dir, exist_ok=True)
    filepath = os.path.join(export_dir, filename)
    output_prs.save(filepath)
    return filepath
