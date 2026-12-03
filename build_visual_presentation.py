from pathlib import Path
import build_presentation as base

ROOT = Path(__file__).resolve().parent
PAGES = ROOT / "happiness_presentation" / "pages"
text, shape, line, image = base.text, base.shape, base.line, base.image
SOURCE = 'Data: <a href="https://www.kaggle.com/datasets/yadiraespinoza/world-happiness-2015-2024">World Happiness 2015–2024</a> · Unweighted country averages'


def add(path, body):
    Path(path).write_text(Path(path).read_text(encoding="utf-8") + body, encoding="utf-8")


def page(num, title_value, dark=False):
    bg = "$navy" if dark else "$paper"
    color = "$white" if dark else "$navy"
    return f"""pageType: content
background: {{type: solid, color: \"{bg}\"}}
elements:
{text('number', [48, 25, 60, 20], f'{num:02d}', 11, '$teal', True, wrap=False)}
{text('title', [48, 53, 864, 58], title_value, 31, color, True, wrap=False)}
{line('footer-rule', [48, 501, 864, 1], '#FFFFFF44' if dark else '$line')}
{text('page', [872, 510, 40, 14], f'{num:02d} / 10', 10, '$white' if dark else '$muted', align='right', wrap=False)}
"""


def source(path, extra=""):
    add(path, text('source', [48, 477, 850, 18], SOURCE + extra, 9, '$muted') + "\n")

# 1 — Visual cover
p = PAGES / "01.page"
p.write_text(f"""pageType: cover
background: {{type: solid, color: \"$paper\"}}
elements:
{shape('band', [0, 0, 20, 540], '$teal')}
{shape('gold', [760, 0, 200, 170], '$gold')}
{shape('navy', [845, 170, 115, 370], '$navy')}
{text('kicker', [64, 66, 620, 24], 'OPEN-ENDED DATA SCIENCE PROJECT', 12, '$teal', True, wrap=False)}
{text('title', [64, 142, 690, 150], 'What Makes<br>Countries Happier?', 48, '$navy', True, line=1.05)}
{text('years', [64, 330, 650, 55], '2015—2024', 28, '$ink')}
{line('cover-line', [64, 414, 610, 1], '$teal', 3)}
{text('meta', [64, 438, 640, 28], '1,502 observations  ·  6 indicators  ·  10 years', 14, '$muted', wrap=False)}
""", encoding="utf-8")

# 2 — Data and cleaning as a flow, not prose
p = PAGES / "02.page"
p.write_text(page(2, "From raw reports to comparable data"), encoding="utf-8")
add(p, f"""
{text('raw-big', [62, 159, 190, 70], '1,502', 48, '$navy', True, align='center')}
{text('raw-label', [62, 229, 190, 28], 'RAW RECORDS', 12, '$muted', True, align='center')}
{text('arrow1', [267, 186, 90, 40], '→', 34, '$gold', True, align='center')}
{text('names-big', [365, 159, 190, 70], '165', 48, '$navy', True, align='center')}
{text('names-label', [365, 229, 190, 28], 'MATCHED PLACES', 12, '$muted', True, align='center')}
{text('arrow2', [570, 186, 90, 40], '→', 34, '$gold', True, align='center')}
{text('clean-big', [680, 159, 190, 70], '1,502', 48, '$teal', True, align='center')}
{text('clean-label', [680, 229, 190, 28], 'CLEAN RECORDS', 12, '$teal', True, align='center')}
{line('flow-rule', [62, 296, 808, 1])}
{text('ten', [70, 330, 150, 55], '10', 38, '$navy', True, align='center')}
{text('years', [70, 389, 150, 24], 'YEARS', 11, '$muted', True, align='center')}
{text('six', [262, 330, 150, 55], '6', 38, '$navy', True, align='center')}
{text('indicators', [262, 389, 150, 24], 'INDICATORS', 11, '$muted', True, align='center')}
{text('zero', [454, 330, 150, 55], '0', 38, '$navy', True, align='center')}
{text('duplicates', [454, 389, 150, 24], 'DUPLICATES', 11, '$muted', True, align='center')}
{text('stages', [654, 337, 235, 85], 'CLEAN  →  EXPLORE<br>PREDICT  →  EXPLAIN', 17, '$teal', True, align='center', line=1.5)}
""")
source(p)

