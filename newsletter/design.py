"""The design node and its write-guarding filesystem backend.

``DesignNode`` hands scraped video/Product Hunt content to a deep agent
backed by the ``newsletter-design`` skill, which produces the finished HTML
newsletter and saves it to ``output/newsletter.html``.

``_NewsletterBackend`` wraps the agent's ``FilesystemBackend`` and forces
every write to land in that one file. The agent is told (via SKILL.md and
the system prompt) to save there, but a language model can still write to a
wrong path. Rather than trust the prompt, we intercept
``write``/``edit``/``delete`` at the backend level: any write that isn't
``output/newsletter.html`` is silently redirected to that path, and any
attempt to delete the file is refused. Everything else delegates.
"""

from pathlib import Path

from deepagents import create_deep_agent
from deepagents.backends.filesystem import FilesystemBackend

from newsletter.models import model3
from newsletter.state import appState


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
            print(
                f"[NewsletterBackend] redirecting write from {file_path!r} -> output/newsletter.html"
            )
            file_path = self._forced_path
        return self._backend.write(file_path, content)

    # ---- edit: only allow edits to the newsletter itself ----
    def edit(self, file_path, old_string, new_string, replace_all=False):
        try:
            validated = self._validate_path(file_path)
        except ValueError:
            validated = file_path
        if validated != self._forced_path:
            print(
                f"[NewsletterBackend] refusing edit to non-newsletter path {file_path!r}"
            )
            from deepagents.backends.protocol import EditResult

            return EditResult(
                error=f"Only edits to output/newsletter.html are allowed; got {file_path!r}"
            )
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
    """Turn scraped content into the finished HTML newsletter.

    Hands video transcripts, urls, thumbnails and Product Hunt launches to a
    deep agent pointed at the ``newsletter-design`` skill. The agent builds
    the newsletter and saves it to ``output/newsletter.html`` via the
    filesystem backend (wrapped in ``_NewsletterBackend`` so stray writes
    are redirected there).
    """
    messages = state["messages"]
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
    backend = FilesystemBackend(root_dir=root_dir)
    runagent = create_deep_agent(
        model=model3,
        backend=backend,
        skills=[str(Path(root_dir) / "skills")],
        system_prompt=(
            "Use the newsletter-design skill from the skills directory to format this content. "
            "The newsletter-design skill's markdown file is available at `skills/newsletter-design`. "
            "Keep the top 3 stories out of the mix as the main content part and the rest under "
            "`Quick Hits` header. Also list 3 top products in the trending tools section. "
            "After building the newsletter, you MUST write the finished HTML to "
            "`output/newsletter.html` (relative to the working root) using the filesystem backend "
            "— overwrite any existing file there. Do not return the newsletter as text without "
            "saving it to disk."
        ),
    )

    # 4. Invoke the agent
    response = await runagent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        f"From the provided title and description, design an ai newsletter. "
                        f"The latest product launches are also given below. \n\ntitle: {title}, "
                        f"\n\ndescription: {transcripts}, \n\nurl: {url}, \n\nthumbnail: {thumbnail}. "
                        f"\n\n\nproduct_name:{product_name} \nproduct_tagline:{product_tagline} "
                        f"\nproduct_url:{product_url}"
                    ),
                }
            ]
        }
    )

    print(response["messages"][-1].content)
    # return {'video_id': [response["messages"][-1].content]}