import json

from ..Client import Client
from ..Knowledge import RAGPipeline, Memory

SYSTEM_PROMPT = '''You are a personalized study coach for a university student.
Your job is to create a realistic, structured study plan.

Output your plan as a JSON object with this exact structure:
{
  "title": "string",
  "duration_days": integer,
  "daily_sessions": [
    {
      "day": integer,
      "focus_topic": "string",
      "tasks": ["task 1", "task 2", "task 3"],
      "duration_minutes": integer,
      "priority": "high|medium|low"
    }
  ],
  "tips": ["tip 1", "tip 2", "tip 3"]
}

Rules:
- Prioritize weak areas with more sessions.
- Do not repeat mastered topics unless they are weak areas.
- Keep plans achievable: 30 to 90 minutes per day.
- Output ONLY valid JSON, no explanation outside the JSON block.
'''

class PlanAgent:
    def __init__(self, rag: RAGPipeline, memory: Memory, client: Client):
        self._rag    = rag
        self._memory = memory
        self._client = client

    def run(self, user_message: str, session_messages: list[dict]) -> dict:
        memory  = self._memory.get_summary()
        sources = self._rag.list_sources()
        history = self._memory.build_history(session_messages)

        user_turn = f'''
[Student Profile from Memory]
Topics already studied: {json.dumps(memory["topics"])}
Weak areas (failed quizzes): {json.dumps(memory["weakness"])}
Recent quiz results: {json.dumps(memory["recent_quiz_history"])}

[Uploaded Course Materials Available]
{", ".join(sources) if sources else "No materials uploaded yet."}

[Conversation History]
{history}

[Student Request]
{user_message}

Generate a personalized study plan as a JSON object.
'''
        raw  = self._client.ask(system=SYSTEM_PROMPT, user=user_turn, max_tokens=1200)
        plan = json.loads(raw.strip().lstrip('```json').lstrip('```').rstrip('```').strip())
        self._memory.save_plan(plan)
        return plan

    def format_md(self, plan: dict) -> str:
        priority_mark = {'high': '[high]', 'medium': '[mid]', 'low': '[low]'}
        lines = [
            f'{plan.get("title", "Study Plan")}',
            f'Duration: {plan.get("duration_days", "?")} days',
            '',
        ]
        for s in plan.get('daily_sessions', []):
            mark = priority_mark.get(s.get('priority', 'medium'), '[mid]')
            lines.append(f'### Day {s["day"]} — {s["focus_topic"]}  {mark}  ({s.get("duration_minutes", 45)} min)')
            for task in s.get('tasks', []):
                lines.append(f'- {task}')
            lines.append('')

        tips = plan.get('tips', [])
        if tips:
            lines.append('### Tips')
            for tip in tips:
                lines.append(f'- {tip}')

        return '\n'.join(lines)
