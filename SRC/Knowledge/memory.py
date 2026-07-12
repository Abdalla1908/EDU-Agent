import os, json, sqlite3
from datetime import datetime

class Memory:
    def __init__(self, db_path: str = 'Data/memory.db'):
        self._db_path = db_path
        os.makedirs(os.path.dirname(self._db_path), exist_ok=True)
        self._init_db()

    def _connection(self):
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._connection() as conn:
            conn.executescript('''
                CREATE TABLE IF NOT EXISTS topics (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic       TEXT NOT NULL,
                    studied_at  TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS results (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic       TEXT NOT NULL,
                    score       INTEGER NOT NULL,
                    total       INTEGER NOT NULL,
                    taken_at    TEXT NOT NULL,
                    quiz_data   TEXT
                );

                CREATE TABLE IF NOT EXISTS weakness (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    topic       TEXT NOT NULL UNIQUE,
                    fail_count  INTEGER DEFAULT 1,
                    updated_at  TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS plans (
                    id          INTEGER PRIMARY KEY AUTOINCREMENT,
                    plan_json   TEXT NOT NULL,
                    created_at  TEXT NOT NULL
                );
            ''')
            try:
                conn.execute('ALTER TABLE results ADD COLUMN quiz_data TEXT')
            except sqlite3.OperationalError:
                pass

    def log_topic(self, topic: str):
        with self._connection() as conn:
            conn.execute(
                'INSERT INTO topics (topic, studied_at) VALUES (?, ?)',
                (topic.strip(), datetime.now().isoformat()),
            )

    def save_quiz(self, topic: str, score: int, total: int, quiz_data: dict | None = None):
        with self._connection() as conn:
            conn.execute(
                'INSERT INTO results (topic, score, total, taken_at, quiz_data) '
                'VALUES (?, ?, ?, ?, ?)',
                (
                    topic.strip(),
                    score,
                    total,
                    datetime.now().isoformat(),
                    json.dumps(quiz_data) if quiz_data is not None else None,
                ),
            )
            if total > 0 and (score / total) < 0.6:
                conn.execute('''
                    INSERT INTO weakness (topic, fail_count, updated_at)
                    VALUES (?, 1, ?)
                    ON CONFLICT(topic) DO UPDATE SET
                        fail_count = fail_count + 1,
                        updated_at = excluded.updated_at
                ''', (topic.strip(), datetime.now().isoformat()))

    def save_plan(self, plan: dict):
        with self._connection() as conn:
            conn.execute(
                'INSERT INTO plans (plan_json, created_at) VALUES (?, ?)',
                (json.dumps(plan), datetime.now().isoformat()),
            )

    def get_topics(self, limit: int = 25) -> list[str]:
        with self._connection() as conn:
            rows = conn.execute(
                'SELECT DISTINCT topic FROM topics ORDER BY studied_at DESC LIMIT ?',
                (limit,),
            ).fetchall()
        return [r['topic'] for r in rows]

    def get_weakness(self) -> list[dict]:
        with self._connection() as conn:
            rows = conn.execute(
                'SELECT topic, fail_count FROM weakness ORDER BY fail_count DESC',
            ).fetchall()
        return [{'topic': r['topic'], 'fail_count': r['fail_count']} for r in rows]

    def get_quizes(self, limit: int = 100) -> list[dict]:
        with self._connection() as conn:
            rows = conn.execute(
                'SELECT id, topic, score, total, taken_at, quiz_data '
                'FROM results ORDER BY taken_at DESC LIMIT ?',
                (limit,),
            ).fetchall()
        result = []
        for r in rows:
            result.append({
                'id':        r['id'],
                'topic':     r['topic'],
                'score':     r['score'],
                'total':     r['total'],
                'taken_at':  r['taken_at'],
                'quiz_data': json.loads(r['quiz_data']) if r['quiz_data'] else None,
            })
        return result

    def get_plans(self, limit: int = 100) -> list[dict]:
        with self._connection() as conn:
            rows = conn.execute(
                'SELECT id, plan_json FROM plans ORDER BY created_at DESC LIMIT ?',
                (limit,),
            ).fetchall()
        result = []
        for r in rows:
            plan = json.loads(r['plan_json'])
            plan['_db_id'] = r['id']
            result.append(plan)
        return result

    def get_summary(self) -> dict:
        return {
            'topics':      self.get_topics(),
            'weakness':          self.get_weakness(),
            'recent_quiz_history': self.get_quizes(),
            'latest_plans':        self.get_plans(),
        }

    def build_history(self, messages: list[dict]) -> str:
        lines = []
        for m in messages[-10:]:
            role = 'Student' if m['role'] == 'user' else 'Assistant'
            lines.append(f'{role}: {m["content"]}')
        return '\n'.join(lines)
