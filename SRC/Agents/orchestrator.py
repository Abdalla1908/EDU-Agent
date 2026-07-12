import os

from ..Client        import Client
from ..Knowledge     import RAGPipeline, Memory
from .intent_agent   import IntentAgent
from .suggest_agent  import SuggestAgent
from .question_agent import QuestionAgent
from .quiz_agent     import QuizAgent
from .plan_agent     import PlanAgent
from .formatter      import Formatter

class Orchestrator:
    def __init__(self):
        self._rag       = RAGPipeline()
        self._memory    = Memory()
        self._client    = Client()
        self._formatter = Formatter()
        self._intent    = IntentAgent(self._client)
        self._suggest   = SuggestAgent(self.memory, self._client)
        self._question  = QuestionAgent(self.rag, self.memory, self._client)
        self._quiz      = QuizAgent(self.rag, self.memory, self._client)
        self._plan      = PlanAgent(self.rag, self.memory, self._client)

    def process(self, new_message: str, session_messages: list[dict]) -> dict:
        intent, topic, keys = self._intent.classify(new_message)
        try:
            if intent == 'plan':
                plan = self._plan.run(new_message, session_messages)
                return self._formatter.plan(self._plan.format_md(plan), plan)
            elif intent == 'quiz':
                return self._formatter.quiz(self._quiz.run(new_message, session_messages, keys))

            return self._formatter.question(self._question.run(new_message, session_messages, topic), intent)

        except Exception as e:
            return self._formatter.error(str(e))

    @property
    def rag(self):
        return self._rag

    @property
    def memory(self):
        return self._memory

    def score_quiz(self, quiz: dict, user_answers: dict) -> dict:
        result = self._quiz.score(quiz, user_answers)
        self._memory.save_quiz(
            topic     = result.get('topic', quiz.get('topic', 'Unknown')),
            score     = result['score'],
            total     = result['total'],
            quiz_data = {'quiz': quiz, 'result': result}
        )
        return result

    def format_plan_md(self, plan: dict) -> str:
        return self._plan.format_md(plan)

    def suggestions(self):
        return self._suggest.run()

    def ingest(self, file) -> int:
        if file.name.endswith('.pdf'):
            return self._rag.ingest_pdf(file.read(), file.name)
        return self._rag.ingest_text(file.read().decode('utf-8', errors='ignore'), file.name)

    def sources(self) -> list[str]:
        return self._rag.list_sources()

    def chunk_count(self) -> int:
        return self._rag.collection_size()

    def memory_summary(self) -> dict:
        return self._memory.get_summary()

    def delete_memory(self):
        if os.path.exists(self._memory._db_path):
            os.remove(self._memory._db_path)
        self._memory = Memory()
        self._rag.reset()
