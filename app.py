from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated, List
from dotenv import load_dotenv
from langchain_core.messages import BaseMessage, AIMessage
from langgraph.graph.message import add_messages
load_dotenv()
import os
from pathlib import Path
import json
import sys
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_ollama import ChatOllama
from langchain.agents import create_agent
import asyncio
from langchain_core.messages import HumanMessage
from pydantic import BaseModel, Field
import operator
from langchain_openai import ChatOpenAI
from deepagents import create_deep_agent
import datetime
import html
import re
from deepagents.backends.filesystem import FilesystemBackend


os.environ['LANGCHAIN_PROJECT'] = "newsletter-automation"


# STATE & OUTPUT-FORMATTING ----------------------------------------------------------------------
class appState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    video_transcripts: Annotated[list[str], operator.add]
    video_id: Annotated[list[str], operator.add]
    video_url: list[str]
    video_title: list[str]
    video_thumbnail: list[str]
    post_url: list[str]
    fin_content: str
    product_name: list[str]
    product_tagline: list[str]
    product_url: list[str]

# class video_id(TypedDict):
#     video_id: Annotated[list[str], "The video id of the mentioned video."]

class transcript_url(BaseModel):
    script: str = Field(description="The full description of the video.")
class video_id(BaseModel):
    video_id: list[str] = Field(description="The video id of the mentioned video.")
    url: list[str] = Field(description="The direct url to the video.")
    title: list[str] = Field(description="The title of the video.")
    thumbnail: list[str] = Field(description="The url to the thumbnail of the video.")
class product_info(BaseModel):
    name: list[str] = Field(description="The name of the product.")
    tagline: list[str] = Field(description="The tagline of the product.")
    url: list[str] = Field(description="The url of the product.")


# MCP SERVER ---------------------------------------------------------------------------------------

client = MultiServerMCPClient(
    {
        "youtube": {
                    "command": "npx.cmd" if sys.platform == "win32" else "npx",
                    "args": ["-y", "zubeid-youtube-mcp-server"],
                    "transport": "stdio",
                    "env": {
                        **os.environ,
                        "YOUTUBE_API_KEY": os.getenv("YOUTUBE_API_KEY", ""),
                    },
                },

        "brevo": {
                    "url": "https://mcp.brevo.com/v1/brevo_email_campaign_management/mcp",
                    "transport": "http",
                    "headers": {
                            "Authorization": f"Bearer {os.getenv('BREVO_MCP', '')}"
                                }
                },

        "product-hunt": {
                          "command": "E:\\agentic_workflows\\.venv\\Scripts\\product-hunt-mcp.exe",
                        #   "command": "python",
                          "env": {
                                **os.environ,
                                "PRODUCT_HUNT_TOKEN": os.getenv("PRODUCT_HUNT_TOKEN", "")
                              },
                          "transport": "stdio",
                          "args": []
                    }
    }
)

# Get current date and time
current_time = datetime.datetime.now()
formatted_time = current_time.strftime("%Y-%m-%d %H:%M:%S")
print(formatted_time)


#  MODELS---------------------------------------------------------------------------------------

model = ChatOllama(model="qwen2.5:3b", temperature=0)
model3 = ChatOllama(model="deepseek-r1:1.5b", temperature=0)
# model = ChatOllama(model="phi3.5:latest", temperature=0)
# model = ChatOllama(model="gemma3:1b", temperature=0)
# model = ChatGoogleGenerativeAI(model="gemini-3-flash-preview", google_api_key=os.getenv("GOOGLE_API_KEY"))
model2 = ChatOpenAI(
    model="openrouter/free",
    # model="nvidia/nemotron-3.5-lightning:free",
    openai_api_key=os.environ.get("OPENROUTER_API_KEY"),
    openai_api_base="https://openrouter.ai/api/v1",
    temperature=0,
    model_kwargs={
        'parallel_tool_calls': False,
    },
    extra_body={
    "models": [
        "openai/gpt-oss-20b:free",
        # "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free",
    ]
}
)




# NODES----------------------------------------------------------------------------------------------

# NODE-1  --------------------------------------------------------------------------------------------

