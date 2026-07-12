import streamlit as st

from .GUI.Style import *
from .Agents import Orchestrator

st.set_page_config(**CONFIG)

class EduAgent:
    def __init__(self):
        self._orchestrator = Orchestrator()

    def _inject_style(self):
        st.markdown(STYLESHEET, unsafe_allow_html=True)

    def _init_session(self):
        defaults = {
            'messages':       [],
            'active_quiz':    None,
            'quiz_answers':   {},
            'quiz_submitted': False,
            'quiz_result':    None,
            'preview_mode':   False,
        }
        for k, v in defaults.items():
            if k not in st.session_state:
                st.session_state[k] = v

    def _new_chat(self):
        st.session_state.messages       = []
        st.session_state.active_quiz    = None
        st.session_state.quiz_answers   = {}
        st.session_state.quiz_submitted = False
        st.session_state.quiz_result    = None
        st.session_state.preview_mode   = False

    def _render_sidebar(self):
        with st.sidebar:
            st.markdown(sidebar(), unsafe_allow_html=True)
            st.divider()
            self._render_upload_section()
            st.divider()
            self._render_memory_section()
            st.divider()

            if st.button('New Chat', icon=':material/add:'):
                self._new_chat()
                st.rerun()

            if st.button('Delete Memory', icon=':material/delete:'):
                self._new_chat()
                self._orchestrator.delete_memory()
                st.session_state['_reset_uploader'] = not st.session_state.get('_reset_uploader', False)
                st.rerun()

    def _render_upload_section(self):
        st.markdown(section_label('Course Materials'), unsafe_allow_html=True)
        uploaded = st.file_uploader(
            'Upload PDF or TXT',
            type=['pdf', 'txt'],
            accept_multiple_files=True,
            label_visibility='collapsed',
            key=f'uploader_{st.session_state.get("_reset_uploader", False)}',
        )
        if uploaded:
            for f in uploaded:
                if st.button(f'Add {f.name}', key=f'ingest_{f.name}'):
                    with st.spinner(f'Processing {f.name}'):
                        try:
                            st.success(f'{self._orchestrator.ingest(f)} Chunks Indexed')
                        except Exception as e:
                            st.error(str(e))

        if (sources := self._orchestrator.sources()):
            st.markdown(
                section_label(f'Indexed — {self._orchestrator.chunk_count()} chunks'),
                unsafe_allow_html=True,
            )
            st.markdown(pills(sources), unsafe_allow_html=True)
        else:
            st.caption('No documents indexed yet.')

    def _render_memory_section(self):
        memory   = self._orchestrator.memory_summary()
        topics   = memory['topics']
        weakness = memory['weakness']
        quizzes  = memory['recent_quiz_history']
        plans    = memory['latest_plans']

        if topics:
            st.markdown(section_label('Topics'), unsafe_allow_html=True)
            st.markdown(pills(topics[:8]), unsafe_allow_html=True)
            st.divider()

        if weakness:
            st.markdown(section_label('Weakness'), unsafe_allow_html=True)
            for w in weakness:
                st.markdown(
                    memory_card(w['topic'], w['fail_count']),
                    unsafe_allow_html=True,
                )
            st.divider()

        if quizzes:
            st.markdown(section_label('Recent quizzes'), unsafe_allow_html=True)
            for qh in quizzes:
                self._render_quiz_card(qh)
            st.divider()

        if plans:
            st.markdown(section_label('Latest plans'), unsafe_allow_html=True)
            for plan in plans:
                self._render_plan_card(plan)

        if not topics and not weakness and not quizzes and not plans:
            st.markdown(section_label('No memory yet'), unsafe_allow_html=True)

    def _render_quiz_card(self, qh: dict):
        pct      = round(qh['score'] / qh['total'] * 100) if qh['total'] else 0
        row_id   = qh.get('id', qh['topic'])
        has_data = bool(qh.get('quiz_data'))

        card_col, btn_col = st.columns([4, 1])

        with card_col:
            st.markdown(
                quiz_history_card(qh['topic'], qh['score'], qh['total'], pct),
                unsafe_allow_html=True,
            )

        with btn_col:
            if has_data:
                st.markdown(replay_wrap_open(), unsafe_allow_html=True)
                if st.button('▶', key=f'replay_quiz_{row_id}',
                             help='Preview quiz results',
                             use_container_width=True):
                    self._replay_quiz(qh['quiz_data'])
                st.markdown(replay_wrap_close(), unsafe_allow_html=True)

    def _render_plan_card(self, plan: dict):
        days   = plan.get('duration_days', '?')
        title  = plan.get('title', 'Untitled Plan')
        row_id = plan.get('_db_id', title)

        card_col, btn_col = st.columns([4, 1])

        with card_col:
            st.markdown(
                plan_history_card(title, days),
                unsafe_allow_html=True,
            )

        with btn_col:
            st.markdown(replay_wrap_open(), unsafe_allow_html=True)
            if st.button('▶', key=f'replay_plan_{row_id}',
                         help='View this plan',
                         use_container_width=True):
                self._replay_plan(plan)
            st.markdown(replay_wrap_close(), unsafe_allow_html=True)

    def _replay_quiz(self, quiz_data: dict):
        self._new_chat()

        raw_quiz = quiz_data.get('quiz', quiz_data)
        result   = quiz_data.get('result')

        st.session_state.active_quiz    = raw_quiz
        st.session_state.quiz_submitted = True
        st.session_state.quiz_result    = result
        st.session_state.quiz_answers   = {}
        st.session_state.preview_mode   = True

        topic = raw_quiz.get('topic', 'Quiz')
        st.session_state.messages.append({
            'role':    'assistant',
            'content': f'Previewing quiz: <b>{topic}</b>.',
            'meta':    {'type': 'quiz_result'},
        })
        st.rerun()

    def _replay_plan(self, plan: dict):
        self._new_chat()

        plan_markdown = self._orchestrator.format_plan_md(plan)

        st.session_state.messages.append({
            'role':    'assistant',
            'content': plan_markdown,
            'meta':    {'type': 'plan', 'raw_plan': plan},
        })
        st.rerun()

    def _render_header(self):
        st.markdown(header(), unsafe_allow_html=True)

    def _render_suggestions(self):
        tips = self._orchestrator.suggestions()

        for col, (label, example) in zip(
            st.columns(3),
            [('Q & A', tips['question']), ('Study plan', tips['plan']), ('Quiz', tips['quiz'])],
        ):
            with col:
                st.markdown(suggestion_card(label, example), unsafe_allow_html=True)

        st.markdown('')

    def _render_chat_history(self):
        for msg in st.session_state.messages:
            if msg['role'] == 'user':
                st.markdown(user_message(msg['content']), unsafe_allow_html=True)
            else:
                mtype          = msg.get('meta', {}).get('type', 'question')
                label, b_class = BADGE_MAP.get(mtype, ('Response', 'badge-question'))
                st.markdown(
                    assistant_message(msg['content'], label, b_class),
                    unsafe_allow_html=True,
                )

    def _render_active_quiz(self):
        quiz = st.session_state.active_quiz
        if not quiz or st.session_state.quiz_submitted:
            return

        st.divider()
        st.markdown(quiz_header(quiz.get('topic', 'Quiz')), unsafe_allow_html=True)

        for q in quiz.get('questions', []):
            qid = str(q['id'])
            st.markdown(quiz_question(q['id'], q['question']), unsafe_allow_html=True)

            if q['type'] == 'mcq':
                opts   = q.get('options', {})
                choice = st.radio(
                    f'Q{q["id"]}',
                    options=list(opts.keys()),
                    format_func=lambda k, o=opts: f'{k}.  {o[k]}',
                    key=f'quiz_q_{qid}',
                    label_visibility='collapsed',
                )
                st.session_state.quiz_answers[qid] = choice
            else:
                ans = st.text_area(
                    f'Q{q["id"]}',
                    key=f'quiz_sa_{qid}',
                    height=80,
                    placeholder='Type your answer...',
                    label_visibility='collapsed',
                )
                st.session_state.quiz_answers[qid] = ans

        col_a, col_b, _ = st.columns([1, 1, 6])

        with col_a:
            if st.button('Submit', type='primary'):
                result = self._orchestrator.score_quiz(quiz, st.session_state.quiz_answers)
                st.session_state.quiz_result    = result
                st.session_state.quiz_submitted = True
                st.rerun()

        with col_b:
            if st.button('Cancel'):
                st.session_state.active_quiz    = None
                st.session_state.quiz_answers   = {}
                st.session_state.quiz_submitted = False
                st.rerun()

    def _render_quiz_result(self):
        if not st.session_state.quiz_submitted or not st.session_state.quiz_result:
            return

        result  = st.session_state.quiz_result
        pct     = result['percent']
        preview = st.session_state.get('preview_mode', False)

        st.divider()

        if preview:
            st.info('Read-only — this is a log of a previously submitted quiz.')

        c1, c2 = st.columns(2)
        c1.metric('Score',   f'{result["score"]} / {result["total"]}')
        c2.metric('Percent', f'{pct}%')

        for r in result.get('results', []):
            st.markdown(quiz_result_row(r), unsafe_allow_html=True)

        if not preview:
            if st.button('Continue'):
                st.session_state.active_quiz    = None
                st.session_state.quiz_answers   = {}
                st.session_state.quiz_submitted = False
                st.session_state.quiz_result    = None
                st.rerun()

    def _handle_input(self):
        quiz_in_progress = bool(st.session_state.active_quiz) and not st.session_state.quiz_submitted
        is_preview       = st.session_state.get('preview_mode', False)

        user_input = st.chat_input(
            placeholder='Ask a question, create a study plan, or start a quiz...',
            disabled=quiz_in_progress or is_preview,
        )
        if not user_input:
            return

        st.session_state.messages.append({'role': 'user', 'content': user_input})

        with st.spinner('Thinking...'):
            response = self._orchestrator.process(user_input, st.session_state.messages[:-1])

        if response.get('type', 'question') == 'quiz':
            quiz_dict = response.get('quiz', {})
            st.session_state.active_quiz    = quiz_dict
            st.session_state.quiz_answers   = {}
            st.session_state.quiz_submitted = False
            st.session_state.quiz_result    = None
            st.session_state.preview_mode   = False
            display = (
                f'Generated a {quiz_dict.get("topic", "")} quiz '
                f'with {len(quiz_dict.get("questions", []))} questions.'
            )
        else:
            display = response.get('content', '')

        st.session_state.messages.append({
            'role':    'assistant',
            'content': display,
            'meta':    response,
        })
        st.rerun()

    def run(self):
        self._inject_style()
        self._init_session()
        self._render_sidebar()
        # self._render_header()

        if not st.session_state.messages:
            self._render_suggestions()

        self._render_chat_history()
        self._render_active_quiz()
        self._render_quiz_result()
        self._handle_input()

    @staticmethod
    def start():
        app = EduAgent()
        app.run()
