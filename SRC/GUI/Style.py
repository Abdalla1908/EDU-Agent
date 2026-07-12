CONFIG = dict(
    page_title='EduAgent - Study Assistant',
    page_icon=None,
    layout='wide',
    initial_sidebar_state='expanded',
)

BADGE_MAP = {
    'question':          ('Q&A',        'badge-question'),
    'plan':  ('Study Plan', 'badge-plan'),
    'quiz':        ('Quiz',       'badge-quiz'),
    'quiz_result': ('Result',     'badge-question'),
    'error':       ('Error',      'badge-error'),
}

STYLESHEET = '''
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

*, *::before, *::after {
    box-sizing: border-box;
}

html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif;
    background-color: #0d1117;
    color: #c9d1d9;
}

:root {
    --bg-base:        #0d1117;
    --bg-surface:     #161b22;
    --bg-elevated:    #1c2330;
    --bg-hover:       #21293a;
    --border:         rgba(99, 130, 174, 0.12);
    --border-bright:  rgba(99, 130, 174, 0.25);
    --accent:         #3b82f6;
    --accent-dim:     #1e3a5f;
    --accent-glow:    rgba(59, 130, 246, 0.15);
    --text-primary:   #e6edf3;
    --text-secondary: #8b949e;
    --text-muted:     #484f58;
    --success:        #238636;
    --success-dim:    #0d2818;
    --danger:         #b91c1c;
    --danger-dim:     #2d0f0f;
    --warn:           #d97706;
    --black:          #050505;
    --radius-sm:      6px;
    --radius-md:      10px;
    --radius-lg:      16px;
    --transition:     180ms cubic-bezier(0.4, 0, 0.2, 1);
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: var(--border-bright); border-radius: 99px; }

[data-testid="stAppDeployButton"], 
    [data-testid="stHeaderActionButton"],
    [data-testid="stMainMenu"] {
        display: none !important;
}

/* ── Header ── */
.edu-header {
    background: linear-gradient(135deg, #111827 0%, #1a2540 60%, #1e3050 100%);
    border: 1px solid var(--border-bright);
    border-radius: var(--radius-lg);
    padding: 28px 32px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
    animation: fadeSlideDown 0.4s ease both;
}
.edu-header::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(59,130,246,0.4), transparent);
}
.edu-header h1 {
    font-size: 1.75rem;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: -0.02em;
    margin: 0 0 4px 0;
}
.edu-header p {
    color: var(--text-secondary);
    font-size: 0.9rem;
    margin: 0;
    font-weight: 300;
}

/* ── Tip cards ── */
.tip-card {
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 16px 18px;
    transition: border-color var(--transition), transform var(--transition);
    animation: fadeSlideUp 0.5s ease both;
}
.tip-card:hover {
    border-color: var(--accent);
    transform: translateY(-2px);
}
.tip-label {
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: var(--accent);
    margin-bottom: 6px;
}
.tip-text {
    font-size: 0.85rem;
    color: var(--text-secondary);
    font-family: 'JetBrains Mono', monospace;
}

/* ── Chat messages ── */
.msg-user {
    background: var(--accent-dim);
    border: 1px solid rgba(59,130,246,0.2);
    color: #dbeafe;
    border-radius: 14px 14px 3px 14px;
    padding: 12px 16px;
    margin: 8px 0 8px 18%;
    font-size: 0.9rem;
    line-height: 1.65;
    animation: fadeSlideLeft 0.25s ease both;
}
.msg-assistant {
    background: var(--bg-surface);
    border: 1px solid var(--border);
    color: var(--text-secondary);
    border-radius: 14px 14px 14px 3px;
    padding: 12px 16px;
    margin: 8px 18% 8px 0;
    font-size: 0.9rem;
    line-height: 1.65;
    animation: fadeSlideRight 0.25s ease both;
}

/* ── Intent badges ── */
.intent-badge {
    display: inline-block;
    font-size: 0.65rem;
    font-weight: 600;
    padding: 2px 8px;
    border-radius: 99px;
    margin-bottom: 7px;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    font-family: 'JetBrains Mono', monospace;
}
.badge-question          { background: rgba(59,130,246,0.15); color: #93c5fd; border: 1px solid rgba(59,130,246,0.25); }
.badge-plan  { background: rgba(35,134,54,0.15);  color: #86efac; border: 1px solid rgba(35,134,54,0.25); }
.badge-quiz        { background: rgba(124,58,237,0.15); color: #c4b5fd; border: 1px solid rgba(124,58,237,0.25); }
.badge-error       { background: rgba(185,28,28,0.15);  color: #fca5a5; border: 1px solid rgba(185,28,28,0.25); }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: var(--bg-surface) !important;
    border-right: 1px solid var(--border) !important;
}
.sidebar-title {
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--text-primary);
    letter-spacing: 0.05em;
}
.sidebar-caption {
    font-size: 1rem;
    color: var(--text-muted);
    margin-bottom: 4px;
}
.section-label {
    font-size: 0.7rem;
    font-weight: 600;
    letter-spacing: 0.09em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin: 16px 0 8px 0;
}

/* ── Memory cards ── */
.mem-card {
    background: var(--bg-elevated);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 10px 12px;
    margin-bottom: 6px;
    font-size: 0.82rem;
    color: var(--text-secondary);
    transition: border-color var(--transition);
}
.mem-card:hover { border-color: var(--border-bright); }
.mem-card strong { color: var(--text-primary); font-weight: 500; }

.pill {
    display: inline-block;
    background: var(--accent-dim);
    border: 1px solid rgba(59,130,246,0.2);
    color: #93c5fd;
    border-radius: 99px;
    padding: 2px 10px;
    font-size: 0.75rem;
    margin: 2px 3px 2px 0;
    font-weight: 400;
    transition: border-color var(--transition);
}
.pill:hover { border-color: var(--accent); }

/* ── Quiz cards ── */
.quiz-header {
    font-size: 1rem;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 16px;
    padding-bottom: 10px;
    border-bottom: 1px solid var(--border);
}
.quiz-question {
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: var(--radius-md);
    padding: 14px 16px;
    margin-bottom: 14px;
    color: var(--text-secondary);
    font-size: 0.88rem;
    line-height: 1.6;
    transition: border-color var(--transition);
}
.quiz-question:hover { border-color: var(--border-bright); border-left-color: var(--accent); }
.quiz-correct   { border-left-color: #238636 !important; background: var(--success-dim) !important; }
.quiz-incorrect { border-left-color: #b91c1c !important; background: var(--danger-dim)  !important; }

/* ── Score metric ── */
.score-block {
    background: var(--bg-surface);
    border: 1px solid var(--border);
    border-radius: var(--radius-md);
    padding: 20px;
    text-align: center;
}
.score-value {
    font-size: 2rem;
    font-weight: 700;
    color: var(--text-primary);
    font-family: 'JetBrains Mono', monospace;
}
.score-label {
    font-size: 0.75rem;
    color: var(--text-muted);
    text-transform: uppercase;
    letter-spacing: 0.07em;
    margin-top: 4px;
}

/* ── Replay button layout helpers ── */
[data-testid="stHorizontalBlock"] { align-items: stretch; }
.replay-wrap > div > button { height: 100% !important; min-height: 60px; }

/* ── Divider ── */
hr { border-color: var(--border) !important; margin: 16px 0 !important; }

/* ── Streamlit overrides ── */
.stChatInput > div {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border-bright) !important;
    border-radius: var(--radius-md) !important;
    transition: border-color var(--transition) !important;
}
.stChatInput > div:focus-within {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 3px var(--accent-glow) !important;
}
.stChatInput textarea {
    background: var(--bg-surface) !important;
}
.stButton > button {
    background: var(--bg-elevated) !important;
    border: 1px solid var(--border-bright) !important;
    color: var(--text-secondary) !important;
    border-radius: var(--radius-sm) !important;
    font-family: 'Outfit', sans-serif !important;
    font-size: 0.85rem !important;
    font-weight: 500 !important;
    transition: all var(--transition) !important;
    padding: 6px 14px !important;
}
.stButton > button:hover {
    background: var(--bg-hover) !important;
    border-color: var(--accent) !important;
    color: var(--text-primary) !important;
}
.stButton > button[kind="primary"] {
    background: var(--accent) !important;
    border-color: var(--accent) !important;
    color: #fff !important;
}
.stButton > button[kind="primary"]:hover {
    background: #2563eb !important;
    border-color: #2563eb !important;
}
.stRadio > label { color: var(--text-secondary) !important; font-size: 0.88rem !important; }
.stTextArea textarea {
    background: var(--bg-elevated) !important;
    border: 1px solid var(--border) !important;
    color: var(--text-primary) !important;
    border-radius: var(--radius-sm) !important;
    font-family: 'Outfit', sans-serif !important;
    font-size: 0.88rem !important;
    transition: border-color var(--transition) !important;
}
.stTextArea textarea:focus {
    border-color: var(--accent) !important;
    box-shadow: 0 0 0 2px var(--accent-glow) !important;
}
.stFileUploader > div {
    background: var(--bg-elevated) !important;
    border: 1px dashed var(--border-bright) !important;
    border-radius: var(--radius-md) !important;
}
[data-testid="stFileUploader"] {
    display: flex;
    flex-direction: column;
    align-items: center;
}
[data-testid="stFileUploaderDropzone"] {
    width: 250px !important;
    margin: 0 auto !important;
}
.stSpinner > div { color: var(--accent) !important; }
div[data-testid="metric-container"] {
    background: var(--bg-surface) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-md) !important;
    padding: 16px !important;
}

/* ── Animations ── */
@keyframes fadeSlideDown {
    from { opacity: 0; transform: translateY(-10px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes fadeSlideUp {
    from { opacity: 0; transform: translateY(8px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes fadeSlideLeft {
    from { opacity: 0; transform: translateX(10px); }
    to   { opacity: 1; transform: translateX(0); }
}
@keyframes fadeSlideRight {
    from { opacity: 0; transform: translateX(-10px); }
    to   { opacity: 1; transform: translateX(0); }
}
</style>
'''