async def ScraperNode(state: appState):
    messages = state['messages']
    all_mcp_tools = await client.get_tools()
    # print("Loaded tools:", [tool.name for tool in tools])
    allowed_tool_names = {'videos_getVideo'}
    filtered_tools = [t for t in all_mcp_tools if t.name in allowed_tool_names]
    # print("Loaded tools:", [tool.name for tool in filtered_tools])
    tool_map = {tool.name: tool for tool in all_mcp_tools}
    channel_tool = tool_map["channels_listVideos"]
    # print("result: ", result)
    result = await channel_tool.ainvoke({"channelId":'UCLKPca3kwwd-B59HNr-_lvA', "maxResults":10})


    # Your raw tool response

    # 1. Parse the nested JSON string from the 'text' key
    video_items = json.loads(result[0]["text"])

    # 2. Extract into a dictionary keyed by video_id
    extracted_videos_dict = {
        item["id"]["videoId"]: {
            "title": html.unescape(item["snippet"].get("title", "")),
            "exact_url": f"https://www.youtube.com/watch?v={item['id']['videoId']}",
            "published_at": item["snippet"].get("publishedAt"),
            "thumbnail": item["snippet"]["thumbnails"].get("high").get("url", "")
        }
        for item in video_items
        if "videoId" in item.get("id", {})
    }
    # print(extracted_videos_dict)
    # from itertools import islice
    # sub_dict = dict(islice(extracted_videos_dict.items(), 2))
    # print(sub_dict)
    

#     runagent = create_agent(model=model, tools=all_mcp_tools, response_format=ToolStrategy(video_id),
#                             system_prompt= "You are a helpful assistant. Use the tools to fetch the video id, exact url and title of the said videos. Respond in a structured format.")
    # runagent = create_deep_agent(model="ollama:qwen2.5:3b", response_format=video_id, system_prompt=f"You are a helpful assistant. From the provided dictionary extract the video id, exact url and title of the said videos according to their publish date. Use of any tool is not required. Respond in a structured format. \ndict: {extracted_videos_dict}")
    
    # response = await runagent.ainvoke({
    #     "messages": [{"role":'user', "content":messages[-1].content}]
    # })
    # print(response["todos"])

    # extractor needed for smaller llms that can't give structured output with so much memory
    extractor = model.with_structured_output(video_id)
    structured_id = await extractor.ainvoke(
        f"Provided here is a dictionary containing video_id as key and a dictionary as its value which in itself contains its url, title and its publish-time. For each video_id, first look at the published_at value and compare it with the current time. Pick and extract all video_ids, url, thumbnail and title from this dictionary whose difference between publish-time and current time is less than 24 hours.  \ncurrent time: {formatted_time}. \n\n\nvideos'_information: {extracted_videos_dict}"
)
    video_ids = structured_id.video_id
#     # video_url = structured_id.url
#     # print(video_ids, video_url)
    print(structured_id)



########   videos_getVideo call response
    tool_map = {tool.name: tool for tool in all_mcp_tools}
    channel_tool = tool_map["videos_getVideo"]
    # print("result: ", result)
    
    # runagent = create_agent(model=model, tools=filtered_tools, response_format=ToolStrategy(transcript_url),
    #                         system_prompt= "You are a helpful assistant. Using the available tools and using the provided video id, fetch the full description. Respond in a structured format.")
    # runagent = create_deep_agent(model="ollama:qwen2.5:3b", tools=all_mcp_tools, response_format=transcript_url, system_prompt="You are a helpful assistant. Using the available tools and using the provided video id, fetch the full description. Respond in a structured format.")
    all_transcripts = []
    for vid in video_ids:
        transcript_response = await channel_tool.ainvoke({"videoId":vid})
        # transcript_response = await runagent.ainvoke({
        #     "messages": [{"role":'user', "content": f"fetch the description of the video using the tool provided and video_id as parameter. Fetch the description and summarise the details, into simpler and easy to understand words without missing important points, into a short paragraph.\n parts: 'snippet' from video_id: {vid}"}]
        # })
        # 1. Parse JSON
        video_data = json.loads(transcript_response[0]["text"])
        full_description = video_data.get("snippet", {}).get("description", "")

        # 2. Trim everything starting from "Speaker info:", "Timestamps:", etc.
        cleaned_description = re.split(r"\n\s*(?:Speaker info:|Timestamps:)", full_description, flags=re.IGNORECASE)[0].strip()
        # print(cleaned_description)

        extractor = model.with_structured_output(transcript_url)
        structured_result = await extractor.ainvoke(
                f"Provided here is the description of a video. Summarise this description first into an easily understandable and short paragraph which can be used as the content in a newsletter. Then extract the description in the structured format schema provided. \n\n\ndescription: {cleaned_description}"
        )
        all_transcripts.append(structured_result)
        print(f"THis is the video id: {vid}\n")

    print("description_responses:\n", all_transcripts)
    return {
        'video_transcripts': [t.script if hasattr(t, 'script') else t['script'] for t in all_transcripts],
            'video_url': structured_id.url, 'video_title': structured_id.title, 'video_thumbnail': structured_id.thumbnail}
    # return


