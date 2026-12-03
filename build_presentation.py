from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent
DECK = ROOT / "happiness_presentation"
PAGES = DECK / "pages"
MEDIA = DECK / "media"
PAGES.mkdir(parents=True, exist_ok=True)
MEDIA.mkdir(parents=True, exist_ok=True)
for image in (ROOT / "figures").glob("*.png"):
    shutil.copy2(image, MEDIA / image.name)

MAIN = """version: v2
title: What Makes Countries Happier? Global Well-Being, 2015–2024
size: [960, 540]
theme:
  colors:
    navy: "#183153"
    teal: "#0F9D8A"
    gold: "#F2B134"
    coral: "#E76F51"
    ink: "#202A35"
    muted: "#65717D"
    paper: "#F7F4ED"
    white: "#FFFFFF"
    line: "#D9D5CB"
  textStyles:
    title:
      fontSize: 34
      fontFamily: Arial
      color: "$navy"
      bold: true
      lineHeight: 1.1
    body:
      fontSize: 18
      fontFamily: Arial
      color: "$ink"
      lineHeight: 1.3
    small:
      fontSize: 11
      fontFamily: Arial
      color: "$muted"
      lineHeight: 1.2
pages:
"""
for i in range(1, 11):
    MAIN += f"  - pages/{i:02d}.page\n"
(DECK / "happiness_presentation.pptd").write_text(MAIN, encoding="utf-8")


def text(eid, bounds, value, size=18, color="$ink", bold=False, align="left", valign="top", line=1.2, wrap=True):
    value = value.replace("<br>", "\n")
    value = "\n".join(f"<p>{part}</p>" for part in value.split("\n") if part)
    lines = [
        f"  - elementId: {eid}",
        "    elementType: text",
        f"    bounds: [{', '.join(map(str, bounds))}]",
        "    content:",
        f"      fontFamily: Arial",
        f"      fontSize: {size}",
        f"      color: \"{color}\"",
        f"      bold: {str(bold).lower()}",
        f"      lineHeight: {line}",
        f"      wrap: {str(wrap).lower()}",
        f"      align: [{align}, {valign}]",
        "      text: |",
    ]
    lines += ["        " + line for line in value.splitlines()]
    return "\n".join(lines)


def shape(eid, bounds, color, kind="rect"):
    return f"""  - elementId: {eid}
    elementType: shape
    bounds: [{', '.join(map(str, bounds))}]
    shapeName: {kind}
    fill: {{type: solid, color: \"{color}\"}}"""


def line(eid, bounds, color="$line", width=1):
    points = "0,0 0,1" if bounds[3] > bounds[2] else "0,0 1,0"
    return f"""  - elementId: {eid}
    elementType: line
    bounds: [{', '.join(map(str, bounds))}]
    viewBox: [1, 1]
    points: \"{points}\"
    curve: sharp
    border: {{style: solid, width: {width}, color: \"{color}\"}}"""


def image(eid, bounds, src):
    return f"""  - elementId: {eid}
    elementType: image
    bounds: [{', '.join(map(str, bounds))}]
    src: media/{src}
    fit: {{mode: contain}}"""


SOURCE = 'Source: <a href="https://www.kaggle.com/datasets/yadiraespinoza/world-happiness-2015-2024">World Happiness 2015–2024, Kaggle</a>. Country averages; not population-weighted.'


def content_page(num, section, title_value, subtitle=None, dark=False):
    color = "$white" if dark else "$navy"
    bg = "$navy" if dark else "$paper"
    elements = [text("section", [48, 25, 420, 20], section.upper(), 11, "$teal", True, wrap=False),
                text("title", [48, 55, 864, 78], title_value, 34, color, True, line=1.08)]
    if subtitle:
        elements.append(text("subtitle", [48, 129, 864, 35], subtitle, 16, "$white" if dark else "$muted"))
    elements += [line("footer-rule", [48, 501, 864, 1], "#FFFFFF44" if dark else "$line"),
                 text("page", [872, 510, 40, 14], f"{num:02d} / 10", 10, "$white" if dark else "$muted", align="right", wrap=False)]
    return f"pageType: content\nbackground: {{type: solid, color: \"{bg}\"}}\nelements:\n" + "\n".join(elements) + "\n"


