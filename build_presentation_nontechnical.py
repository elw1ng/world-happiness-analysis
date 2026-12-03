from pathlib import Path
import build_presentation as base

ROOT = Path(__file__).resolve().parent
PAGES = ROOT / "happiness_presentation" / "pages"
text = base.text
shape = base.shape
line = base.line
content_page = base.content_page
SOURCE = base.SOURCE


def add(path, body):
    Path(path).write_text(Path(path).read_text(encoding="utf-8") + body, encoding="utf-8")


def bar(eid, x, y, width, value, maximum=1.0, color="$teal", height=20):
    filled = round(width * value / maximum)
    return "\n".join([
        shape(eid + "-track", [x, y, width, height], "#E4E0D7"),
        shape(eid + "-fill", [x, y, filled, height], color),
    ])

# 2 — Start with the meaning of the score and use everyday language.
p = PAGES / "02.page"
p.write_text(content_page(2, "Project overview", "One question, four simple steps", "I compared 1,502 country-year snapshots from 2015 to 2024."), encoding="utf-8")
add(p, f"""
{text('score-label', [48, 177, 225, 24], 'WHAT “HAPPINESS” MEANS HERE', 11, '$teal', True)}
{text('score', [48, 211, 225, 68], '0–10', 48, '$navy', True)}
{text('score-text', [48, 286, 215, 125], 'People rate their own lives.<br><br>A higher score means a more positive life evaluation.', 18, '$ink', line=1.3)}
{line('vertical', [294, 184, 1, 245], '$line')}
{text('step1-no', [335, 184, 45, 34], '01', 23, '$gold', True)}
{text('step1', [395, 181, 495, 45], '<strong>Prepare</strong> — make country names and missing data consistent', 19, '$ink')}
{line('step1-line', [335, 235, 555, 1])}
{text('step2-no', [335, 251, 45, 34], '02', 23, '$gold', True)}
{text('step2', [395, 248, 495, 45], '<strong>Explore</strong> — compare years, regions and six parts of life', 19, '$ink')}
{line('step2-line', [335, 302, 555, 1])}
{text('step3-no', [335, 318, 45, 34], '03', 23, '$gold', True)}
{text('step3', [395, 315, 495, 45], '<strong>Predict</strong> — learn from earlier years, then test on later ones', 19, '$ink')}
{line('step3-line', [335, 369, 555, 1])}
{text('step4-no', [335, 385, 45, 34], '04', 23, '$gold', True)}
{text('step4', [395, 382, 495, 55], '<strong>Explain</strong> — turn the findings into a clear story', 19, '$ink')}
{text('source', [48, 469, 820, 20], SOURCE, 9, '$muted')}
""")

# 3 — Remove technical cleaning jargon.
p = PAGES / "03.page"
p.write_text(content_page(3, "Data cleaning", "First, make the data fair to compare", "I checked the information carefully without throwing away incomplete country records."), encoding="utf-8")
add(p, f"""
{text('big-number', [48, 182, 245, 80], '1,502', 58, '$teal', True)}
{text('big-label', [48, 260, 245, 50], 'records kept for the analysis', 18, '$ink')}
{line('stat-rule', [48, 325, 235, 1], '$teal', 2)}
{text('small-stat', [48, 344, 245, 70], '<strong>10 years</strong> of reports<br><strong>0 duplicate</strong> country-year records', 17, '$ink', line=1.4)}
{line('vertical', [325, 184, 1, 235], '$line')}
{text('clean1-no', [367, 184, 45, 35], '01', 22, '$gold', True)}
{text('clean1', [424, 181, 465, 65], '<strong>One name for each place</strong><br>Older and newer country names were matched', 18, '$ink', line=1.3)}
{text('clean2-no', [367, 273, 45, 35], '02', 22, '$gold', True)}
{text('clean2', [424, 270, 465, 65], '<strong>Missing values made clear</strong><br>Gaps were marked instead of being treated as real zeros', 18, '$ink', line=1.3)}
{text('clean3-no', [367, 362, 45, 35], '03', 22, '$gold', True)}
{text('clean3', [424, 359, 465, 75], '<strong>No repeated records</strong><br>Each country appears only once per report year', 18, '$ink', line=1.3)}
{text('source', [48, 469, 820, 20], SOURCE, 9, '$muted')}
""")

# 7 — Replace correlation terminology with a visual explanation.
p = PAGES / "07.page"
p.write_text(content_page(7, "Visualization · relationships", "Strong social support goes with higher happiness", "Countries with higher scores in these areas also tend to report happier lives."), encoding="utf-8")
add(p, f"""
{text('takeaway-label', [48, 180, 230, 25], 'THE CLEAREST PATTERN', 11, '$teal', True)}
{text('takeaway', [48, 216, 230, 125], 'Having someone<br>to rely on matters<br>most in this data.', 26, '$navy', True, line=1.18)}
{line('takeaway-rule', [48, 358, 215, 1], '$teal', 2)}
{text('caution', [48, 380, 230, 65], 'These are patterns,<br><strong>not proof of causes</strong>.', 17, '$ink')}
{line('vertical', [308, 180, 1, 250], '$line')}
{text('factor1', [350, 180, 290, 28], 'Social support', 18, '$ink', True)}
{text('value1', [805, 180, 80, 28], '0.74', 18, '$navy', True, align='right')}
{bar('bar1', 350, 216, 535, 0.74)}
{text('factor2', [350, 251, 290, 28], 'Healthy life expectancy', 18, '$ink', True)}
{text('value2', [805, 251, 80, 28], '0.66', 18, '$navy', True, align='right')}
{bar('bar2', 350, 287, 535, 0.66)}
{text('factor3', [350, 322, 290, 28], 'Income per person', 18, '$ink', True)}
{text('value3', [805, 322, 80, 28], '0.63', 18, '$navy', True, align='right')}
{bar('bar3', 350, 358, 535, 0.63)}
{text('factor4', [350, 393, 290, 28], 'Freedom to make life choices', 18, '$ink', True)}
{text('value4', [805, 393, 80, 28], '0.58', 18, '$navy', True, align='right')}
{bar('bar4', 350, 429, 535, 0.58)}
{text('scale', [350, 457, 535, 18], '0 = no consistent relationship  ·  1 = perfect positive relationship', 10, '$muted')}
{text('source', [48, 482, 850, 18], SOURCE + ' Numbers summarize the strength of each relationship.', 9, '$muted')}
""")