# 3 — Mean vs median
p = PAGES / "03.page"
p.write_text(page(3, "Two averages. Two different stories."), encoding="utf-8")
add(p, f"""
{image('chart', [40, 122, 690, 340], '09_mean_median_story.png')}
{text('median-change', [750, 165, 165, 60], '+0.57', 40, '$gold', True, align='right')}
{text('median-label', [750, 225, 165, 24], 'MEDIAN', 12, '$muted', True, align='right')}
{line('right-rule', [757, 275, 155, 1])}
{text('mean-change', [750, 305, 165, 60], '+0.16', 40, '$teal', True, align='right')}
{text('mean-label', [750, 365, 165, 24], 'MEAN', 12, '$muted', True, align='right')}
""")
source(p, ' · Change: 2015–2024')

# 4 — Distribution and matched-country robustness check
p = PAGES / "04.page"
p.write_text(page(4, "The lower tail holds back the mean"), encoding="utf-8")
add(p, f"""
{image('distribution', [55, 119, 850, 320], '10_distribution_shift.png')}
{text('matched', [90, 447, 780, 24], 'SAME 138 COUNTRIES:  MEDIAN +0.54   ·   MEAN +0.11', 15, '$navy', True, align='center')}
""")
source(p, ' · Solid = median; dashed = mean')

# 5 — Country movers
p = PAGES / "05.page"
p.write_text(page(5, "Most improved. Some fell sharply."), encoding="utf-8")
add(p, f"""
{image('changes', [40, 116, 660, 350], '11_country_changes.png')}
{text('up', [735, 164, 150, 60], '81 ↑', 42, '$teal', True, align='center')}
{text('up-label', [720, 225, 180, 25], 'IMPROVED', 12, '$muted', True, align='center')}
{line('movers-rule', [730, 282, 160, 1])}
{text('down', [735, 319, 150, 60], '57 ↓', 42, '$coral', True, align='center')}
{text('down-label', [720, 380, 180, 25], 'DECLINED', 12, '$muted', True, align='center')}
""")
source(p, ' · 138 matched countries')

# 6 — Regional divergence
p = PAGES / "06.page"
p.write_text(page(6, "Regional paths moved in opposite directions"), encoding="utf-8")
add(p, f"""
{image('regional-change', [35, 115, 685, 350], '12_regional_change.png')}
{text('cee', [742, 157, 170, 60], '+0.79', 39, '$teal', True, align='right')}
{text('cee-label', [720, 216, 192, 50], 'CENTRAL &<br>EASTERN EUROPE', 11, '$muted', True, align='right')}
{line('region-rule', [750, 288, 160, 1])}
{text('asia', [742, 322, 170, 60], '−0.57', 39, '$coral', True, align='right')}
{text('asia-label', [720, 381, 192, 25], 'SOUTH ASIA', 11, '$muted', True, align='right')}
{text('gap', [720, 427, 192, 25], '2024 GAP: 3.03 POINTS', 12, '$navy', True, align='right')}
""")
source(p, ' · Matched-country regional change')

# 7 — Ukraine
p = PAGES / "07.page"
p.write_text(page(7, "Ukraine: a partial recovery"), encoding="utf-8")
add(p, f"""
{image('ukraine', [278, 116, 634, 350], '05_ukraine_trend.png')}
{text('score', [48, 163, 210, 62], '4.68 → 4.87', 33, '$navy', True)}
{text('score-label', [48, 226, 210, 25], '2015 → 2024', 12, '$muted', True)}
{line('ukraine-rule', [48, 286, 200, 1], '$gold', 2)}
{text('rank', [48, 323, 210, 62], '102 / 140', 34, '$navy', True)}
{text('rank-label', [48, 387, 210, 25], '2024 RANK', 12, '$muted', True)}
""")
source(p)

