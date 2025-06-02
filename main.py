import os
import json
import re
from langchain.agents import initialize_agent, AgentType
from langchain_community.tools import TavilySearchResults
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.schema import HumanMessage
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from dotenv import load_dotenv
load_dotenv()
GOOGLE_API_KEY=os.getenv("GOOGLE_API_KEY")
SENDGRID_API_KEY=os.getenv("SENDGRID_API_KEY")
TAVILY_API_KEY=os.getenv("TAVILY_API_KEY")
if not GOOGLE_API_KEY or not SENDGRID_API_KEY or not TAVILY_API_KEY:
    raise ValueError("Please set the environment variables GOOGLE_API_KEY, SENDGRID_API_KEY, and TAVILY_API_KEY.")
llm = ChatGoogleGenerativeAI(model="gemini-2.0-flash", temperature=0.7)
web_search = TavilySearchResults(search_depth="advanced")
#Our Search Agent
search_agent = initialize_agent(
    tools=[web_search],
    llm=llm,
    agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
    handle_parsing_errors=True,
)
def search_and_summarize(query: str) -> str:
    INSTRUCTIONS = f"""
You are an AI research analyst. When given a topic:

1. Search using Tavily and analyze 9-10 reliable, academic, or official sources.
2. Structure the summary into:
   <h2>1. Introduction</h2>
   <h2>2. Current Trends</h2>
   <h2>3. Sector-wise Applications</h2>
   <h2>4. Challenges & Ethics</h2>
   <h2>5. Future Outlook</h2>

3. Identify consensus and disagreements between sources.
4. Highlight recent breakthroughs and unresolved challenges.
5. Include expert opinions or quotes if found.
6. Use active hyperlinks: <a href="URL">Title</a>.
7. Use <strong> or <em> to emphasize key points.
8. Add a <h2>References</h2> section with numbered sources.
9. Strictly return clean HTML only, no markdown or code blocks.
10. Keep total word count under 3000.
11. Prioritize peer-reviewed papers, official whitepapers, and expert-authored articles.
12. Provide more and more references
"""
    prompt = f"{INSTRUCTIONS}\n\nQuery: \"{query}\""
    response = search_agent.invoke(prompt)
    return response['output']


def clean_html_output(raw_output: str) -> str:
    cleaned = re.sub(r"^```html\s*|```$", "", raw_output.strip(), flags=re.MULTILINE)
    return cleaned.strip()

#Generate Email Agents
def generate_email_html_subject(report_html: str) -> dict:
    prompt = f"""
You are a professional email formatter. Convert the following HTML-formatted report into a formal email body using clean HTML with:
- A short summary at the top (<p>)
- Section headings (<h2>)
- Bullet points (<ul><li>)
- Proper links (<a href="">)
- Emphasis with <strong> or <em>
- Clear reference section at the end
Also, provide a suitable subject line.
Return JSON with keys "subject" and "html".

Report:
\"\"\"{report_html}\"\"\"
"""
    response = llm.invoke([HumanMessage(content=prompt)])

    try:
        email_data = json.loads(response.content)
    except json.JSONDecodeError:
        email_data = {
            "subject": "AI Report Summary",
            "html": report_html
        }

    email_data["html"] = clean_html_output(email_data["html"])
    return email_data

#Email Send Agent
def send_email(subject: str, html_content: str, to_email: str, from_email: str):
    sg_api_key = os.getenv("SENDGRID_API_KEY")
    if not sg_api_key:
        raise ValueError("Missing SENDGRID_API_KEY in environment variables.")

    message = Mail(
        from_email=from_email,
        to_emails=to_email,
        subject=subject,
        html_content=html_content
    )
    try:
        sg = SendGridAPIClient(sg_api_key)
        response = sg.send(message)
        print("Email sent successfully with the research summary.")
    except Exception as e:
        print(f"Error sending email: {e}")

if __name__ == "__main__":
    query = "give me resaerch about humans"
    summary_html = search_and_summarize(query)
    email_data = generate_email_html_subject(summary_html)
    send_email(
        subject=email_data["subject"],
        html_content=email_data["html"],
        to_email="ikramhashmi1111@gmail.com",
        from_email="socialwork0305@gmail.com"
    )