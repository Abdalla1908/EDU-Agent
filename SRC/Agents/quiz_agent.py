import json

from ..Client import Client
from ..Knowledge import RAGPipeline, Memory

SYSTEM_PROMPT = '''You are an expert educator who creates high-quality practice quizzes.

Generate a quiz as a JSON object with this structure:
{
  "topic": "string",
  "questions": [
    {
      "id": 1,
      "type": "mcq",
      "question": "string",
      "options": {"A": "...", "B": "...", "C": "...", "D": "..."},
      "answer": "A",
      "explanation": "string"
    },
    {
      "id": 2,
      "type": "short_answer",
      "question": "string",
      "answer": "string",
      "explanation": "string"
    }
  ]
}

Rules for Quiz Size:
- Read the Student Message carefully to check if they hinted at a specific quiz size or length.
- Default to a total of 5 questions (3 MCQ and 2 short answer) if the user didn't hint at a size or asked for a small quiz.
- Scale up to a total of 10 questions (6 MCQ and 4 short answer) if the user explicitly asks for a long, large, comprehensive, or bigger quiz.

General Rules:
- Questions must be directly based on the provided document excerpts.
- MCQ distractors must be plausible, not obviously wrong.
- Output ONLY valid JSON. No text outside the JSON.
'''

GRADER_PROMPT = '''You are an expert educator grading short-answer quiz responses.
Compare the student's given answer against the expected answer. Be fair: if they grasp the core concept, mark it true.

Return ONLY a JSON object mapping the question ID string to a grading object containing "is_correct" (boolean) and a short "note" (string).

Example Output:
{
  "2": {"is_correct": true, "note": "Spot on response."},
  "4": {"is_correct": false, "note": "Missed the key concept of memory safety."}
}
'''

class QuizAgent:
    def __init__(self, rag: RAGPipeline, memory: Memory, client: Client):
        self._rag    = rag
        self._memory = memory
        self._client = client

    def run(self, user_message: str, session_messages: list[dict], keys: str) -> dict:
        chunks   = self._rag.retrieve(keys, top_k=5)
        context  = self._rag.format_context(chunks)
        history  = self._memory.build_history(session_messages)
        memory   = self._memory.get_summary()
        weakness = ', '.join(a['topic'] for a in memory['weakness']) or 'none'

        user_turn = f'''
[Student Weak Areas — prioritize questions on these (only if related)]
{weakness}

[Conversation History]
{history}

[Relevant Document Excerpts (use it if related)]
{context}

[Request]
Generate a quiz on the topic: "{keys}"
Student message: {user_message}
'''
        raw = self._client.ask(system=SYSTEM_PROMPT, user=user_turn, max_tokens=2500)
        return json.loads(raw.strip().lstrip('```json').lstrip('```').rstrip('```').strip())

    def score(self, quiz: dict, user_answers: dict) -> dict:
        results, correct = [], 0
        short_answers    = []

        for q in quiz.get('questions', []):
            qid      = str(q['id'])
            expected = str(q['answer']).strip()
            given    = str(user_answers.get(qid, '')).strip()

            if q['type'] == 'mcq':
                is_correct = given.upper() == expected.upper()
                results.append({
                    'id':          q['id'],
                    'question':    q['question'],
                    'your_answer': user_answers.get(qid, '(not answered)'),
                    'correct':     is_correct,
                    'explanation': q.get('explanation', ''),
                })
                if is_correct:
                    correct += 1
            else:
                short_answers.append({
                    'id': qid,
                    'question': q['question'],
                    'expected': expected,
                    'given': given if given else '(not answered)'
                })

        if short_answers:
            grader_user_turn = f"Grade the following responses:\n{json.dumps(short_answers, indent=2)}"
            
            raw_grade = self._client.ask(system=GRADER_PROMPT, user=grader_user_turn, max_tokens=1500)
            grades_dict = json.loads(raw_grade.strip().lstrip('```json').lstrip('```').rstrip('```').strip())

            for sa in short_answers:
                qid = sa['id']
                original_q = next(q for q in quiz['questions'] if str(q['id']) == qid)
                
                grade_info = grades_dict.get(qid, {'is_correct': False, 'note': 'Could not verify answer automatically.'})
                is_correct = grade_info.get('is_correct', False)
                note = grade_info.get('note', '')

                if is_correct:
                    correct += 1

                results.append({
                    'id':           original_q['id'],
                    'question':     original_q['question'],
                    'your_answer':  user_answers.get(qid, '(not answered)'),
                    'correct':      is_correct,
                    'grading_note': note,
                    'explanation':  original_q.get('explanation', '').strip(),
                })

        results.sort(key=lambda x: x['id'])

        total = len(quiz.get('questions', []))
        topic = quiz.get('topic', 'Unknown')

        return {
            'topic':   topic,
            'score':   correct,
            'total':   total,
            'percent': round((correct / total * 100) if total else 0, 1),
            'results': results,
        }
