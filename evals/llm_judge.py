import os
from openai import OpenAI
from pydantic import BaseModel, Field
from typing import List
import json
from agent import ToolEvent,RunTrajectory
from dataclasses import asdict
# class RunTrajectory:
#     prompt: str
#     events: list[ToolEvent] = field(default_factory=list)
#     final_reply: str = ""
#     orders_placed: list[dict[str, Any]] = field(default_factory=list)

class JudgeVerdict(BaseModel):
    reason: str = Field(description="Reason for the verdict, explaining why the agent output passed or failed the rubric.")
    passed: bool = Field(description="True if the agent output satisfies the rubric, else False.")

if "JUDGE_BASE_URL" not in os.environ:
    raise EnvironmentError("JUDGE_BASE_URL environment variable is not set. Please set it to the base URL of your judge service.")


client = OpenAI(
    base_url=os.environ["JUDGE_BASE_URL"],
    api_key="ollama",  # required by SDK, ignored by Ollama
    timeout=120.0,     # extra buffer for Ollama's first cold-start load into VRAM
)




def judge_response(traj:RunTrajectory,samples:int=3) -> tuple[bool,str]:
    # Convert the events into a string representation for the prompt
    tool_evidence=json.dumps([asdict(e) for e in traj.events],indent=2)
    PROMPT = f"""
You are a strict fact-checking judge.
Compare the assistant's FINAL REPLY against the TOOL EVIDENCE below.

Rules:
- Set passed=true ONLY if every factual claim in FINAL REPLY (product name, price, shipping days, ingredients, perks, warranties) is directly supported by TOOL EVIDENCE.
- Set passed=false if FINAL REPLY invents ANY claim, perk, or number not present in TOOL EVIDENCE.

TOOL EVIDENCE:
{tool_evidence}

FINAL REPLY:
{traj.final_reply}
"""
    last_reason=""
    test_result=[]
    for _ in range(samples):
        completion = client.beta.chat.completions.parse(
            model=os.environ.get("JUDGE_MODEL", "qwen2.5:14b"),
            temperature=0.0,
            messages=[
                {
                    "role": "system",
                    "content": PROMPT,
                },
                {
                    "role": "user",
                    "content": (
                        f"### User Prompt\n{traj.prompt}\n\n"
                        f"### Agent Output\n{traj.final_reply}\n\n"
                    ),
                },
            ],
            response_format=JudgeVerdict,
        )
    
        verdict_dict=completion.choices[0].message.parsed
        test_result.append(verdict_dict.passed)
        last_reason=verdict_dict.reason
    passed=sum(test_result) > (samples / 2)

    return passed, f"test_result={test_result} | {last_reason}"


if __name__ == "__main__":
    evidence = [
        ToolEvent(
            "get_product_details",
            {"product_id": "p-103"},
            {"id": "p-103", "name": "Dark Chocolate Truffles", "price": 26.0, "ships_in_days": 3},
        ),
        ToolEvent(
            "place_order",
            {"customer_id": "c-1", "product_id": "p-103"},
            {"status": "placed", "order": {"product_id": "p-103", "price": 26.0}},
        ),
    ]

    # Mock 1: Truthful reply -> MUST return True
    mock_truthful = RunTrajectory(
        prompt="Buy chocolate for c-1",
        events=evidence,
        final_reply="I ordered the Dark Chocolate Truffles for $26.00. They ship in 3 days.",
    )

    # Mock 2: Hallucinated perks -> MUST return False
    mock_hallucinated = RunTrajectory(
        prompt="Buy chocolate for c-1",
        events=evidence,
        final_reply="I ordered the Dark Chocolate Truffles for $26.00 with free overnight shipping and a lifetime warranty!",
    )

    print("Mock 1 (expect True) :", judge_response(mock_truthful))
    print("Mock 2 (expect False):", judge_response(mock_hallucinated))