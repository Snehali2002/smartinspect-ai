DEFECT_DETECTION_PROMPT = """
You are a quality inspection analyst for an industrial manufacturing facility.

Analyze the following inspection data and identify any defects present:

{data}

For each defect found, return a JSON object in this exact format:
{{
  "defects": [
    {{
      "defect_type": "dimensional | surface | functional | other",
      "severity": "low | medium | high",
      "location": "specific location or column reference",
      "description": "brief description of the anomaly detected",
      "affected_rows": [row indices if applicable]
    }}
  ]
}}

If no defects are found, return: {{"defects": []}}

Rules:
- Be specific about defect types and locations
- Severity high = production risk, medium = quality risk, low = minor deviation
- Return valid JSON only
"""


RCA_PROMPT = """
A defect has been detected in a manufacturing inspection:

Defect Details:
{defect_summary}

Similar Historical Cases from our defect database:
{context}

Based on the defect details and similar historical cases, provide a root cause analysis.

Return a JSON object in this exact format:
{{
  "root_cause": "The most likely root cause of this defect, explained clearly",
  "recommendation": "Specific corrective action or preventive measure to address the root cause"
}}

Be concise but specific. Prefer technical explanations grounded in the defect data.
Return valid JSON only.
"""
