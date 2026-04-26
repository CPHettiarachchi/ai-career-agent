"""
reasoning.py — AI Reasoning Engine using Groq API
Model: llama-3.3-70b-versatile (free tier)
"""
import os, json, re, time
from dotenv import load_dotenv
load_dotenv()
from typing import List, Dict
from groq import Groq


class ReasoningEngine:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY", "")
        self.client = Groq(api_key=api_key) if api_key else None
        self.model  = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
        self._use_mock = not bool(api_key)

    # ── Core LLM call with timeout + retry ───────────────────
    def _call(self, system: str, user: str, json_mode: bool = False) -> str:
        if self._use_mock:
            return self._mock_response(user)

        for attempt in range(3):          # up to 3 attempts
            try:
                kwargs = {
                    "model":       self.model,
                    "temperature": 0.7,
                    "max_tokens":  800,   # keep small → fast on free tier
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user",   "content": user},
                    ],
                }
                if json_mode:
                    kwargs["response_format"] = {"type": "json_object"}

                resp = self.client.chat.completions.create(**kwargs, timeout=20)
                return resp.choices[0].message.content

            except Exception as e:
                err = str(e).lower()
                is_timeout = any(w in err for w in ["timed out", "timeout", "read timeout"])
                if is_timeout and attempt < 2:
                    time.sleep(2)          # brief pause before retry
                    continue
                return f"[Groq Error: {str(e)}]"

        return "[Groq Error: all retries timed out — try again in a moment]"

    def _mock_response(self, prompt: str) -> str:
        return (
            "Running in demo mode — no GROQ_API_KEY found. "
            "Get a free key at https://console.groq.com and add it to your .env file."
        )

    # ── Job Fit Analysis ──────────────────────────────────────
    def analyze_job_fit(self, job_description: str, profile: Dict) -> Dict:
        system = "You are a technical recruiter. Respond ONLY with valid JSON, no markdown."

        user = (
            f"Analyse job fit and return ONLY JSON.\n\n"
            f"JOB (first 1500 chars):\n{job_description[:1500]}\n\n"
            f"CANDIDATE:\n"
            f"Goal: {profile.get('career_goal', 'Not specified')}\n"
            f"Skills: {', '.join(profile.get('skills', [])[:15])}\n"
            f"Level: {profile.get('experience', 'Student')}\n\n"
            f'Return: {{"job_title":"str","match_score":0-100,"matched_skills":["str"],'
            f'"missing_skills":["str"],"explanation":"str","suggestions":["str","str","str"],'
            f'"trending_skills":["str"],"hiring_likelihood":"Low|Medium|High",'
            f'"seniority_fit":"Under-qualified|Good fit|Over-qualified"}}'
        )

        raw = self._call(system, user, json_mode=True)
        try:
            return json.loads(re.sub(r"```(?:json)?|```", "", raw).strip())
        except Exception:
            return {
                "job_title": "Analysis", "match_score": 50,
                "matched_skills": profile.get("skills", [])[:3],
                "missing_skills": [],
                "explanation": raw[:400] if not raw.startswith("[Groq") else
                               "AI analysis unavailable — try again in a moment.",
                "suggestions": ["Retry the analysis in a few seconds."],
                "trending_skills": [],
                "hiring_likelihood": "Medium",
                "seniority_fit": "Good fit",
            }

    # ── Career Roadmap ────────────────────────────────────────
    def generate_career_roadmap(self, goal: str, profile: Dict) -> Dict:
        system = "You are a career strategist. Respond ONLY with valid JSON, no markdown."

        user = (
            f"Build a career roadmap.\n"
            f"Goal: {goal}\n"
            f"Skills: {', '.join(profile.get('skills', [])[:10])}\n"
            f"Level: {profile.get('experience', 'Student')}\n\n"
            f"Return ONLY JSON with 3 phases, 3 steps each (keep all strings short):\n"
            f'{{"phases":[{{"title":"str","timeline":"str",'
            f'"steps":[{{"action":"str","detail":"str","resource":"str"}}]}}],'
            f'"summary":"str"}}'
        )

        raw = self._call(system, user, json_mode=True)
        try:
            return json.loads(re.sub(r"```(?:json)?|```", "", raw).strip())
        except Exception:
            return {
                "phases": [{
                    "title": "Getting Started", "timeline": "Month 1-3",
                    "steps": [
                        {"action": "Identify skill gaps", "detail": "Compare your skills to job postings", "resource": "LinkedIn Jobs"},
                        {"action": "Build a project", "detail": "Apply your skills in a real project", "resource": "GitHub"},
                        {"action": "Start networking", "detail": "Connect with professionals in your target role", "resource": "LinkedIn"},
                    ]
                }],
                "summary": "Retry in a moment for a full AI-generated roadmap." if raw.startswith("[Groq") else raw[:300],
            }

    # ── Chat ──────────────────────────────────────────────────
    def chat(self, user_message: str, profile: Dict, history: List[Dict]) -> str:
        if self._use_mock:
            return self._mock_response(user_message)

        system = (
            f"You are ACIA, an AI Career Intelligence Agent and expert career counselor.\n"
            f"User: {profile.get('name','User')} | "
            f"Goal: {profile.get('career_goal','Not specified')} | "
            f"Skills: {', '.join(profile.get('skills',[])[:10])} | "
            f"Level: {profile.get('experience','Student')}\n"
            f"Be concise, practical, and encouraging."
        )

        messages = [{"role": "system", "content": system}]
        for msg in history[-6:]:          # limit history to avoid token bloat
            messages.append({"role": msg["role"], "content": msg["content"]})
        messages.append({"role": "user", "content": user_message})

        for attempt in range(3):
            try:
                resp = self.client.chat.completions.create(
                    model=self.model,
                    temperature=0.8,
                    max_tokens=600,
                    messages=messages,
                    timeout=20,
                )
                return resp.choices[0].message.content
            except Exception as e:
                err = str(e).lower()
                is_timeout = any(w in err for w in ["timed out", "timeout", "read timeout"])
                if is_timeout and attempt < 2:
                    time.sleep(2)
                    continue
                return f"Sorry, I hit a timeout. Please try again in a moment. (Error: {str(e)})"

        return "Sorry, the AI is taking too long right now. Please try again in a moment."

    # ── AI News Digest ────────────────────────────────────────
    def get_ai_news(self) -> dict:
        system = "You are a tech journalist. Respond ONLY with valid JSON, no markdown."
        user = (
            "Generate a digest of 6 realistic, current AI and tech industry news stories "
            "that a data science student would find valuable. "
            "Return ONLY JSON:\n"
            '{"articles":[{"title":"str","summary":"str (2 sentences)",'
            '"category":"LLMs|MLOps|Research|Industry|Tools|Jobs",'
            '"importance":"High|Medium|Low",'
            '"career_relevance":"str (1 sentence on why this matters for a data science career)"}]}'
        )
        raw = self._call(system, user, json_mode=True)
        import re, json
        try:
            return json.loads(re.sub(r"```(?:json)?|```", "", raw).strip())
        except Exception:
            return {"articles": [
                {"title": "AI News unavailable", "summary": "Could not fetch news — check your Groq API key.",
                 "category": "General", "importance": "Low", "career_relevance": "N/A"}
            ]}