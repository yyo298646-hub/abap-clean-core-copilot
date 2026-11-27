import os
import json
import re
from fastapi import FastAPI
from pydantic import BaseModel
from google import genai
from google.genai import types

app = FastAPI(title="Clean Core ABAP AI Engine v2")

class AbapRequest(BaseModel):
    fileName: str
    code: str

def static_prescan(code: str):
    violations = []
    for idx, line in enumerate(code.splitlines(), start=1):
        if re.search(r"SELECT\s+\*", line, re.IGNORECASE):
            violations.append({
                "lineNumber": idx,
                "severity": "Medium",
                "cleanCoreTier": "Tier 2",
                "ruleViolated": "SELECT * Usage",
                "suggestion": "Select explicit fields instead of SELECT * for HANA performance."
            })
        if re.search(r"(UPDATE|MODIFY|DELETE)\s+(mara|vbap|vbak|bkpf|bseg)", line, re.IGNORECASE):
            violations.append({
                "lineNumber": idx,
                "severity": "High",
                "cleanCoreTier": "Tier 3",
                "ruleViolated": "Direct Standard Table Write",
                "suggestion": "Use released RAP BO / EML or released SAP APIs instead of direct table writes."
            })
        if re.search(r"CALL\s+TRANSACTION", line, re.IGNORECASE):
            violations.append({
                "lineNumber": idx,
                "severity": "High",
                "cleanCoreTier": "Tier 3",
                "ruleViolated": "Classic CALL TRANSACTION",
                "suggestion": "Replace with released OData/RAP APIs for Clean Core compliance."
            })
    return violations

@app.post("/remediate")
def remediate_abap(req: AbapRequest):
    pre_violations = static_prescan(req.code)
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        score = max(0, 100 - len(pre_violations) * 25)
        return {
            "complianceScore": score,
            "violations": pre_violations,
            "refactoredCode": "* Set GEMINI_API_KEY to generate full ABAP Cloud / RAP refactored code.",
            "unitTestCode": "* Set GEMINI_API_KEY to generate ABAP Unit Test class (FOR TESTING)."
        }

    client = genai.Client(api_key=api_key)
    prompt = f"""
You are an SAP S/4HANA Clean Core & ABAP Cloud Architect.
Analyze the legacy ABAP file ({req.fileName}), classify each violation by SAP Clean Core Tier (Tier 1 = Cloud-ready, Tier 2 = Cloud API Enablement, Tier 3 = Legacy/Non-compliant), refactor it into ABAP Cloud / RAP syntax, and write an ABAP Unit Test class (FOR TESTING).
Static pre-scan already found: {json.dumps(pre_violations)}

Return ONLY valid JSON with this exact structure:
{{
  "complianceScore": <integer 0-100>,
  "violations": [
    {{
      "lineNumber": <integer>,
      "severity": "High" | "Medium" | "Low",
      "cleanCoreTier": "Tier 1" | "Tier 2" | "Tier 3",
      "ruleViolated": "<short rule name>",
      "suggestion": "<actionable fix>"
    }}
  ],
  "refactoredCode": "<complete refactored ABAP Cloud / RAP code>",
  "unitTestCode": "<complete ABAP Unit Test class using FOR TESTING>"
}}

Legacy ABAP Code:
{req.code}
"""

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )
    return json.loads(response.text)