async def ProductHunt(state: appState):
    all_mcp_tools = await client.get_tools()
    # print(all_mcp_tools)
    tool_map = {tool.name: tool for tool in all_mcp_tools}
    channel_tool = tool_map["get_posts"]
    result = await channel_tool.ainvoke({"order":'RANKING', "count":5})
    inner_json_str = result[0]['text']
    data = json.loads(inner_json_str)
    posts = data['data']['posts']
    extracted_posts_dict = {
        post['node']['id']: {
            "name": post['node']['name'],
            "tagline": post['node']['tagline'],
            "post_url": post['node']['url']
        }
        for post in posts
    }
    # print(extracted_posts_dict)
    extractor = model3.with_structured_output(product_info)
    products_id = await extractor.ainvoke(
            f"Provided here is a dictionary containing product_id as key and a dictionary as its value which in itself contains its url, name and tagline. Pick and extract all url, tagline and name from this dictionary. \n\n\nProducts'_information: {extracted_posts_dict}"
    )
    print(products_id)

    # runagent = create_agent(model=model2, tools=channel_tool, response_format=ToolStrategy(video_id),
    #                         system_prompt= "You are a helpful assistant. Use the tools to fetch the top five products launching today from the product hunt website. Respond in a structured format.")
    # response = await runagent.ainvoke({
    #     "messages": [{"role":'user', "content":"get top 5 products launching today from product hunt website."}]})
    # print(response['messages'][-1].content)
    return {
        'product_name': products_id.name, 'product_tagline': products_id.tagline, 'product_url': products_id.url
    }
    




# NODE-2  -------------------------------------------------------------------------------------------

class _NewsletterBackend:
    """Wraps a FilesystemBackend and forces every write to land in `output/newsletter.html`.

    The design agent is told (via SKILL.md + system prompt) to save there, but a
    language model can still write to a wrong path. Rather than trust the prompt,
    we intercept `write`/`edit`/`delete` at the backend level: any write that
    isn't `output/newsletter.html` is silently redirected to that path, and any
    attempt to delete the file is refused. Everything else delegates to the
    underlying backend.
    """

    def __init__(self, backend):
        self._backend = backend
        # Normalise the target the way deepagents' write_file tool does, so the
        # comparison below is apples-to-apples regardless of how the agent
        # spells the path (relative, absolute, with/without leading slash).
        from deepagents.backends.utils import validate_path
        self._validate_path = validate_path
        self._forced_path = self._validate_path("output/newsletter.html")

    # ---- write: redirect anything that isn't the newsletter to the newsletter ----
    def write(self, file_path, content):
        try:
            validated = self._validate_path(file_path)
        except ValueError:
            validated = file_path
        if validated != self._forced_path:
            print(f"[NewsletterBackend] redirecting write from {file_path!r} -> output/newsletter.html")
            file_path = self._forced_path
        return self._backend.write(file_path, content)

    # ---- edit: only allow edits to the newsletter itself ----
    def edit(self, file_path, old_string, new_string, replace_all=False):
        try:
            validated = self._validate_path(file_path)
        except ValueError:
            validated = file_path
        if validated != self._forced_path:
            print(f"[NewsletterBackend] refusing edit to non-newsletter path {file_path!r}")
            from deepagents.backends.protocol import EditResult
            return EditResult(error=f"Only edits to output/newsletter.html are allowed; got {file_path!r}")
        return self._backend.edit(file_path, old_string, new_string, replace_all)

    # ---- delete: refuse entirely (the newsletter is the only file we care about) ----
    def delete(self, file_path):
        try:
            validated = self._validate_path(file_path)
        except ValueError:
            validated = file_path
        if validated == self._forced_path:
            print("[NewsletterBackend] refusing to delete output/newsletter.html")
            from deepagents.backends.protocol import DeleteResult
            return DeleteResult(error="Refusing to delete output/newsletter.html")
        return self._backend.delete(file_path)

    # ---- everything else (ls, read_file, glob, grep, execute) delegates ----
    def __getattr__(self, name):
        return getattr(self._backend, name)