def add(path, body):
    Path(path).write_text(Path(path).read_text(encoding="utf-8") + body, encoding="utf-8")

# 1 — Cover
cover = f"""pageType: cover
background: {{type: solid, color: \"$paper\"}}
elements:
{shape('left-band', [0, 0, 20, 540], '$teal')}
{shape('gold-block', [760, 0, 200, 170], '$gold')}
{shape('navy-block', [845, 170, 115, 370], '$navy')}
{text('kicker', [64, 58, 620, 26], 'CISCO DATA SCIENCE ESSENTIALS WITH PYTHON', 13, '$teal', True, wrap=False)}
{text('title', [64, 124, 690, 155], 'What Makes<br>Countries Happier?', 49, '$navy', True, line=1.05)}
{text('subtitle', [64, 300, 650, 70], 'Global well-being, 2015–2024<br>A story about people, prosperity and prediction', 22, '$ink', line=1.25)}
{line('cover-line', [64, 398, 610, 1], '$teal', 3)}
{text('meta', [64, 422, 640, 55], 'OPEN-ENDED PROJECT  ·  KAGGLE DATA<br>1,502 country-year observations  ·  10 years', 14, '$muted', line=1.35)}
{text('page', [64, 505, 90, 15], '01 / 10', 10, '$muted', wrap=False)}
"""
(PAGES / "01.page").write_text(cover, encoding="utf-8")

# 2 — Research design
p = PAGES / "02.page"
p.write_text(content_page(2, "Project overview", "One question, four stages", "How closely can six social and economic indicators explain national happiness?"), encoding="utf-8")
add(p, f"""
{text('question', [48, 177, 185, 165], 'RESEARCH<br>QUESTION', 13, '$teal', True)}
{text('question-big', [48, 212, 205, 160], 'What patterns<br>matter most<br>for well-being?', 27, '$navy', True, line=1.12)}
{line('workflow-line', [282, 185, 1, 245], '$line')}
{text('step1-no', [320, 184, 50, 34], '01', 24, '$gold', True)}
{text('step1', [382, 181, 510, 45], '<strong>Clean</strong> — standardize names and handle missing values', 19, '$ink')}
{line('step1-line', [320, 235, 570, 1])}
{text('step2-no', [320, 251, 50, 34], '02', 24, '$gold', True)}
{text('step2', [382, 248, 510, 45], '<strong>Visualize</strong> — compare time, regions and six key factors', 19, '$ink')}
{line('step2-line', [320, 302, 570, 1])}
{text('step3-no', [320, 318, 50, 34], '03', 24, '$gold', True)}
{text('step3', [382, 315, 510, 45], '<strong>Model</strong> — train on 2015–2022; test on unseen 2023–2024', 19, '$ink')}
{line('step3-line', [320, 369, 570, 1])}
{text('step4-no', [320, 385, 50, 34], '04', 24, '$gold', True)}
{text('step4', [382, 382, 510, 60], '<strong>Tell the story</strong> — turn evidence into clear, cautious conclusions', 19, '$ink')}
{text('source', [48, 469, 820, 20], SOURCE, 9, '$muted')}
""")

# 3 — Cleaning
p = PAGES / "03.page"
p.write_text(content_page(3, "Data cleaning", "Trust the data before trusting the model", "All 1,502 observations were retained; problems were made explicit rather than silently deleted."), encoding="utf-8")
add(p, f"""
{text('big-number', [48, 182, 245, 80], '1,502', 58, '$teal', True)}
{text('big-label', [48, 260, 245, 50], 'rows before and after cleaning', 18, '$ink')}
{line('stat-rule', [48, 325, 235, 1], '$teal', 2)}
{text('small-stat', [48, 344, 245, 70], '<strong>0 duplicate</strong> country-year rows<br><strong>165</strong> standardized locations', 17, '$ink', line=1.4)}
{line('vertical', [325, 184, 1, 235], '$line')}
{text('clean1-no', [367, 184, 45, 35], '01', 22, '$gold', True)}
{text('clean1', [424, 181, 465, 65], '<strong>Consistent geography</strong><br>175 raw names → 165 standardized country or territory labels', 18, '$ink', line=1.3)}
{text('clean2-no', [367, 273, 45, 35], '02', 22, '$gold', True)}
{text('clean2', [424, 270, 465, 65], '<strong>Missing information</strong><br>3 missing regions filled; 50 sentinel zeros converted to missing', 18, '$ink', line=1.3)}
{text('clean3-no', [367, 362, 45, 35], '03', 22, '$gold', True)}
{text('clean3', [424, 359, 465, 75], '<strong>Leakage-safe preparation</strong><br>Median imputation happens inside each model pipeline', 18, '$ink', line=1.3)}
{text('source', [48, 469, 820, 20], SOURCE, 9, '$muted')}
""")

