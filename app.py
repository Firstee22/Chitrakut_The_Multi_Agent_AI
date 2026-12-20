import html
import os
import re
import time
from urllib.parse import urlparse

import streamlit as st

st.set_page_config(page_title="Stillwater", page_icon="🌊", layout="wide")

try:
    from pipeline_1 import run_research_pipeline, extract_urls
    IMPORT_ERROR = None
except Exception as exc:  # missing keys, missing packages, etc.
    run_research_pipeline = extract_urls = None
    IMPORT_ERROR = exc

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500&family=Source+Serif+4:opsz,wght@8..60,400;8..60,600&display=swap');
:root{--mist:#EDF3F3;--deep:#1E3B45;--tide:#3C8D93;--foam:#A8D5CC;--dusk:#BDB8E2;--muted:#5F7A80}
.stApp{font-family:'Lexend',sans-serif;color:var(--deep);background-color:var(--mist);
  background-image:radial-gradient(60rem 40rem at 8% -10%,rgba(168,213,204,.6),transparent 60%),
  radial-gradient(50rem 36rem at 100% 100%,rgba(189,184,226,.5),transparent 60%);
  background-size:140% 140%,140% 140%;animation:drift 45s ease-in-out infinite alternate}
@keyframes drift{from{background-position:0% 0%,100% 100%}to{background-position:30% 20%,70% 80%}}
header[data-testid=stHeader]{background:transparent}
#MainMenu,footer{visibility:hidden}
.block-container{max-width:880px;padding-top:3.5rem}
[data-testid=stSidebar]{background:rgba(255,255,255,.45)}

.hero{display:flex;align-items:center;gap:2.2rem;margin-bottom:1.8rem}
.orb{flex:none;width:92px;height:92px;border-radius:50%;
  background:radial-gradient(circle at 35% 30%,#fff,var(--foam) 45%,var(--tide));
  box-shadow:0 0 0 14px rgba(168,213,204,.35),0 0 0 32px rgba(168,213,204,.18);animation:breathe 7s ease-in-out infinite}
@keyframes breathe{50%{transform:scale(1.07);box-shadow:0 0 0 20px rgba(168,213,204,.3),0 0 0 46px rgba(168,213,204,.12)}}
.title{font-weight:300;font-size:2.6rem;letter-spacing:-.02em;line-height:1.15}
.sub{color:var(--muted);margin:.6rem 0 0;max-width:34rem;line-height:1.65}

.stTextInput [data-baseweb=input],.stTextInput [data-baseweb=base-input]{background:transparent;border:0;border-radius:999px}
.stTextInput input{font-family:'Lexend',sans-serif;font-size:1.05rem;padding:.95rem 1.4rem;border-radius:999px;
  background:rgba(255,255,255,.75);border:1px solid rgba(60,141,147,.25);color:var(--deep);transition:box-shadow .3s,border-color .3s}
.stTextInput input:focus{border-color:var(--tide);box-shadow:0 0 0 5px rgba(60,141,147,.14)}
[data-testid=stForm]{border:0;padding:0;background:transparent}
.stButton>button,.stDownloadButton>button,[data-testid=stFormSubmitButton]>button{font-family:'Lexend',sans-serif;
  border-radius:999px;border:1px solid rgba(60,141,147,.3);background:rgba(255,255,255,.55);color:var(--deep);
  padding:.5rem 1.2rem;transition:transform .25s,background .25s,box-shadow .25s}
.stButton>button:hover,.stDownloadButton>button:hover{background:#fff;transform:translateY(-1px);
  box-shadow:0 6px 18px rgba(30,59,69,.1);border-color:var(--tide);color:var(--deep)}
[data-testid=stFormSubmitButton]>button{background:linear-gradient(135deg,var(--tide),#5BB0A5);color:#fff;border:0;padding:.7rem 1.9rem}
[data-testid=stFormSubmitButton]>button:hover{background:linear-gradient(135deg,#34808a,#4fa39a);color:#fff;transform:translateY(-1px)}

.track{list-style:none;display:flex;margin:2.2rem 0 .4rem;padding:0}
.stp{flex:1;position:relative;display:flex;flex-direction:column;gap:.15rem;padding-top:2.3rem;color:var(--muted);font-size:.78rem}
.stp b{font-weight:500;color:var(--deep);font-size:.9rem}
.stp::before{content:"";position:absolute;top:13px;left:36px;right:8px;height:2px;border-radius:2px;background:rgba(60,141,147,.18);transition:background .6s}
.stp:last-child::before{display:none}
.dot{position:absolute;top:0;left:0;width:28px;height:28px;border-radius:50%;background:#fff;border:2px solid rgba(60,141,147,.3);
  display:grid;place-items:center;color:#fff;font-size:.8rem;transition:background .6s,border-color .6s}
.stp.done .dot{background:var(--tide);border-color:var(--tide)}
.stp.done::before{background:var(--tide)}
.stp.active .dot{border-color:var(--tide);animation:pulse 2.4s ease-out infinite}
.stp.active b{color:var(--tide)}
.stp.error .dot{background:#d98c7a;border-color:#d98c7a}
@keyframes pulse{0%{box-shadow:0 0 0 0 rgba(60,141,147,.45)}100%{box-shadow:0 0 0 14px rgba(60,141,147,0)}}
.note{color:var(--muted);font-size:.9rem;margin:.5rem 0 0}

.stTabs [data-baseweb=tab]{font-family:'Lexend',sans-serif}
.stTabs [data-baseweb=tab-highlight]{background:var(--tide)}
.meta{color:var(--muted);font-size:.85rem;margin:1.6rem 0 .2rem}
.st-key-report,.st-key-critique{background:rgba(255,255,255,.62);border-radius:22px;padding:2rem 2.5rem;margin-top:.8rem;
  box-shadow:0 20px 50px -30px rgba(30,59,69,.35)}
.st-key-report p,.st-key-report li{font-family:'Source Serif 4',serif;font-size:1.06rem;line-height:1.8}
.st-key-report h1,.st-key-report h2,.st-key-report h3{font-family:'Lexend',sans-serif;font-weight:400;letter-spacing:-.01em;color:var(--deep)}
.st-key-report a,.st-key-critique a{color:var(--tide)}

.review{display:flex;gap:2.2rem;align-items:center;margin:1.2rem 0 .4rem}
@property --p{syntax:'<number>';inherits:false;initial-value:0}
@keyframes fill{from{--p:0}}
.ring{--p:0;flex:none;width:104px;height:104px;border-radius:50%;display:grid;place-items:center;animation:fill 1.6s ease-out;
  background:conic-gradient(var(--tide) calc(var(--p)*1%),rgba(60,141,147,.14) 0)}
.ring span{width:80px;height:80px;border-radius:50%;background:var(--mist);display:grid;place-items:center;font-size:1.6rem;font-weight:300}
.bars{flex:1}
.bar{display:grid;grid-template-columns:11rem 1fr 2rem;gap:.8rem;align-items:center;font-size:.85rem;color:var(--muted);margin:.4rem 0}
.bar i{height:6px;border-radius:6px;background:rgba(60,141,147,.14);overflow:hidden}
.bar u{display:block;height:100%;border-radius:6px;background:linear-gradient(90deg,var(--foam),var(--tide));animation:grow 1.2s ease-out}
@keyframes grow{from{width:0}}
.verdict{display:inline-block;padding:.3rem .95rem;border-radius:999px;font-size:.85rem;margin-bottom:.4rem}
.verdict.pass{background:rgba(168,213,204,.55)}.verdict.revise{background:rgba(243,205,190,.7)}

.src{display:block;padding:.85rem 1.2rem;border-radius:14px;text-decoration:none;color:var(--deep);
  background:rgba(255,255,255,.55);margin:.5rem 0;transition:background .25s,transform .25s}
.src:hover{background:#fff;transform:translateX(4px)}
.src b{display:block;font-weight:500}.src span{color:var(--muted);font-size:.8rem;word-break:break-all}
.key{font-size:.85rem;color:var(--muted)}
.key::before{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:.55rem;background:var(--tide)}
.key.no::before{background:#d98c7a}

@media (max-width:640px){.hero,.review{flex-direction:column;align-items:flex-start}.title{font-size:2rem}
  .bar{grid-template-columns:7.5rem 1fr 2rem}.stp small{display:none}}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
</style>
"""

STEPS = [
    ("search", "Search", "Finding sources"),
    ("scrape", "Read", "Opening the pages"),
    ("write", "Write", "Drafting the report"),
    ("critique", "Review", "Checking the facts"),
]
EXAMPLES = [
    "How do solid-state batteries work?",
    "The state of the global coffee market",
    "What does cold-water swimming do for health?",
]
LABELS = ["Factual Grounding", "Inference Labeling", "Structure Compliance", "Depth & Clarity", "Limitations Honesty"]


def stepper(states: dict, note: str = "") -> str:
    items = ""
    for key, name, doing in STEPS:
        s = states.get(key, "idle")
        mark = "✓" if s == "done" else "!" if s == "error" else ""
        items += f'<li class="stp {s}"><span class="dot">{mark}</span><b>{name}</b><small>{doing}</small></li>'
    note_html = f'<p class="note">{html.escape(note)}</p>' if note else ""
    return f'<ol class="track">{items}</ol>{note_html}'


def parse_review(text: str):
    num = r"(\d+(?:\.\d+)?)\s*/\s*10"
    overall = re.search(r"Overall Score:?\**\s*" + num, text, re.I)
    scores = {}
    for label in LABELS:
        m = re.search(re.escape(label) + r":?\**\s*" + num, text, re.I)
        if m:
            scores[label] = float(m.group(1))
    verdict = re.search(r"Verdict:?\**\s*(PASS|REVISE)", text, re.I)
    return (float(overall.group(1)) if overall else None), scores, (verdict.group(1).upper() if verdict else None)


def review_html(overall, scores, verdict) -> str:
    bars = "".join(
        f'<div class="bar"><label>{html.escape(l)}</label><i><u style="width:{v * 10}%"></u></i><em>{v:g}</em></div>'
        for l, v in scores.items()
    )
    badge = ""
    if verdict:
        text = "Ready to share" if verdict == "PASS" else "Needs another pass"
        badge = f'<span class="verdict {verdict.lower()}">{text}</span>'
    ring = f'<div class="ring" style="--p:{overall * 10}"><span>{overall:g}</span></div>' if overall is not None else ""
    return f'<div class="review">{ring}<div class="bars">{badge}{bars}</div></div>'


def show_results(cur: dict):
    mins, secs = divmod(int(cur["seconds"]), 60)
    st.markdown(
        f'<p class="meta">{html.escape(cur["topic"])} &nbsp;&nbsp; finished in {mins}m {secs:02d}s</p>',
        unsafe_allow_html=True,
    )
    tab_report, tab_review, tab_sources = st.tabs(["Report", "Review", "Sources"])

    with tab_report:
        with st.container(key="report"):
            st.markdown(cur["report"])
        slug = re.sub(r"[^a-z0-9]+", "-", cur["topic"].lower()).strip("-")[:50] or "report"
        st.download_button("Save report as Markdown", cur["report"], file_name=f"{slug}.md", mime="text/markdown")

    with tab_review:
        overall, scores, verdict = parse_review(cur["feedback"])
        if overall is not None or scores:
            st.markdown(review_html(overall, scores, verdict), unsafe_allow_html=True)
        with st.container(key="critique"):
            st.markdown(cur["feedback"])

    with tab_sources:
        urls = extract_urls(cur["search_results"])
        if not urls:
            st.info("No source links were found in the search results for this topic.")
        for url in urls:
            p = urlparse(url)
            st.markdown(
                f'<a class="src" href="{html.escape(url)}" target="_blank" rel="noopener">'
                f'<b>{html.escape(p.netloc.removeprefix("www."))}</b><span>{html.escape(url)}</span></a>',
                unsafe_allow_html=True,
            )
        with st.expander("Research notes the writer used"):
            st.markdown(cur["search_results"])
            for chunk in cur["scraped_content"]:
                st.text(chunk)


st.markdown(CSS, unsafe_allow_html=True)

with st.sidebar:
    st.markdown("**Setup**")
    for k in ("GROQ_API_KEY", "TAVILY_API_KEY"):
        ok = bool(os.getenv(k))
        st.markdown(f'<p class="key {"ok" if ok else "no"}">{k} {"found" if ok else "missing"}</p>', unsafe_allow_html=True)

st.markdown(
    '<div class="hero"><div class="orb"></div><div><div class="title">What shall we look into?</div>'
    '<p class="sub">Give me a topic. I will find sources, read them, write a report, '
    'and check it against what I found.</p></div></div>',
    unsafe_allow_html=True,
)

if IMPORT_ERROR:
    st.error(
        f"The research pipeline could not load: {IMPORT_ERROR}. "
        "Check that your .env file has GROQ_API_KEY and TAVILY_API_KEY, and that app.py sits next to agents.py, tools.py and pipeline_1.py."
    )
    st.stop()

with st.form("ask"):
    topic = st.text_input("Topic", key="topic", label_visibility="collapsed",
                          placeholder="A question, a theme, or anything you are curious about")
    go = st.form_submit_button("Start research")

cols = st.columns(len(EXAMPLES))
for col, ex in zip(cols, EXAMPLES):
    col.button(ex, key=f"ex_{ex}", use_container_width=True, on_click=lambda e=ex: st.session_state.update(topic=e))

stepper_ph = st.empty()

if go:
    if not topic.strip():
        st.warning("Type a topic first, then press Start research.")
    else:
        st.session_state.current = None
        states: dict = {}

        def draw(note: str = ""):
            stepper_ph.markdown(stepper(states, note), unsafe_allow_html=True)

        def on_progress(stage, status, info):
            states[stage] = "active" if status == "start" else "done"
            draw(info.get("note", ""))

        draw("Getting ready")
        t0 = time.time()
        try:
            result = run_research_pipeline(topic.strip(), on_progress=on_progress)
            result.update(topic=topic.strip(), seconds=time.time() - t0)
            st.session_state.current = result
        except Exception as exc:
            failed = next((k for k, v in states.items() if v == "active"), None)
            if failed:
                states[failed] = "error"
            draw()
            st.error(f"The run stopped while working on the '{failed or 'search'}' step: {exc}. "
                     "This is usually a missing API key or a rate limit. Fix that and start again.")

cur = st.session_state.get("current")
if cur:
    stepper_ph.markdown(stepper({k: "done" for k, _, _ in STEPS}), unsafe_allow_html=True)
    show_results(cur)
elif not go:
    stepper_ph.markdown(stepper({}), unsafe_allow_html=True)
