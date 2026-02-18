import os
import logging
from typing import Dict

from dotenv import load_dotenv
from google.adk.models import Gemini
from google.adk.agents import Agent, LoopAgent, SequentialAgent, ParallelAgent
from google.adk.tools import ToolContext, exit_loop

# โหลดค่า Config
load_dotenv()
model_name = os.getenv("MODEL")
print(f"Using Model: {model_name}")

# ==========================================
# 1. TOOLS (เครื่องมือ)
# ==========================================

def set_topic_tool(tool_context: ToolContext, topic: str) -> Dict[str, str]:
    """เครื่องมือสำหรับตั้งหัวข้อ (Topic) ลงใน State เพื่อให้ Agent ตัวอื่นอ่านได้"""
    print(f"📌 [System] Setting topic to: {topic}")
    # บันทึกสิ่งที่ user พิมพ์ลงในตัวแปร user_input
    tool_context.state['user_input'] = topic
    return {"result": f"Topic set to '{topic}'. Now proceeding to investigation."}

def search_wikipedia_sim(tool_context: ToolContext, query: str) -> Dict[str, str]:
    """จำลองการค้นหา Wikipedia"""
    return {"result": f"Found Wikipedia articles related to '{query}'. (Simulated data)"}

def save_positive_evidence(tool_context: ToolContext, evidence: str) -> Dict[str, str]:
    """บันทึกข้อมูลด้านบวก"""
    print(f"✅ [Admirer] Recorded: {evidence[:50]}...") 
    existing = tool_context.state.get("pos_data", "")
    tool_context.state["pos_data"] = str(existing) + "\n- " + evidence
    return {"status": "Success"}

def save_negative_evidence(tool_context: ToolContext, evidence: str) -> Dict[str, str]:
    """บันทึกข้อมูลด้านลบ"""
    print(f"❌ [Critic] Recorded: {evidence[:50]}...")
    existing = tool_context.state.get("neg_data", "")
    tool_context.state["neg_data"] = str(existing) + "\n- " + evidence
    return {"status": "Success"}

def write_verdict_file(tool_context: ToolContext, content: str) -> Dict[str, str]:
    """เขียนไฟล์สรุปผล"""
    filename = "verdict.txt"
    with open(filename, "w") as f:
        f.write(content)
    print(f"💾 [System] File '{filename}' created successfully.")
    return {"status": "File created."}

# ==========================================
# 2. AGENTS (ตัวละคร AI)
# ==========================================

# Agent 0: Topic Setter (คนรับเรื่อง) - เพิ่มตัวนี้มาแก้ Error!
topic_setter = Agent(
    name="topic_setter",
    model=Gemini(model=model_name),
    description="Sets the user topic.",
    instruction="""
    You are the receptionist. The user will give you a historical figure or event.
    Your ONLY job is to call the tool 'set_topic_tool' with the user's input.
    Do not do anything else.
    """,
    tools=[set_topic_tool]
)

# Agent 1: Admirer
admirer = Agent(
    name="admirer",
    model=Gemini(model=model_name),
    description="Researches positive achievements.",
    instruction="""
    You are 'The Admirer'. Find positive aspects of: { user_input }
    INSTRUCTIONS:
    1. Extract 3 major positive points.
    2. Use 'save_positive_evidence' to save them.
    """,
    tools=[search_wikipedia_sim, save_positive_evidence]
)

# Agent 2: Critic
critic = Agent(
    name="critic",
    model=Gemini(model=model_name),
    description="Researches negative controversies.",
    instruction="""
    You are 'The Critic'. Find negative aspects of: { user_input }
    INSTRUCTIONS:
    1. Extract 3 major negative points.
    2. Use 'save_negative_evidence' to save them.
    """,
    tools=[search_wikipedia_sim, save_negative_evidence]
)

# Agent 3: Judge
judge = Agent(
    name="judge",
    model=Gemini(model=model_name),
    description="Evaluates evidence balance.",
    instruction="""
    You are 'The Judge'. Review evidence:
    [PROS]: { pos_data? }
    [CONS]: { neg_data? }
    
    INSTRUCTIONS:
    1. If both sides have data, you MUST call 'exit_loop'.
    2. If data is missing, ask for more (Do NOT call exit_loop).
    """,
    tools=[exit_loop]
)

# Agent 4: Verdict Writer
verdict_writer = Agent(
    name="verdict_writer",
    model=Gemini(model=model_name),
    description="Writes the final report.",
    instruction="""
    Write a balanced report for 'verdict.txt' using 'write_verdict_file'.
    Based on:
    Topic: { user_input }
    PROS: { pos_data? }
    CONS: { neg_data? }
    """,
    tools=[write_verdict_file]
)

# ==========================================
# 3. WORKFLOW
# ==========================================

investigation_team = ParallelAgent(
    name="investigation_team",
    sub_agents=[admirer, critic]
)

court_room = LoopAgent(
    name="court_room",
    sub_agents=[investigation_team, judge],
    max_iterations=3
)

# เพิ่ม topic_setter เป็นด่านแรกสุด
root_agent = SequentialAgent(
    name="historical_court_system",
    description="A multi-agent historical court system.",
    sub_agents=[
        topic_setter,   # <--- ด่านแรก: รับ input เก็บใส่ user_input
        court_room,     # <--- ด่านสอง: เถียงกัน
        verdict_writer  # <--- ด่านสาม: สรุป
    ]
)