# 4 — Global trend
p = PAGES / "04.page"
p.write_text(content_page(4, "Visualization · time", "The global average barely moved"), encoding="utf-8")
add(p, f"""
{text('takeaway', [48, 165, 220, 130], '+0.16', 50, '$teal', True)}
{text('takeaway-label', [48, 235, 220, 70], 'points from 2015<br>to 2024', 19, '$ink')}
{line('takeaway-rule', [48, 317, 205, 1], '$teal', 2)}
{text('takeaway-body', [48, 337, 220, 105], 'The low point was <strong>2017</strong>. The high point was <strong>2022</strong>.<br><br>Overall: stability, not a steady rise.', 17, '$ink', line=1.3)}
{image('chart', [285, 143, 627, 315], '01_global_trend.png')}
{text('source', [48, 469, 850, 22], SOURCE + ' Mean of available country scores per year; coverage changes.', 9, '$muted')}
""")

# 5 — Regions
p = PAGES / "05.page"
p.write_text(content_page(5, "Visualization · geography", "Where people live still matters", "Regional averages in 2024 reveal a gap of just over three points."), encoding="utf-8")
add(p, f"""
{image('chart', [38, 161, 610, 296], '02_regions_2024.png')}
{line('vertical', [657, 176, 1, 260], '$line')}
{text('high-label', [692, 171, 220, 25], 'HIGHEST REGIONAL AVERAGE', 11, '$teal', True)}
{text('high', [692, 204, 220, 80], '6.93', 43, '$navy', True)}
{text('high-name', [692, 258, 220, 45], 'North America<br>and ANZ', 17, '$ink')}
{text('low-label', [692, 318, 220, 25], 'LOWEST REGIONAL AVERAGE', 11, '$coral', True)}
{text('low', [692, 349, 220, 54], '3.90', 37, '$navy', True)}
{text('low-name', [692, 401, 220, 28], 'South Asia', 17, '$ink')}
{text('source', [48, 469, 850, 22], SOURCE + ' 2024 regional means; unweighted.', 9, '$muted')}
""")

# 6 — Ukraine
p = PAGES / "06.page"
p.write_text(content_page(6, "Visualization · country story", "Ukraine: below average, but closer in 2024"), encoding="utf-8")
add(p, f"""
{text('rank-label', [48, 166, 225, 25], '2024 POSITION', 11, '$teal', True)}
{text('rank', [48, 198, 225, 62], '102 / 140', 41, '$navy', True)}
{text('score-label', [48, 286, 225, 25], 'HAPPINESS SCORE', 11, '$teal', True)}
{text('score', [48, 317, 225, 60], '4.87', 41, '$navy', True)}
{text('change', [48, 383, 225, 50], '2015: 4.68<br>Change: <strong>+0.19</strong>', 17, '$ink', line=1.35)}
{image('chart', [292, 143, 620, 315], '05_ukraine_trend.png')}
{text('source', [48, 469, 850, 22], SOURCE + ' Ukraine and unweighted global country average.', 9, '$muted')}
""")

# 7 — Correlations
p = PAGES / "07.page"
p.write_text(content_page(7, "Visualization · relationships", "Social support has the strongest association"), encoding="utf-8")
add(p, f"""
{text('corr', [48, 166, 240, 65], 'r = 0.74', 43, '$teal', True)}
{text('corr-label', [48, 230, 225, 60], 'Social support and<br>happiness move together', 19, '$ink')}
{line('corr-rule', [48, 306, 210, 1], '$teal', 2)}
{text('others', [48, 328, 225, 105], '<strong>Health:</strong> r = 0.66<br><strong>GDP:</strong> r = 0.63<br><strong>Freedom:</strong> r = 0.58', 17, '$ink', line=1.4)}
{image('chart', [294, 143, 618, 315], '04_correlations.png')}
{text('source', [48, 465, 850, 30], SOURCE + ' Pearson correlations across pooled country-years. Association is not causation.', 9, '$muted')}
""")

