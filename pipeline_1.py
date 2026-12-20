import re

from agents import build_search_agent, build_scrape_agent, writer_chain, critique_chain


# Extracting URLs from search results
def extract_urls(search_results: str) -> list[str]:
    urls: list[str] = []
    seen: set[str] = set()

    for match in re.findall(r"https?://[^\s<>\"']+", search_results):
        url = match.rstrip(".,;:!?)]}")
        if url and url not in seen:
            urls.append(url)
            seen.add(url)

    return urls[:5]  # Limit to the first 5 unique URLs


# Extracting the final text of an agent run
def _extract_last_text(agent_output) -> str:
    """Extract text from agent_output['messages'][-1].content using try/except."""
    try:
        content = agent_output["messages"][-1].content
        if isinstance(content, list):
            return "".join(
                block.get("text", "") if isinstance(block, dict) else str(block)
                for block in content
            )
        return content if isinstance(content, str) else str(content or "")
    except Exception:
        return ""


def run_research_pipeline(topic: str, thread_id: str = "research-run-1", on_progress=None):
    """Search -> scrape -> write -> critique.

    on_progress(stage, status, info) is optional and is called with
    stage in {"search", "scrape", "write", "critique"},
    status in {"start", "done"}, and info={"note": "..."} for display.
    """

    def notify(stage: str, status: str, note: str = ""):
        if on_progress:
            on_progress(stage, status, {"note": note})

    config = {"configurable": {"thread_id": thread_id}}
    state = {}

    # Step 1: search
    print("Search Agent is working...")
    notify("search", "start", "Looking for good sources")
    search_agent = build_search_agent()
    search_results = search_agent.invoke(
        {"messages": [{"role": "user", "content": f"Find sources and research on: {topic}"}]},
        config=config,
    )
    search_results = _extract_last_text(search_results)
    state["search_results"] = search_results
    notify("search", "done")

    # Step 2: scrape
    print("Scrape Agent is working...")
    scrape_agent = build_scrape_agent()
    scraped_content: list[str] = []
    urls = extract_urls(search_results)
    notify("scrape", "start", "Opening the pages")
    for i, url in enumerate(urls, start=1):
        notify("scrape", "start", f"Reading page {i} of {len(urls)}")
        try:
            scrape_state = scrape_agent.invoke(
                {"messages": [{"role": "user", "content": f"Extract the main content from {url}"}]},
                config=config,
            )
            content = _extract_last_text(scrape_state)
            if content:
                scraped_content.append(f"Source URL: {url}\n{content}")
        except Exception as exc:
            scraped_content.append(f"Source URL: {url}\n[Scraping failed: {exc}]")
    state["scraped_content"] = scraped_content
    notify("scrape", "done")

    # Step 3: write
    print("Generating a draft report...")
    notify("write", "start", "Drafting the report")
    research_combined = (
        f"\nSearch Results:{state['search_results']}\n"
        f"\nScraped Content: {state['scraped_content']}\n"
    )
    state["report"] = writer_chain.invoke({"topic": topic, "research": research_combined})
    notify("write", "done")

    # Step 4: critique
    print("Critiquing the draft report...")
    notify("critique", "start", "Checking the draft against its sources")
    state["feedback"] = critique_chain.invoke({
        "topic": topic,
        "research": research_combined,
        "draft": state["report"],
    })
    notify("critique", "done")

    return state


if __name__ == "__main__":
    topic = input("Enter the topic for research and report generation: ")
    result = run_research_pipeline(topic)
    print(result["report"])
    print(result["feedback"])
