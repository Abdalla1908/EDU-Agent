import json

from ..Client import Client

SYSTEM_PROMPT = '''You are a routing agent for an educational AI assistant.
Your only job is to classify the student message, extract its topic, and identify retrieval keywords.

Return ONLY a JSON object with exactly these three keys:
{
  "intent":   "question | plan | quiz",
  "topic":    "short noun phrase of 5 to 10 words",
  "keywords": ["keyword1", "keyword2", "keyword3"]
}

Intent rules:
- question      - The student is asking a question, wants an explanation, or needs help understanding a concept.
- plan          - The student wants a study plan, schedule, revision strategy, or wants to know what to study next.
- quiz          - The student wants to be tested, wants practice questions, a quiz, or MCQs on a topic.
- If ambiguous, prefer question.

Topic rules:
- A noun phrase of 5 to 10 words maximum describing the subject matter.
- No punctuation, no full sentences, no explanation.
- Focus on the subject, not the request type.

Keywords rules:
- 3 to 6 individual terms or short phrases most useful for vector search retrieval.
- Prefer specific technical terms over generic words.
- No duplicates, no stopwords, no punctuation.

Output ONLY valid JSON. Nothing else.
'''

class IntentAgent:
    def __init__(self, client: Client):
        self._client  = client
        self._intents = {'question', 'plan', 'quiz'}

    def classify(self, user_message: str) -> tuple[str, str, list[str]]:
        raw = self._client.ask(
            system=SYSTEM_PROMPT,
            user=user_message,
            max_tokens=80,
        ).strip().lstrip('```json').lstrip('```').rstrip('```').strip()

        try:
            parsed = json.loads(raw)
            intent = parsed.get('intent', 'question').strip().lower()
            topic  = parsed.get('topic', user_message[:50]).strip()
            keys   = parsed.get('keywords', [])

            if intent not in self._intents:
                intent = 'question'
            if not isinstance(keys, list):
                keys = []

        except (json.JSONDecodeError, AttributeError):
            intent, topic, keys = 'question', user_message[:50], []

        return intent, topic, ' '.join(keys) if keys else ''