def header() -> str:
    return (
        '<div class="edu-header">'
        '<h1>EduAgent</h1>'
        '<p>Ask questions  ·  Get study plans  ·  Take quizzes</p>'
        '</div>'
    )

def sidebar():
    return  (
        '<div style="display:flex; align-items:baseline; gap:10px; padding:0.5rem 0;">'
            '<span class="sidebar-title">EduAgent</span>'
            '<span class="sidebar-caption">AI Study Assistant</span>'
        '</div>'
    )

def section_label(text: str) -> str:
    return f'<p class="section-label">{text}</p>'

def pills(items: list[str]) -> str:
    return ''.join(f'<span class="pill">{item}</span>' for item in items)

def suggestion_card(label: str, text: str) -> str:
    return (
        f'<div class="tip-card">'
        f'<div class="tip-label">{label}</div>'
        f'<div class="tip-text">{text}</div>'
        f'</div>'
    )

def user_message(content: str) -> str:
    return f'<div class="msg-user">{content}</div>'

def assistant_message(content: str, badge_label: str, badge_class: str) -> str:
    return (
        f'<div class="msg-assistant">'
        f'<span class="intent-badge {badge_class}">{badge_label}</span><br>'
        f'{content}'
        f'</div>'
    )

def quiz_header(topic: str) -> str:
    return f'<p class="quiz-header">{topic}</p>'

