import json
from openai import OpenAI
from config import GROQ_API_KEY
from tracker.models import Job
client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1",
)
SCORE_PROMPT = """
You are a recruiting expert. Given a resume and a job description,
return ONLY valid JSON with exactly this shape, no extra text:
{{
  "score": 0.0,
  "matched_skills": ["skill1", "skill2"],
  "missing_skills": ["skill1", "skill2"],
  "recommendation": "apply",
  "reason": "one sentence explaining the score"
}}

score must be a float between 0.0 and 1.0.
recommendation must be one of: "apply", "maybe", "skip".

RESUME:
{resume}
JOB DESCRIPTION:
{jd}
"""
def score_job(job: Job, resume_text: str) -> Job:
    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{
                "role": "user",
                "content": SCORE_PROMPT.format(
                    resume=resume_text,
                    jd=job.description
                )
            }],
            temperature=0.1,
        )
        raw = response.choices[0].message.content.strip()
        result = json.loads(raw)
        job.match_score = float(result.get("score", 0.0))
        job.match_meta = result
    except Exception as e:
        print(f"Scoring failed for {job.title} at {job.company}: {e}")
        job.match_score = 0.0
        job.match_meta = {}
    return job


def filter_jobs(jobs: list[Job], threshold: float = 0.65) -> list[Job]:
    return [j for j in jobs if j.match_score >= threshold]