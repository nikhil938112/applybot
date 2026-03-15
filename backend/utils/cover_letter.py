"""
utils/cover_letter.py — AI-powered cover letter generator using Claude
"""
import os
from anthropic import Anthropic
from loguru import logger

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))


def generate_cover_letter(job: dict, profile: dict) -> str:
    """
    Generate a personalized cover letter for a job using Claude.
    Falls back to template-based letter if AI is unavailable.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY", "")
    if not api_key or api_key == "sk-ant-your-key-here":
        return _template_cover_letter(job, profile)

    try:
        skills_str = ", ".join(profile["skills"][:6])
        prompt = f"""Write a concise, professional cover letter (3 short paragraphs, under 200 words) for this job application.

Job Title: {job.get('title', 'Software Engineer')}
Company: {job.get('company', 'the company')}
Job Description snippet: {job.get('description', '')[:500]}

Candidate Profile:
- Name: {profile['personal']['full_name']}
- Current Role: {profile['experience']['current_title']}
- Years of Experience: {profile['experience']['years']}
- Key Skills: {skills_str}
- Education: {profile['education']['degree']} from {profile['education']['institution']}

Write in first person. Be enthusiastic but professional. End with a call to action.
Do not include date, address headers, or signature — just the body paragraphs."""

        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=400,
            messages=[{"role": "user", "content": prompt}]
        )
        letter = response.content[0].text.strip()
        logger.info(f"✨ AI cover letter generated for {job.get('title')} at {job.get('company')}")
        return letter

    except Exception as e:
        logger.warning(f"AI cover letter failed, using template: {e}")
        return _template_cover_letter(job, profile)


def _template_cover_letter(job: dict, profile: dict) -> str:
    """Fallback template-based cover letter."""
    p = profile["personal"]
    exp = profile["experience"]
    skills_str = ", ".join(profile["skills"][:4])
    template = profile.get("cover_letter_template", "")

    if template:
        return (template
                .replace("{role}", job.get("title", "this role"))
                .replace("{company}", job.get("company", "your company"))
                .replace("{years}", str(exp["years"]))
                .replace("{skills}", skills_str)
                .replace("{mode}", job.get("work_mode", "collaborative")))

    return (
        f"I am excited to apply for the {job.get('title', 'Software Engineer')} position "
        f"at {job.get('company', 'your company')}. With {exp['years']} years of experience "
        f"in {skills_str}, I have a proven track record of building scalable, production-ready "
        f"software. I am confident that my technical background and passion for engineering "
        f"make me a strong candidate for this role, and I look forward to contributing to your team."
    )
