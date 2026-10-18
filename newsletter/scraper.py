"""The two scraping nodes: ``ScraperNode`` and ``ProductHunt``.

Both are async LangGraph nodes that pull data from MCP servers and push it
into ``appState``. They accept injected ``mcp_client`` / ``extractor_model``
arguments so tests can swap in a fake client and a deterministic model
instead of the live YouTube MCP + free-tier LLM.
"""

import datetime
import html
import json
import re

from newsletter.config import YOUTUBE_CHANNEL_ID
from newsletter.mcp import client
from newsletter.models import model2
from newsletter.state import appState, product_info, transcript_url, video_id

# Pinned reference time for the 24h filter. The canned eval fixtures have
# fixed publishedAt dates, so the live "now" would filter everything out.
# Tests rely on this default so they don't have to pass reference_time on
# every call.
curr_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
print(curr_time)


async def ScraperNode(
    state: appState,
    mcp_client=None,
    extractor_model=None,
    reference_time=None,
):
    """Pull the latest videos from the configured YouTube channel.

    Fetches the channel's most recent videos, filters to those published
    within 24h of ``reference_time`` (default: module-level ``curr_time``),
    then fetches each video's description and summarises it via the
    extractor model. Returns the transcripts, ids, urls, titles and
    thumbnails into ``appState``.
    """
    client_to_use = mcp_client if mcp_client is not None else client
    # The 24h filter compares publishedAt against this timestamp. It defaults
    # to the module-level `DEFAULT_REFERENCE_TIME`, but tests pin it so
    # the canned fixtures (which have fixed publishedAt dates) stay "recent".
    ref_time = reference_time if reference_time is not None else curr_time
    all_mcp_tools = await client_to_use.get_tools()
    tool_map = {tool.name: tool for tool in all_mcp_tools}
    channel_tool = tool_map["channels_listVideos"]
    result = await channel_tool.ainvoke(
        {"channelId": YOUTUBE_CHANNEL_ID, "maxResults": 10}
    )

    # 1. Parse the nested JSON string from the 'text' key
    video_items = json.loads(result[0]["text"])

    # 2. Extract into a dictionary keyed by video_id
    extracted_videos_dict = {
        item["id"]["videoId"]: {
            "title": html.unescape(item["snippet"].get("title", "")),
            "exact_url": f"https://www.youtube.com/watch?v={item['id']['videoId']}",
            "published_at": item["snippet"].get("publishedAt"),
            "thumbnail": item["snippet"]["thumbnails"].get("high").get("url", ""),
        }
        for item in video_items
        if "videoId" in item.get("id", {})
    }

    # extractor needed for smaller llms that can't give structured output with so much memory
    # Tests can pass a faster/deterministic model via extractor_model.
    extractor_model_to_use = extractor_model if extractor_model is not None else model2
    extractor = extractor_model_to_use.with_structured_output(video_id)
    structured_id = await extractor.ainvoke(
        f"Provided here is a dictionary containing video_id as key and a dictionary as its value which in itself contains its url, title and its publish-time. For each video_id, first look at the published_at value and compare it with the current time. Pick and extract all video_ids, url, thumbnail and title from this dictionary whose difference between publish-time and current time is less than 24 hours. Pick more than 3 stories from the pool provided. No less than 3 stories will be acceptable more than 3 stories is good.  \ncurrent time: {ref_time}. \n\n\nvideos'_information: {extracted_videos_dict}"
    )
    video_ids = structured_id.video_id
    print(structured_id)

    ########   videos_getVideo call response
    channel_tool = tool_map["videos_getVideo"]
    all_transcripts = []
    for vid in video_ids:
        transcript_response = await channel_tool.ainvoke({"videoId": vid})
        # 1. Parse JSON
        video_data = json.loads(transcript_response[0]["text"])
        full_description = video_data.get("snippet", {}).get("description", "")

        # 2. Trim everything starting from "Speaker info:", "Timestamps:", etc.
        cleaned_description = re.split(
            r"\n\s*(?:Speaker info:|Timestamps:)", full_description, flags=re.IGNORECASE
        )[0].strip()

        extractor = extractor_model_to_use.with_structured_output(transcript_url)
        structured_result = await extractor.ainvoke(
            f"Provided here is the description of a video. Summarise this description first into an easily understandable and short paragraph which can be used as the content in a newsletter. Then extract the description in the structured format schema provided. \n\n\ndescription: {cleaned_description}"
        )
        all_transcripts.append(structured_result)
        print(f"THis is the video id: {vid}\n")

    print("description_responses:\n", all_transcripts)
    return {
        "video_transcripts": [
            t.script if hasattr(t, "script") else t["script"] for t in all_transcripts
        ],
        "video_id": video_ids,
        "video_url": structured_id.url,
        "video_title": structured_id.title,
        "video_thumbnail": structured_id.thumbnail,
    }


async def ProductHunt(state: appState):
    """Pull today's trending Product Hunt launches into ``appState``."""
    all_mcp_tools = await client.get_tools()
    tool_map = {tool.name: tool for tool in all_mcp_tools}
    channel_tool = tool_map["get_posts"]
    result = await channel_tool.ainvoke({"order": "RANKING", "count": 5})
    inner_json_str = result[0]["text"]
    data = json.loads(inner_json_str)
    posts = data["data"]["posts"]
    extracted_posts_dict = {
        post["node"]["id"]: {
            "name": post["node"]["name"],
            "tagline": post["node"]["tagline"],
            "post_url": post["node"]["url"],
        }
        for post in posts
    }
    extractor = model2.with_structured_output(product_info)
    products_id = await extractor.ainvoke(
        f"Provided here is a dictionary containing product_id as key and a dictionary as its value which in itself contains its url, name and tagline. Pick and extract all url, tagline and name from this dictionary. \n\n\nProducts'_information: {extracted_posts_dict}"
    )
    print(products_id)
    return {
        "product_name": products_id.name,
        "product_tagline": products_id.tagline,
        "product_url": products_id.url,
    }