# 8 — Modeling
p = PAGES / "08.page"
p.write_text(content_page(8, "Modeling · honest validation", "The best model predicts unseen years well", "Training: 1,225 rows (2015–2022)  ·  Testing: 277 rows (2023–2024)"), encoding="utf-8")
add(p, f"""
{text('metric1-label', [48, 175, 150, 22], 'BASELINE MAE', 11, '$muted', True)}
{text('metric1', [48, 203, 150, 45], '0.966', 32, '$navy', True)}
{text('metric2-label', [242, 175, 150, 22], 'LINEAR MAE', 11, '$muted', True)}
{text('metric2', [242, 203, 150, 45], '0.431', 32, '$navy', True)}
{text('metric3-label', [436, 175, 170, 22], 'RANDOM FOREST MAE', 11, '$teal', True)}
{text('metric3', [436, 203, 170, 45], '0.389', 32, '$teal', True)}
{text('r2', [672, 180, 240, 75], '<strong>R² = 0.770</strong><br>About 77% of test-set variation explained', 18, '$ink', line=1.3)}
{line('metrics-line', [48, 260, 864, 1], '$line')}
{image('chart', [82, 268, 800, 187], '06_model_predictions.png')}
{text('source', [48, 469, 850, 22], SOURCE + ' MAE: average absolute error on the 0–10 score; lower is better.', 9, '$muted')}
""")

# 9 — Feature importance
p = PAGES / "09.page"
p.write_text(content_page(9, "Modeling · interpretation", "The model relies most on social support"), encoding="utf-8")
add(p, f"""
{text('importance', [48, 166, 235, 65], '42%', 48, '$teal', True)}
{text('importance-label', [48, 231, 220, 65], 'of total random-forest<br>feature importance', 18, '$ink')}
{line('importance-rule', [48, 313, 210, 1], '$teal', 2)}
{text('meaning', [48, 334, 225, 106], 'GDP and health follow at about <strong>19% each</strong>.<br><br>This is predictive use, <strong>not proof of impact</strong>.', 17, '$ink', line=1.3)}
{image('chart', [294, 143, 618, 315], '07_feature_importance.png')}
{text('source', [48, 469, 850, 22], SOURCE + ' Impurity-based feature importance; values sum to 100%.', 9, '$muted')}
""")

# 10 — Conclusion
p = PAGES / "10.page"
p.write_text(content_page(10, "Storytelling · conclusion", "Happiness is more than income", dark=True), encoding="utf-8")
add(p, f"""
{text('answer', [48, 151, 535, 70], 'Social connection, health and prosperity<br>all travel with national well-being.', 25, '$white', True, line=1.2)}
{line('answer-line', [48, 239, 535, 1], '$teal', 3)}
{text('conclusion1', [48, 265, 535, 45], '<strong>01</strong>  The global country average stayed broadly stable.', 18, '$white')}
{text('conclusion2', [48, 317, 535, 45], '<strong>02</strong>  Regional and national gaps remain substantial.', 18, '$white')}
{text('conclusion3', [48, 369, 535, 60], '<strong>03</strong>  Six indicators predict new reports with MAE 0.389 and R² 0.770.', 18, '$white')}
{line('vertical', [627, 157, 1, 287], '#FFFFFF55')}
{text('limits-title', [668, 155, 235, 25], 'READ WITH CARE', 12, '$gold', True)}
{text('limits', [668, 193, 240, 158], '• Country coverage changes<br><br>• Averages ignore population size<br><br>• Correlation and importance do not prove causation', 16, '$white', line=1.25)}
{text('sources', [668, 374, 240, 80], 'DATA<br><a href="https://www.kaggle.com/datasets/yadiraespinoza/world-happiness-2015-2024">Kaggle dataset</a><br><a href="https://worldhappiness.report/">World Happiness Report</a>', 12, '$white', line=1.35)}
""")

print(DECK)