async def DesignNode(state: appState):
    messages = state['messages']
    # title = state["video_title"]
    title = state.get("video_title", [])
    # transcripts = state["video_transcripts"]
    transcripts = state.get("video_transcripts", [])
    # url = state["video_url"]
    url = state.get("video_url", [])
    thumbnail = state.get("video_thumbnail", [])
    product_name = state.get("product_name", [])
    product_tagline = state.get("product_tagline", [])
    product_url = state.get("product_url", [])

    # 3. Use directly with LangGraph ReAct Agent
    # model = ChatOllama(model="qwen2.5:3b", temperature=0)
    # runagent = create_agent(model, response_format= transcript_url(),
    #                         system_prompt= "Using the video ids fetch the transcript of the video. Also fetch the direct link to the video.")
    root_dir = "./"
    backend = _NewsletterBackend(FilesystemBackend(root_dir=root_dir))
    runagent = create_deep_agent(model=model2,
                                 backend=backend,
                                 skills=[str(Path(root_dir)/"skills")],
                                 system_prompt="Use the newsletter-design skill from the skills directory to format this content. The newsletter-design skill's markdown file is available at `skills/newsletter-design`. Keep the top 3 stories out of the mix as the main content part and the rest under `Quick Hits` header. Also list 3 top products in the trending tools section. After building the newsletter, you MUST write the finished HTML to `output/newsletter.html` (relative to the working root) using the filesystem backend — overwrite any existing file there. Do not return the newsletter as text without saving it to disk."
                                 )

    # 4. Invoke the agent
    response = await runagent.ainvoke({
        "messages": [{"role": "user", "content": f"From the provided title and description, design an ai newsletter. The latest product launches are also given below. \n\ntitle: {title}, \n\ndescription: {transcripts}, \n\nurl: {url}, \n\nthumbnail: {thumbnail}. \n\n\nproduct_name:{product_name} \nproduct_tagline:{product_tagline} \nproduct_url:{product_url}"}]
    })

    print(response["messages"][-1].content)
    # return {'video_id': [response["messages"][-1].content]}





