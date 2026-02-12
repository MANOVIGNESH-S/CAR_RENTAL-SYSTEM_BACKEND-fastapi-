import base64
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from app.ai.states import AgentState
from dotenv import load_dotenv
load_dotenv()


def damage_analysis_node(state: AgentState):
    images = state.get("images", [])
    if len(images) < 2: 
        return {"messages": ["Error: Need at least 2 images (Pre & Post) to compare."]}

    mid = len(images) // 2
    pre_imgs, post_imgs = images[:mid], images[mid:]

    def scan(path):
        with open(path, "rb") as f: 
            b64 = base64.b64encode(f.read()).decode()
        msg = HumanMessage(content=[
            {"type": "text", "text": "Describe visible car damage (dents, scratches) briefly. If none, say 'Clear'."},
            {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b64}"}}
        ])

        return ChatGroq(model="meta-llama/llama-4-scout-17b-16e-instruct", temperature=0).invoke([msg]).content

    pre_report = "\n".join([f"Pre-Img {i+1}: {scan(img)}" for i, img in enumerate(pre_imgs)])
    post_report = "\n".join([f"Post-Img {i+1}: {scan(img)}" for i, img in enumerate(post_imgs)])

    judge_prompt = (
        f"Compare Pre and Post rental conditions.\n\nPRE-RENTAL:\n{pre_report}\n\nPOST-RENTAL:\n{post_report}\n\n"
        "Identify ONLY NEW damages in Post that weren't in Pre. Verdict: 'RENTER LIABLE' or 'NO NEW DAMAGE'."
    )

    result = ChatGroq(model="llama-3.3-70b-versatile").invoke([SystemMessage(content=judge_prompt)])

    return {"messages": [result]}