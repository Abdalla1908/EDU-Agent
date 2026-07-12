import os, json
from google import genai
from groq import Groq
from dotenv import load_dotenv; load_dotenv()


def get_model(path: str = 'config.json') -> tuple[str, list, dict]:
    try:
        with open(path, 'r') as file:
            cfg = json.load(file)
            model = cfg.get('used', [])
    
            gemini_models = cfg.get('gemini', [])
            groq_fallback = cfg.get('groq', '')

            if model.strip() in gemini_models:
                return model, 'gemini', cfg

            return groq_fallback, 'groq', cfg
    except:
        return None, '', cfg


class Client:
    def __init__(self):
        self._gemini = genai.Client(api_key=os.getenv('GEMINI_API_KEY'))
        self._groq = Groq(api_key=os.getenv('GROQ_API_KEY'))

        self.model_name, self.llm, self.cfg = get_model()

    def ask(self, system: str, user: str, max_tokens: int = 1500, **kwargs) -> str:
        if self.llm == 'gemini':
            try:
                return self._ask_gemini(system, user, max_tokens, **kwargs)
            except Exception as gemini_error:
                self.llm = 'groq'
                self.model_name = self.cfg.get('groq')
                try:
                    return self._ask_groq(system, user, max_tokens, **kwargs)
                except Exception as groq_error:
                    raise RuntimeError(
                        f'Both Gemini and Groq failed.\n'
                        f'Gemini: {gemini_error}\n'
                        f'Groq:   {groq_error}'
                    )
        else:
            return self._ask_groq(system, user, max_tokens, **kwargs)

    def _ask_gemini(self, system: str, user: str, max_tokens: int, **kwargs) -> str:
        config = genai.types.GenerateContentConfig(
            system_instruction=system,
            max_output_tokens=max_tokens,
            **kwargs
        )
        response = self._gemini.models.generate_content(
            model=self.model_name,
            contents=user,
            config=config
        )
        return response.text.strip()

    def _ask_groq(self, system: str, user: str, max_tokens: int, **kwargs) -> str:
            chat_completion = self._groq.chat.completions.create(
                messages=[
                    {'role': 'system', 'content': system},
                    {'role': 'user', 'content': user}
                ],
                model=self.model_name,
                max_tokens=max_tokens,
                **{k: v for k, v in kwargs.items() if k in ['temperature', 'top_p']} 
            )
            return chat_completion.choices[0].message.content.strip()


if __name__ == '__main__':
    try:
        ai_agent = Client()

        sys_prompt = 'Be friendly.'
        user_prompt = 'Hi there! :)'

        result = ai_agent.ask(system=sys_prompt, user=user_prompt)
        print(result)

    except Exception as e:
        print(f'Final Error: {e}')
