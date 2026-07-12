import json

from ..Client import Client
from ..Knowledge import Memory

SYSTEM_PROMPT = '''You are a study assistant. Based on the student's memory profile, generate 3 short, specific, actionable suggestion strings.

Return ONLY a JSON object with exactly these keys:
{
  "question":   "string",
  "plan": "string",
  "quiz": "string"
}


Rules:
- Each string is a ready-to-send chat message, written as if the student typed it.
- Make them specific to the student's topics, weak areas, and history — not generic.
- If memory is empty, fall back to reasonable generic examples.
- "question"   → a question asking to explain a concept  (e.g. "Explain backpropagation to me")
- "plan"       → a study plan request                    (e.g. "Create a 5-day plan for CNNs")
- "quiz"       → a quiz request                          (e.g. "Quiz me on gradient descent")
- Output ONLY valid JSON. No text outside the JSON.
'''

class SuggestAgent:
    def __init__(self, memory: Memory, client: Client):
        self._memory = memory
        self._client = client

    def run(self) -> dict:
        memory   = self._memory.get_summary()
        topics   = ', '.join(memory['topics'][:6]) or 'none yet'
        weakness = ', '.join(a['topic'] for a in memory['weakness']) or 'none'
        recent   = ', '.join(q['topic'] for q in memory['recent_quiz_history'][:3]) or 'none'

        user_turn = f'''
[Student Memory Profile]
Topics studied: {topics}
Weak areas:     {weakness}
Recent quizzes: {recent}

Generate 3 suggestion strings tailored to this student.
'''
        raw = self._client.ask(system=SYSTEM_PROMPT, user=user_turn, max_tokens=200)
        try:
            return json.loads(raw.strip().lstrip('```json').lstrip('```').rstrip('```').strip())
        except Exception:
            return {
                'question':   'Explain gradient descent',
                'plan': 'Create a 7-day plan for ML exam',
                'quiz': 'Quick quiz on neural networks',
            }
