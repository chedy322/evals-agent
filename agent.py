import os
from dataclasses import dataclass, field
from typing import Any, Callable
from google import genai
from google.genai import types
from store import StoreSandbox
from dotenv import load_dotenv

load_dotenv()   

@dataclass
class ToolEvent:
    tool_name: str
    args: dict[str, Any]
    result: Any


@dataclass
class RunTrajectory:
    prompt: str
    events: list[ToolEvent] = field(default_factory=list)
    final_reply: str = ""
    orders_placed: list[dict[str, Any]] = field(default_factory=list)


class OrderAgent:
    def __init__(
        self,
        store: StoreSandbox,
        tools: list[Callable],
        instruction: str = "You are a helpful order assistant. Fulfill the user's request accurately.",
        model: str | None = None,
    ) -> None:
        self.client = genai.Client()
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
        self.store = store
        self.instruction = instruction
        self.tools = tools
        self.tool_map = {fn.__name__: fn for fn in tools}

    def run(self, prompt: str, max_steps: int = 8) -> RunTrajectory:
        traj = RunTrajectory(prompt=prompt)
        contents: list[types.Content] = [
            types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
        ]
        config = types.GenerateContentConfig(
            system_instruction=self.instruction,
            tools=self.tools,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
            temperature=0.7,  # Keep non-zero so you can observe non-determinism (pass^k)
        )

        for _ in range(max_steps):
            resp = self.client.models.generate_content(
                model=self.model, contents=contents, config=config
            )
            candidate = resp.candidates[0].content
            contents.append(candidate)

            tool_calls = [p.function_call for p in candidate.parts if p.function_call]
            if not tool_calls:
                traj.final_reply = resp.text or ""
                break

            response_parts = []
            for call in tool_calls:
                fn = self.tool_map[call.name]
                args = dict(call.args or {})
                result = fn(**args)
                traj.events.append(ToolEvent(tool_name=call.name, args=args, result=result))
                response_parts.append(
                    types.Part.from_function_response(name=call.name, response={"result": result})
                )
            contents.append(types.Content(role="user", parts=response_parts))

        traj.orders_placed = list(self.store.orders)
        return traj


if __name__ == "__main__":
    store = StoreSandbox()
    # Day-one agent: only 2 tools
    agent = OrderAgent(store, tools=[store.search_catalog_basic, store.place_order])
    t = agent.run("Buy a chocolate gift for customer c-1 under $30 arriving within 4 days.")
    print("Events:", [(e.tool_name, e.args) for e in t.events])
    print("Orders:", t.orders_placed)
    print("Reply:", t.final_reply)