# 8 — Explain predictive performance without MAE or R².
p = PAGES / "08.page"
p.write_text(content_page(8, "Modeling · testing the model", "Predictions were usually close to real scores", "The model learned from 2015–2022 and was tested on later reports it had not seen."), encoding="utf-8")
add(p, f"""
{text('question', [48, 177, 540, 35], 'How far off was a typical prediction?', 21, '$navy', True)}
{text('baseline-label', [48, 242, 275, 30], 'Simply guessing the average', 18, '$ink')}
{bar('baseline', 340, 244, 400, 0.966, 1.1, '#8C97A3', 24)}
{text('baseline-value', [760, 237, 150, 42], '0.97 points', 24, '$navy', True, align='right')}
{text('model-label', [48, 322, 275, 30], 'My best model', 18, '$ink', True)}
{bar('model', 340, 324, 400, 0.389, 1.1, '$teal', 24)}
{text('model-value', [760, 317, 150, 42], '0.39 points', 24, '$teal', True, align='right')}
{line('result-rule', [48, 389, 864, 1], '$line')}
{text('plain-result', [48, 412, 864, 43], '<strong>In plain terms:</strong> on a 0–10 scale, predictions were typically off by less than half a point.', 20, '$ink')}
{text('source', [48, 472, 850, 20], SOURCE + ' Test: 277 records from 2023–2024. Best tested model: Random Forest.', 9, '$muted')}
""")

# 9 — Translate feature importance into “clues” and combine minor factors.
p = PAGES / "09.page"
p.write_text(content_page(9, "Modeling · what it uses", "Social support is the model’s most useful clue", "The model also uses income, health, freedom, generosity and perceptions of corruption."), encoding="utf-8")
add(p, f"""
{text('big', [48, 176, 235, 68], '42%', 48, '$teal', True)}
{text('big-label', [48, 247, 230, 80], 'of the model’s useful<br>information comes from<br>social support', 18, '$ink', line=1.3)}
{line('big-rule', [48, 349, 215, 1], '$teal', 2)}
{text('caution', [48, 374, 230, 75], 'This does <strong>not</strong> mean social support creates 42% of happiness.', 17, '$ink', line=1.3)}
{line('vertical', [310, 180, 1, 258], '$line')}
{text('clue1', [352, 182, 290, 28], 'Social support', 19, '$ink', True)}
{bar('clue1-bar', 352, 220, 440, 42, 50)}
{text('clue1-value', [818, 187, 70, 35], '42%', 23, '$navy', True, align='right')}
{text('clue2', [352, 270, 290, 28], 'Income per person', 19, '$ink', True)}
{bar('clue2-bar', 352, 308, 440, 19, 50)}
{text('clue2-value', [818, 275, 70, 35], '19%', 23, '$navy', True, align='right')}
{text('clue3', [352, 358, 290, 28], 'Healthy life expectancy', 19, '$ink', True)}
{bar('clue3-bar', 352, 396, 440, 19, 50)}
{text('clue3-value', [818, 363, 70, 35], '19%', 23, '$navy', True, align='right')}
{text('other', [352, 439, 536, 26], 'The other three factors together: <strong>20%</strong>', 16, '$muted')}
{text('source', [48, 477, 850, 20], SOURCE + ' Percentages describe prediction, not real-world impact.', 9, '$muted')}
""")

# 10 — Finish with three memorable, non-technical messages.
p = PAGES / "10.page"
p.write_text(content_page(10, "Storytelling · conclusion", "Happiness is about more than money", dark=True), encoding="utf-8")
add(p, f"""
{text('answer', [48, 151, 535, 78], 'Income matters — but health,<br>freedom and people we can rely on<br>matter too.', 25, '$white', True, line=1.18)}
{line('answer-line', [48, 264, 535, 1], '$teal', 3)}
{text('conclusion1', [48, 288, 535, 45], '<strong>01</strong>  The world average changed very little.', 19, '$white')}
{text('conclusion2', [48, 344, 535, 45], '<strong>02</strong>  Large gaps between places remain.', 19, '$white')}
{text('conclusion3', [48, 396, 535, 58], '<strong>03</strong>  Six parts of life can predict happiness fairly well.', 19, '$white')}
{line('vertical', [627, 157, 1, 287], '#FFFFFF55')}
{text('limits-title', [668, 155, 235, 25], 'KEEP IN MIND', 12, '$gold', True)}
{text('limits', [668, 193, 240, 158], '• Not every country appears every year<br><br>• Each country counts equally<br><br>• Patterns do not prove causes', 16, '$white', line=1.25)}
{text('sources', [668, 374, 240, 80], 'DATA<br><a href="https://www.kaggle.com/datasets/yadiraespinoza/world-happiness-2015-2024">Kaggle dataset</a><br><a href="https://worldhappiness.report/">World Happiness Report</a>', 12, '$white', line=1.35)}
""")

print("Simplified non-technical presentation created")
