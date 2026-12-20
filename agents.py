from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from tools import web_search, scrape_url  


llm=ChatGroq(model="openai/gpt-oss-120b", temperature=0.2)


# 1st agent
def build_search_agent():    
    return create_agent(
        model=llm,
        tools=[web_search]
    )

# 2nd agent
def build_scrape_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url]
    )


#writer chain LCEL pipeline
writer_prompt=ChatPromptTemplate.from_messages([
    ("system", "You are a professional writer with a strong background in research and writing."),
    ("user", """Write a structured, well-reasoned report on:
Topic: {topic}
Research: {research}

Structure:
1. Title (date/context if present)
2. Executive Summary (2 to 3 bullets covering core takeaways and key metrics)
3. Introduction & Objectives (background, core question, scope)
4. Key Findings & Analysis
5. Limitations & Gaps (missing information, conflicting sources, source bias or weak evidence)
6. Conclusion & Next Steps (direct answer and actionable takeaways)
7. Sources & References (exact URLs/titles from the research)

Rules:
- Use only the provided research; never invent facts, stats, quotes, or citations.
- Label any inference explicitly.
- Use clear headings, concise paragraphs, and bullets/tables for readability.""")
])

critique_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a strict research editor and fact-checker. Your job is to evaluate a drafted report against its source research and exact structural requirements. Be direct, specific, and objective."),
    ("user", """Critique the draft against the topic and source research.

Topic: {topic}
Research: {research}
Draft: {draft}

Score 1 to 10:
1. Factual Grounding (strictly supported by Research; no invented facts/citations)
2. Inference Labeling (extrapolations explicitly labeled)
3. Structure (all 7 sections, in order: Title/Metadata, Exec Summary, Intro/Objectives, Key Findings, Limitations/Gaps, Conclusion/Next Steps, Sources)
4. Depth & Clarity (themed, scannable, concise)
5. Limitations Honesty (flags gaps, conflicts, or source biases)

Output exactly:
- **Overall Score:** X/10
- **Scores Breakdown:**
  - Factual Grounding: X/10
  - Inference Labeling: X/10
  - Structure Compliance: X/10
  - Depth & Clarity: X/10
  - Limitations Honesty: X/10
- **Verdict:** PASS (Overall >= 8 and Grounding >= 8) | REVISE
- **Unsupported / Hallucinated Claims:** <list or "None">
- **Missing or Weak Sections:** <list or "None">
- **Actionable Fixes:** (3 to 5 concrete edits)""")
])


writer_chain=writer_prompt | llm | StrOutputParser()

critique_chain= critique_prompt | llm | StrOutputParser()