# 8 — Two independent views of social support
p = PAGES / "08.page"
p.write_text(page(8, "Social support stands out — twice"), encoding="utf-8")
add(p, f"""
{text('left-label', [60, 119, 390, 24], 'MOVES WITH HAPPINESS', 12, '$teal', True, align='center')}
{text('right-label', [510, 119, 390, 24], 'USEFUL FOR PREDICTION', 12, '$teal', True, align='center')}
{image('correlations', [35, 146, 440, 300], '04_correlations.png')}
{image('importance', [485, 146, 440, 300], '07_feature_importance.png')}
{text('caution', [270, 450, 420, 22], 'ASSOCIATION  ≠  CAUSATION', 13, '$coral', True, align='center')}
""")
source(p)

# 9 — Modeling evidence
p = PAGES / "09.page"
p.write_text(page(9, "Tested on reports the model had not seen"), encoding="utf-8")
add(p, f"""
{text('train', [60, 124, 270, 30], 'TRAIN  2015—2022', 15, '$navy', True)}
{text('arrow', [343, 121, 80, 35], '→', 28, '$gold', True, align='center')}
{text('test', [433, 124, 270, 30], 'TEST  2023—2024', 15, '$teal', True)}
{image('predictions', [48, 175, 680, 275], '06_model_predictions.png')}
{text('error', [746, 209, 166, 65], '0.39', 47, '$teal', True, align='right')}
{text('error-label', [735, 278, 177, 55], 'TYPICAL ERROR<br>ON A 0–10 SCALE', 12, '$muted', True, align='right')}
{line('model-rule', [752, 355, 160, 1])}
{text('baseline', [746, 383, 166, 42], '0.97', 30, '$navy', True, align='right')}
{text('baseline-label', [725, 426, 187, 22], 'AVERAGE GUESS', 11, '$muted', True, align='right')}
""")
source(p, ' · 277 unseen test records')

# 10 — Five visual takeaways
p = PAGES / "10.page"
p.write_text(page(10, "Five findings to remember", dark=True), encoding="utf-8")
add(p, f"""
{text('n1', [60, 134, 155, 52], '+0.57', 34, '$gold', True)}
{text('l1', [235, 142, 250, 32], 'MEDIAN GAIN', 16, '$white', True)}
{line('r1', [60, 199, 425, 1], '#FFFFFF33')}
{text('n2', [60, 218, 155, 52], '138', 34, '$gold', True)}
{text('l2', [235, 226, 250, 32], 'MATCHED COUNTRIES', 16, '$white', True)}
{line('r2', [60, 283, 425, 1], '#FFFFFF33')}
{text('n3', [60, 302, 155, 52], '81 / 57', 34, '$gold', True)}
{text('l3', [235, 310, 250, 32], 'IMPROVED / DECLINED', 16, '$white', True)}
{line('r3', [60, 367, 425, 1], '#FFFFFF33')}
{text('n4', [60, 386, 155, 52], '+0.79', 34, '$gold', True)}
{text('l4', [235, 394, 250, 32], 'CENTRAL & EASTERN EUROPE', 14, '$white', True)}
{line('vertical', [526, 139, 1, 300], '#FFFFFF44')}
{text('n5', [580, 168, 300, 90], '0.39', 60, '$teal', True, align='center')}
{text('l5', [580, 259, 300, 32], 'TYPICAL MODEL ERROR', 16, '$white', True, align='center')}
{text('caution', [580, 338, 300, 75], 'PATTERNS<br>≠<br>CAUSES', 20, '$white', True, align='center', line=1.15)}
{text('sources', [60, 462, 800, 24], '<a href="https://www.kaggle.com/datasets/yadiraespinoza/world-happiness-2015-2024">Kaggle dataset</a>   ·   <a href="https://worldhappiness.report/">World Happiness Report</a>', 11, '$white')}
""")

print('Visual presentation created')
