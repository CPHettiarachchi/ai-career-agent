"""
job_analyzer.py — Job Analysis with skill matching and scoring
"""
import re
from typing import Dict, List
from agent.memory import MemoryManager
from agent.reasoning import ReasoningEngine

TECH_SKILLS = [
    "python","r","sql","java","javascript","typescript","c++","c#","scala","go","rust",
    "machine learning","deep learning","nlp","computer vision","reinforcement learning",
    "tensorflow","pytorch","keras","scikit-learn","xgboost","lightgbm",
    "pandas","numpy","matplotlib","seaborn","plotly",
    "aws","azure","gcp","docker","kubernetes","terraform","mlflow","airflow",
    "tableau","power bi","looker","excel","google analytics",
    "git","github","ci/cd","agile","jira",
    "spark","hadoop","kafka","databricks","snowflake","bigquery","dbt",
    "flask","fastapi","django","streamlit","react","node.js",
    "statistics","probability","linear algebra","calculus",
    "data analysis","data engineering","data visualization","feature engineering",
    "model deployment","model monitoring","a/b testing","hypothesis testing"
]

class JobAnalyzer:
    def __init__(self, memory: MemoryManager, reasoning: ReasoningEngine):
        self.memory = memory
        self.reasoning = reasoning

    def _extract_skills_from_text(self, text: str) -> List[str]:
        text_lower = text.lower()
        found = []
        for skill in TECH_SKILLS:
            pattern = r"\b" + re.escape(skill) + r"\b"
            if re.search(pattern, text_lower):
                found.append(skill)
        return found

    def _calculate_score(self, user_skills: List[str], job_skills: List[str]) -> Dict:
        if not job_skills:
            return {"score": 70, "matched": user_skills[:5], "missing": []}
        user_lower = {s.lower().strip() for s in user_skills}
        matched = [s for s in job_skills if s.lower() in user_lower]
        missing = [s for s in job_skills if s.lower() not in user_lower]
        base_score = int((len(matched) / len(job_skills)) * 100) if job_skills else 0
        return {"score": min(base_score, 100), "matched": matched, "missing": missing[:8]}

    def analyze(self, job_description: str, profile: Dict) -> Dict:
        # Rule-based skill extraction for immediate scoring
        job_skills = self._extract_skills_from_text(job_description)
        user_skills = profile.get("skills", [])
        skill_data = self._calculate_score(user_skills, job_skills)

        # AI-powered deep analysis
        ai_result = self.reasoning.analyze_job_fit(job_description, profile)

        # Merge rule-based and AI scores
        rule_score = skill_data["score"]
        ai_score = ai_result.get("match_score", rule_score)
        final_score = int(rule_score * 0.4 + ai_score * 0.6)

        return {
            "job_title": ai_result.get("job_title", "Job Position"),
            "match_score": final_score,
            "matched_skills": ai_result.get("matched_skills", skill_data["matched"]),
            "missing_skills": ai_result.get("missing_skills", skill_data["missing"]),
            "explanation": ai_result.get("explanation", "Analysis complete."),
            "suggestions": ai_result.get("suggestions", []),
            "trending_skills": ai_result.get("trending_skills", []),
            "hiring_likelihood": ai_result.get("hiring_likelihood", "Medium"),
            "seniority_fit": ai_result.get("seniority_fit", "Good fit"),
            "rule_based_score": rule_score,
            "ai_score": ai_score,
        }
