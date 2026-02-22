import os
import json
import pandas as pd
from openai import OpenAI
from prompts.templates import DEFECT_DETECTION_PROMPT

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

BATCH_SIZE = 10  # Number of rows per API call to keep token usage manageable


def detect_defects(df: pd.DataFrame) -> list[dict]:
    """
    Use OpenAI GPT to detect defects in inspection data.
    Processes data in batches and returns a list of defect dicts.
    """
    all_defects = []

    for i in range(0, len(df), BATCH_SIZE):
        batch = df.iloc[i:i + BATCH_SIZE]
        batch_str = batch.to_string(index=False)

        prompt = DEFECT_DETECTION_PROMPT.format(data=batch_str)

        try:
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an industrial quality inspection analyst. "
                            "Your job is to analyze sensor/inspection data and identify defects. "
                            "Always respond with valid JSON only — no markdown, no explanation."
                        )
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )

            content = response.choices[0].message.content
            result = json.loads(content)
            defects = result.get("defects", [])
            all_defects.extend(defects)

        except Exception as e:
            print(f"Error in batch {i}: {e}")
            continue

    return all_defects