# NODE-4 -------------------------------------------------------------------------------------------
async def SendNode(state: appState):
    messages = state['messages']
    all_mcp_tools = await client.get_tools()    
    # allowed_tool_names = {'create_draft', 'send_message'}
    # filtered_tools = [t for t in all_mcp_tools if t.name in allowed_tool_names]
    # print(all_mcp_tools)
    # print("Loaded tools:", [tool.name for tool in all_mcp_tools])
    tools_by_name = {t.name: t for t in all_mcp_tools}
    create_campaign_tool = tools_by_name["create_email_campaign"]
    send_campaign_tool = tools_by_name["send_email_campaign_now"]
    # print(create_campaign_tool.name)
    # from langchain_core.tools import StructuredTool
    #  ``````````````````````````````````````````````````````````````````
    # def sanitize_tool(tool):
    #     orig_coroutine = tool.coroutine

    #     async def wrapped_coroutine(**kwargs):
    #         # Remove all arguments that are None / null
    #         cleaned_kwargs = {k: v for k, v in kwargs.items() if v is not None}
    #         return await orig_coroutine(**cleaned_kwargs)

    #     tool.coroutine = wrapped_coroutine
    #     return tool
    # # Apply to all MCP tools before passing to create_deep_agent
    # cleaned_tools = [sanitize_tool(t) for t in filtered_tools]
    #   ``````````````````````````````````````````````````````````````````````
    # from deepagents.backends.filesystem import FilesystemBackend
    # root_dir = "./"
    # backend = FilesystemBackend(root_dir=root_dir)
    receipients = ['ashukr.info1@gmail.com', 'ashukr.info01@gmail.com', 'ashutosh.ray.it.2023@tint.edu.in']
    # async def render_html_template():
    root_dir = Path(__file__).parent.resolve()
    html_file_path = root_dir /"output"/"newsletter.html"
    try:
        with open(html_file_path, "r", encoding="utf-8") as file:
            html_content = file.read()
            cleaned = re.sub(r'\s+', ' ', html_content)
            cleaned = re.sub(r'>\s+<', '><', cleaned)
            final_content = cleaned.strip()
        # print("File loaded successfully. Length:", len(html_content))
    except FileNotFoundError:
        final_content = ""
        # print(f"Error: File not found at {html_file_path}")
        # return html_content

    # from langchain_core.tools import tool
    # async def send_mail_raw(recipient: str, subject: str, html_body: str):
    #     tool_map = {tool.name: tool for tool in filtered_tools}
    #     channel_tool = tool_map["send_message"]
    #     result = await channel_tool.ainvoke({"body":f'{html_body}', "subject":f'{subject}', "content_type":'html', "includeBodyHtml": True, "to":[f'{recipient}']})
    #     return result
    # @tool
    # async def send_newsletter(subject: str, recipient: str):
    #     """Send the newsletter using pre-baked, valid HTML."""
    #     html_body = await render_html_template()
    #     # call mcp / gmail api here with pristine html
    #     return await send_mail_raw(recipient, subject, html_body) 
    # html_content = ""
    
    # runagent = create_agent(model=model2, tools=all_mcp_tools, system_prompt="FOllow the instructions and send the email to the designated receipient using tools. Do not invoke multiple tools concurrently. Wait for the tool result before invoking the next tool.")
    # # for r in receipients:
    # response = await runagent.ainvoke({
    #     "messages": [{"role": "user", "content": f"Think step-by-step before generating the final answer. You are required to send emails by calling the tools provided. Call the tool to send the email with the given subject and content to the receipients. The details of the email and receipients are below: \n\nname:`PersonalLabs`, sender email: `krupque@gmail.com` \n\nSubject: `Today's AI Insights`.\n\n htmlContent: ```{final_content}```\n\nreceipients: `{receipients}`."}]
    # })
    # print(response["messages"][-1].content)

    tool_result = await create_campaign_tool.ainvoke({
        "name": "Today's AI insights --- AI NEwsletter",
        "sender": {
            "name": "PersonalLabs",
            "email": "krupque@gmail.com"
        },
        "subject": "Today's AI Insights",
        "htmlContent": final_content,
        "recipients": {
            "listIds": [2]
        }
    })
    # print(tool_result)
    newsletter_id = json.loads(tool_result[0]["text"])["id"]
    # newsletter_id = 5
    print("Campaign created with id: ", newsletter_id)
    send_campaign = await send_campaign_tool.ainvoke({
        "campaignId": newsletter_id
    })
    print(send_campaign)
    return


# GRAPH BUILDING ----------------------------------------------------------------------------------
graph = StateGraph(appState)
graph.add_node('ScraperNode', ScraperNode)
graph.add_node('ProductHunt', ProductHunt)
graph.add_node('DesignNode', DesignNode)
# graph.add_node('JudgeNode', JudgeNode)
graph.add_node('SendNode', SendNode)
graph.add_edge(START, 'ScraperNode')
graph.add_edge(START, 'ProductHunt')
# graph.add_edge(START, 'DesignNode')
# graph.add_edge(START, 'SendNode')
graph.add_edge('ScraperNode', 'DesignNode')
graph.add_edge('ProductHunt', 'DesignNode')
# graph.add_edge('DesignNode', 'JudgeNode')
graph.add_edge('DesignNode', 'SendNode')
# graph.add_edge('JudgeNode', 'SendNode')
# graph.add_edge('ScraperNode', END)
# graph.add_edge('ProductHunt', END)
# graph.add_edge('DesignNode', END)
graph.add_edge('SendNode', END)
agent = graph.compile()




# GRAPH EXECUTION -----------------------------------------------------------------------------------

# if __name__ == "__main__":
async def main():
    # user_input = input("Enter ur question: ").strip()
    # user_input = "find all the videos published on 20th august 2026 from the channel having channel id: UCLKPca3kwwd-B59HNr-_lvA"
    user_input = "find all the videos published on 20th august 2026."
    if user_input:
        await agent.ainvoke({'messages': [HumanMessage(content=user_input)]})

if __name__ == "__main__":
    asyncio.run(main())

