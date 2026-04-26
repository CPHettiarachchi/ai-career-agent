"""
email_sender.py — HTML Email Report Generation and SMTP Delivery
"""
import smtplib, os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formataddr
from datetime import datetime
from typing import Dict, List

from agent.memory import MemoryManager


class EmailSender:

    def _get_creds(self):
        """Always read live from os.environ — picks up sidebar entries."""
        user = os.getenv("SMTP_USER", "").strip()
        pw   = os.getenv("SMTP_PASS", "").strip().replace(" ", "")  # strip spaces from app password
        return user, pw

    def _smtp_send(self, to_email: str, subject: str, html: str) -> Dict:
        """Core send — returns detailed error so nothing is silently swallowed."""
        smtp_user, smtp_pass = self._get_creds()

        # ── Credential checks ──────────────────────────────────
        if not smtp_user:
            return {"success": False,
                    "error": "Gmail address not set. Open the API Keys panel in the sidebar and enter your Gmail address."}
        if not smtp_pass:
            return {"success": False,
                    "error": "App Password not set. Open the API Keys panel in the sidebar and enter your 16-character App Password."}
        if "@" not in smtp_user:
            return {"success": False,
                    "error": f"'{smtp_user}' does not look like a valid email address. Check the Gmail address in the sidebar."}
        if len(smtp_pass) < 16:
            return {"success": False,
                    "error": f"App Password looks too short ({len(smtp_pass)} chars). It should be exactly 16 characters with no spaces. Check the sidebar."}

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"]    = formataddr(("ACIA Career Agent", smtp_user))
            msg["To"]      = to_email
            msg["Reply-To"] = smtp_user
            msg.attach(MIMEText(html, "html", "utf-8"))

            with smtplib.SMTP("smtp.gmail.com", 587, timeout=15) as server:
                server.set_debuglevel(0)
                server.ehlo("localhost")
                server.starttls()
                server.ehlo("localhost")
                server.login(smtp_user, smtp_pass)
                refused = server.sendmail(smtp_user, [to_email], msg.as_string())
                # sendmail returns dict of refused addresses — empty means all delivered
                if refused:
                    return {"success": False,
                            "error": f"Delivery refused for: {refused}. Check that '{to_email}' is a valid address."}
            return {"success": True}

        except smtplib.SMTPAuthenticationError as e:
            return {"success": False,
                    "error": (
                        "Gmail authentication failed (535 error).\n\n"
                        "Most likely causes:\n"
                        "1. You entered your normal Gmail password instead of an App Password.\n"
                        "2. Your App Password was revoked — generate a new one.\n"
                        "3. 2-Step Verification is not enabled on your Google account.\n\n"
                        f"Generate App Password at: https://myaccount.google.com/apppasswords\n"
                        f"(Error detail: {e})"
                    )}
        except smtplib.SMTPRecipientsRefused as e:
            return {"success": False,
                    "error": f"Recipient address '{to_email}' was refused by Gmail. Check the address is correct. ({e})"}
        except smtplib.SMTPException as e:
            return {"success": False, "error": f"SMTP error: {e}"}
        except TimeoutError:
            return {"success": False,
                    "error": "Connection to Gmail timed out. Check your internet connection and try again."}
        except Exception as e:
            return {"success": False, "error": f"Unexpected error: {type(e).__name__}: {e}"}

    # ── Report content ────────────────────────────────────────
    def generate_report_content(self, profile: Dict, memory: MemoryManager) -> Dict:
        analyses = memory.get_all_analyses()
        skills   = profile.get("skills", [])
        goal     = profile.get("career_goal", "your career goal")
        avg      = (sum(a.get("match_score", 0) for a in analyses) // len(analyses)) if analyses else 0
        comp     = sum([
            25 if profile.get("name")       else 0,
            25 if skills                    else 0,
            25 if goal                      else 0,
            25 if profile.get("experience") else 0,
        ])
        return {
            "metrics": {
                "profile_completeness": comp,
                "jobs_analyzed":        len(analyses),
                "avg_match_score":      avg,
                "skills_count":         len(skills),
            },
            "insights": [
                f"You have analyzed {len(analyses)} job posting(s) with an average match score of {avg}%.",
                f"Your top skills: {', '.join(skills[:5]) if skills else 'None added yet'}.",
                f"Profile completeness: {comp}% — {'great job!' if comp >= 75 else 'add more details in the sidebar.'}",
                "30 minutes of focused learning daily compounds into expertise over months.",
                f"For your goal of '{goal}', build portfolio projects that show real-world impact.",
            ],
            "actions": [
                f"Apply to 3 roles aligned with: {goal}",
                "Update your LinkedIn headline and skills section",
                "Complete one course or tutorial this week",
                "Push a project to GitHub to show activity",
                "Reach out to 2 professionals in your target field",
            ],
        }

    # ── HTML templates ────────────────────────────────────────
    def _build_report_html(self, profile: Dict, content: Dict) -> str:
        name     = profile.get("name", "Career Seeker")
        goal     = profile.get("career_goal", "your goal")
        date_str = datetime.now().strftime("%B %d, %Y")
        m        = content.get("metrics", {})

        insights_html = "".join(
            f"<li style='margin:8px 0;color:#374151;line-height:1.6;'>{i}</li>"
            for i in content.get("insights", [])
        )
        actions_html = "".join(
            f"""<div style='display:flex;gap:12px;padding:10px 0;border-bottom:1px solid #f3f4f6;'>
                  <div style='background:#2563eb;color:white;min-width:26px;height:26px;border-radius:50%;
                              display:flex;align-items:center;justify-content:center;font-size:0.8rem;font-weight:600;'>{i}</div>
                  <div style='color:#374151;padding-top:3px;font-size:0.88rem;'>{a}</div>
                </div>"""
            for i, a in enumerate(content.get("actions", []), 1)
        )

        return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f3f4f6;font-family:'Segoe UI',Arial,sans-serif;">
<div style="max-width:600px;margin:24px auto;background:white;border-radius:16px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.08);">
  <div style="background:linear-gradient(135deg,#1e3a8a,#4f46e5);padding:32px;color:white;">
    <div style="font-size:0.75rem;opacity:0.75;margin-bottom:6px;text-transform:uppercase;letter-spacing:0.1em;">Daily Career Report &middot; {date_str}</div>
    <div style="font-size:1.7rem;font-weight:700;">Hello, {name} &#128075;</div>
    <div style="opacity:0.85;margin-top:6px;font-size:0.9rem;">Your personalised report for <strong>{goal}</strong></div>
  </div>
  <div style="padding:0 32px 8px;">
    <table width="100%" cellspacing="8" cellpadding="0" style="margin:20px 0;">
      <tr>
        <td><div style="background:#f8fafc;border-radius:10px;padding:14px;text-align:center;">
          <div style="font-size:1.6rem;font-weight:700;color:#2563eb;">{m.get('profile_completeness',0)}%</div>
          <div style="font-size:0.68rem;color:#9ca3af;text-transform:uppercase;margin-top:3px;">Profile</div>
        </div></td>
        <td><div style="background:#f8fafc;border-radius:10px;padding:14px;text-align:center;">
          <div style="font-size:1.6rem;font-weight:700;color:#2563eb;">{m.get('jobs_analyzed',0)}</div>
          <div style="font-size:0.68rem;color:#9ca3af;text-transform:uppercase;margin-top:3px;">Jobs</div>
        </div></td>
        <td><div style="background:#f8fafc;border-radius:10px;padding:14px;text-align:center;">
          <div style="font-size:1.6rem;font-weight:700;color:#2563eb;">{m.get('avg_match_score',0)}%</div>
          <div style="font-size:0.68rem;color:#9ca3af;text-transform:uppercase;margin-top:3px;">Avg Match</div>
        </div></td>
        <td><div style="background:#f8fafc;border-radius:10px;padding:14px;text-align:center;">
          <div style="font-size:1.6rem;font-weight:700;color:#2563eb;">{m.get('skills_count',0)}</div>
          <div style="font-size:0.68rem;color:#9ca3af;text-transform:uppercase;margin-top:3px;">Skills</div>
        </div></td>
      </tr>
    </table>
    <h3 style="color:#111827;margin:16px 0 10px;font-size:0.95rem;">&#128161; Today's Career Insights</h3>
    <ul style="padding-left:18px;margin:0 0 20px;">{insights_html}</ul>
    <h3 style="color:#111827;margin:16px 0 10px;font-size:0.95rem;">&#9989; Actions for This Week</h3>
    {actions_html}
    <div style="margin:24px 0;padding:18px;background:#eff6ff;border-radius:10px;border-left:3px solid #2563eb;">
      <div style="font-weight:600;color:#1d4ed8;margin-bottom:4px;font-size:0.9rem;">&#129504; ACIA — AI Career Intelligence Agent</div>
      <div style="color:#4b5563;font-size:0.82rem;line-height:1.6;">Keep building, stay consistent — your goal is closer than you think.</div>
    </div>
  </div>
  <div style="background:#f8fafc;padding:14px 32px;text-align:center;color:#9ca3af;font-size:0.75rem;border-top:1px solid #e5e7eb;">
    BSc Applied Data Science Communication &middot; Intake 41 &middot; LB3114
  </div>
</div></body></html>"""

    def _build_news_html(self, profile: Dict, articles: List[Dict]) -> str:
        name     = profile.get("name", "Career Seeker")
        date_str = datetime.now().strftime("%B %d, %Y")
        articles_html = ""
        for a in articles:
            imp       = a.get("importance", "Medium")
            imp_color = "#dc2626" if imp=="High" else "#d97706" if imp=="Medium" else "#6b7280"
            articles_html += f"""
            <div style="background:#f8fafc;border:1px solid #e5e7eb;border-radius:10px;padding:14px;margin-bottom:12px;">
              <div style="display:flex;justify-content:space-between;margin-bottom:8px;">
                <span style="background:#eff6ff;color:#1d4ed8;border-radius:12px;padding:2px 10px;font-size:0.72rem;font-weight:500;">{a.get('category','General')}</span>
                <span style="font-size:0.72rem;color:{imp_color};font-weight:500;">{imp} Impact</span>
              </div>
              <div style="font-weight:600;color:#111827;margin-bottom:5px;font-size:0.88rem;line-height:1.4;">{a.get('title','')}</div>
              <div style="color:#4b5563;font-size:0.81rem;line-height:1.6;margin-bottom:8px;">{a.get('summary','')}</div>
              <div style="font-size:0.78rem;color:#6b7280;"><strong style="color:#2563eb;">Why it matters:</strong> {a.get('career_relevance','')}</div>
            </div>"""

        return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"></head>
<body style="margin:0;padding:0;background:#f3f4f6;font-family:'Segoe UI',Arial,sans-serif;">
<div style="max-width:600px;margin:24px auto;background:white;border-radius:16px;overflow:hidden;box-shadow:0 4px 20px rgba(0,0,0,0.08);">
  <div style="background:linear-gradient(135deg,#0f172a,#4f46e5);padding:32px;color:white;">
    <div style="font-size:0.75rem;opacity:0.75;margin-bottom:6px;text-transform:uppercase;letter-spacing:0.1em;">AI News Digest &middot; {date_str}</div>
    <div style="font-size:1.7rem;font-weight:700;">Hello, {name} &#128075;</div>
    <div style="opacity:0.85;margin-top:6px;font-size:0.9rem;">Your daily AI &amp; tech industry briefing</div>
  </div>
  <div style="padding:20px 32px 8px;">
    <h3 style="color:#111827;margin:0 0 16px;font-size:0.95rem;">&#128240; Today's Top Stories</h3>
    {articles_html}
    <div style="margin:20px 0;padding:16px;background:#eff6ff;border-radius:10px;border-left:3px solid #2563eb;">
      <div style="font-weight:600;color:#1d4ed8;margin-bottom:4px;font-size:0.88rem;">&#129504; ACIA — AI Career Intelligence Agent</div>
      <div style="color:#4b5563;font-size:0.81rem;">Stay informed, keep learning, and your career goal is closer than you think.</div>
    </div>
  </div>
  <div style="background:#f8fafc;padding:14px 32px;text-align:center;color:#9ca3af;font-size:0.75rem;border-top:1px solid #e5e7eb;">
    BSc Applied Data Science Communication &middot; Intake 41 &middot; LB3114
  </div>
</div></body></html>"""

    # ── Public send methods ───────────────────────────────────
    def send_report(self, to_email: str, profile: Dict, content: Dict) -> Dict:
        html    = self._build_report_html(profile, content)
        subject = f"Your Career Intelligence Report — {datetime.now().strftime('%b %d, %Y')}"
        return self._smtp_send(to_email, subject, html)

    def send_news_digest(self, to_email: str, profile: Dict, articles: List[Dict]) -> Dict:
        html    = self._build_news_html(profile, articles)
        subject = f"AI News Digest — {datetime.now().strftime('%b %d, %Y')}"
        return self._smtp_send(to_email, subject, html)