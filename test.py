## TEST ARXIV FETCH PAPER TOOL
from arxiv_tool import fetch_papers

TOPIC = "Reinforcement learning algorithms in agentic applications"
MAX_RESULTS = 5

paper_metadata = fetch_papers(query=TOPIC, max_results=MAX_RESULTS)

for paper in paper_metadata:
    print(paper)

## TEST RESEARCH AGENT
from agent import ResearchAgent
from dotenv import load_dotenv

load_dotenv()

TOPIC = "Reinforcement learning algorithms in agentic applications"
MAX_RESULTS = 5

agent = ResearchAgent(provider="OpenAI", debug=False)

report = agent.run(topic=TOPIC, max_papers=MAX_RESULTS, progress_callback=lambda msg: print(msg))

print(report)
