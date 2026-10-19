"""The send node: reads the rendered newsletter and emails it out.

``SendNode`` reads ``output/newsletter.html`` (minifies whitespace), then
creates and sends an email campaign via the Brevo MCP tools
(``create_email_campaign`` / ``send_email_campaign_now``) to the
config-hardcoded recipient list.
"""

import json
import re
from pathlib import Path

from newsletter.config import CAMPAIGN_SUBJECT, MAIL_LIST_IDS, SENDER_EMAIL, SENDER_NAME
from newsletter.mcp import client
from newsletter.state import appState


async def SendNode(state: appState):
    """Create + send the email campaign built by the design node.

    Reads the rendered HTML from ``output/newsletter.html`` (relative to the
    repo root), minifies whitespace, then calls the Brevo MCP tools to create
    a campaign and send it immediately.
    """
    messages = state["messages"]
    all_mcp_tools = await client.get_tools()
    # allowed_tool_names = {'create_draft', 'send_message'}
    # filtered_tools = [t for t in all_mcp_tools if t.name in allowed_tool_names]
    # print(all_mcp_tools)
    # print("Loaded tools:", [tool.name for tool in all_mcp_tools])
    tools_by_name = {t.name: t for t in all_mcp_tools}
    create_campaign_tool = tools_by_name["create_email_campaign"]
    send_campaign_tool = tools_by_name["send_email_campaign_now"]
    # print(create_campaign_tool.name)
    # receipients = ['ashukr.info1@gmail.com', 'ashukr.info01@gmail.com', 'ashutosh.ray.it.2023@tint.edu.in']
    # async def render_html_template():
    # NOTE: this module lives in newsletter/, so __file__'s parent is the
    # package dir; the repo root is the parent of that. Keep the two-level
    # resolution so output/ still resolves to <repo>/output/.
    root_dir = Path(__file__).parent.parent.resolve()
    html_file_path = root_dir / "output" / "newsletter.html"
    try:
        with open(html_file_path, "r", encoding="utf-8") as file:
            html_content = file.read()
            cleaned = re.sub(r"\s+", " ", html_content)
            cleaned = re.sub(r">\s+<", "><", cleaned)
            final_content = cleaned.strip()
        # print("File loaded successfully. Length:", len(html_content))
    except FileNotFoundError:
        final_content = ""
        # print(f"Error: File not found at {html_file_path}")
        # return html_content

    # runagent = create_agent(model=model2, tools=all_mcp_tools, system_prompt="FOllow the instructions and send the email to the designated receipient using tools. Do not invoke multiple tools concurrently. Wait for the tool result before invoking the next tool.")
    # # for r in receipients:
    # response = await runagent.ainvoke({
    #     "messages": [{"role": "user", "content": f"Think step-by-step before generating the final answer. You are required to send emails by calling the tools provided. Call the tool to send the email with the given subject and content to the receipients. The details of the email and receipients are below: \n\nname:`PersonalLabs`, sender email: `krupque@gmail.com` \n\nSubject: `Today's AI Insights`.\n\n htmlContent: ```{final_content}```\n\nreceipients: `{receipients}`."}]
    # })
    # print(response["messages"][-1].content)

    tool_result = await create_campaign_tool.ainvoke(
        {
            "name": "Today's AI insights --- AI NEwsletter",
            "sender": {
                "name": SENDER_NAME,
                "email": SENDER_EMAIL,
            },
            "subject": CAMPAIGN_SUBJECT,
            "htmlContent": final_content,
            "recipients": {
                "listIds": MAIL_LIST_IDS,
            },
        }
    )
    # print(tool_result)
    newsletter_id = json.loads(tool_result[0]["text"])["id"]
    # newsletter_id = 5
    print("Campaign created with id: ", newsletter_id)
    send_campaign = await send_campaign_tool.ainvoke(
        {
            "campaignId": newsletter_id,
        }
    )
    print(send_campaign)
    return