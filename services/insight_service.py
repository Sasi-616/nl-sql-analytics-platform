import pandas as pd

from ai.gemini_client import GeminiClient
from ai.prompts import INSIGHT_PROMPT


def generate_business_insights(gemini: GeminiClient, question: str, sql: str, df: pd.DataFrame) -> str:
    sample = df.head(50).to_markdown(index=False)
    prompt = INSIGHT_PROMPT.format(question=question, sql=sql, sample=sample)
    return gemini.generate(prompt)
