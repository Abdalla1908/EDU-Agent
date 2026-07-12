class Formatter:
    def question(self, raw_answer: str, intent: str) -> dict:
        return {
            'type':    'question',
            'content': raw_answer,
            'intent':  intent,
        }

    def plan(self, plan_md: str, plan_dict: dict) -> dict:
        return {
            'type':     'plan',
            'content':  plan_md,
            'raw_plan': plan_dict,
        }

    def quiz(self, quiz_dict: dict) -> dict:
        return {
            'type': 'quiz',
            'quiz': quiz_dict,
        }

    def result(self, score_dict: dict) -> dict:
        pct = score_dict['percent']
        if   pct >= 80:
            note = 'Excellent work. Consider moving to a new topic.'
        elif pct >= 60:
            note = 'Good effort. Review the questions you missed.'
        else:
            note = 'This topic has been marked as a weak area — your study plan will prioritize it.'

        msg = (
            f'Score: {score_dict["score"]}/{score_dict["total"]} '
            f'({pct}%) on {score_dict["topic"]}.\n\n{note}'
        )
        return {
            'type':    'quiz_result',
            'content': msg,
            'details': score_dict,
        }

    def error(self, message: str) -> dict:
        return {
            'type':    'error',
            'content': message,
        }