def quiz_question(number: int, question: str, extra_class: str = '') -> str:
    cls = f'quiz-question {extra_class}'.strip()
    return (
        f'<div class="{cls}">'
        f'<strong>Q{number}.</strong> {question}'
        f'</div>'
    )

def quiz_result_row(r: dict) -> str:
    cls  = 'quiz-correct' if r['correct'] else 'quiz-incorrect'
    mark = 'Correct' if r['correct'] else 'Wrong'
    note = (
        f'<br><em>Grading Note:</em> {r["grading_note"]}'
        if r.get('grading_note') else ''
    )
    return (
        f'<div class="quiz-question {cls}">'
        f'<strong>[{mark}]  Q{r["id"]}.</strong> {r["question"]}<br>'
        f'<em>Your answer:</em> {r["your_answer"]}<br>'
        f'<em>Explanation:</em> {r["explanation"]}'
        f'{note}'
        f'</div>'
    )

def memory_card(topic: str, fail_count: int) -> str:
    return (
        f'<div class="mem-card">'
        f'<strong>{topic}</strong>'
        f' &nbsp; failed {fail_count}x'
        f'</div>'
    )

def quiz_history_card(topic: str, score: int, total: int, pct: int) -> str:
    color = '#238636' if pct >= 60 else '#b91c1c'
    return (
        f'<div class="mem-card">'
        f'<strong>{topic}</strong><br>'
        f'<span style="color:{color};font-family:\'JetBrains Mono\',monospace;font-size:0.8rem">'
        f'{score}/{total} &nbsp;{pct}%'
        f'</span>'
        f'</div>'
    )

def plan_history_card(title: str, days) -> str:
    return (
        f'<div class="mem-card">'
        f'<strong>{title}</strong><br>'
        f'<span style="color:#8b949e;font-size:0.8rem">{days} days</span>'
        f'</div>'
    )

def replay_wrap_open() -> str:
    return '<div class="replay-wrap">'

def replay_wrap_close() -> str:
    return '</div>'

