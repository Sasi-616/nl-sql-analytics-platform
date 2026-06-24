import google.generativeai as genai


class GeminiClient:
    def __init__(self, api_key: str, model_name: str = "gemini-1.5-pro") -> None:
        self.api_key = api_key
        self.model_name = model_name
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model_name)
        else:
            self.model = None

    def generate(self, prompt: str) -> str:
        if not self.model:
            raise RuntimeError("GEMINI_API_KEY is not configured.")
        response = self.model.generate_content(prompt)
        return (response.text or "").strip()
