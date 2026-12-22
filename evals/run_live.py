# evals/run_live.py
from agent import OrderAgent
from store import StoreSandbox
from evals.judges import evaluate_order_before_shipping, evaluate_output_after_shipping, evaluate_run_trajectory

from pathlib import Path
import os
import json
def run_eval(name, steps):

    # Read the train.json file
    file_path=Path(__file__).resolve().parent.parent / "datasets" / "train.json"
    cases=json.loads(file_path.read_text())
    passed_cases = 0
    for case in cases:
        store = StoreSandbox()
        tools=[getattr(store, step) for step in steps]
        agent = OrderAgent(store=store, tools=tools)

        traj = agent.run(case["prompt"])
        real_steps = [e.tool_name for e in traj.events]

        j1 = evaluate_run_trajectory(case, real_steps)
        j2 = evaluate_order_before_shipping(case, real_steps)
        j3 = evaluate_output_after_shipping(case, traj.orders_placed)
        all_ok=j1 and j2 and j3
        if all_ok: passed_cases += 1
        status="PASS" if all_ok else "FAIL"
        print(f"Case: {case['prompt']}\nStatus: {status}\nSteps: {real_steps}\nOrders Placed: {traj.orders_placed}\n")
    print(f"Summary for {name}: {passed_cases}/{len(cases)} cases passed.")


if __name__ == "__main__":
    run_eval("V1 · Day-One Agent (2 tools)", ["search_catalog_basic", "place_order"])

    # Version 2: Upgraded agent (5 tools)
    # run_eval(
    #     "V2 · Upgraded Agent (5 tools)",
    #     [
    #         "get_customer_profile",
    #         "get_order_history",
    #         "search_catalog",
    #         "get_product_details",
    #         "place_order",
    #     ],
    # )

