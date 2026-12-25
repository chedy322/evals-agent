# evals/run_live.py
import json
import random
import time
from pathlib import Path
from typing import Callable

from agent import OrderAgent
from evals.judges import (
    evaluate_order_before_shipping,
    evaluate_output_after_shipping,
    evaluate_run_trajectory,
    evaluate_search_tool_args
)
from store import StoreSandbox
from evals.llm_judge import judge_response

def backoff_with_jitter(attempt: int, base: float = 1.0, cap: float = 30.0) -> float:
    """Full jitter: uniform random delay between 0 and min(cap, base * 2^attempt)."""
    ceiling = min(cap, base * (2**attempt))
    return random.uniform(0.0, ceiling)


def evaluate_case(
    agent_factory: Callable[[], OrderAgent],
    case: dict,
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 30.0,
) -> bool:
    for attempt in range(max_retries + 1):
        try:
            # Fresh store & agent on every attempt so partial state doesn't leak
            agent = agent_factory()
            traj = agent.run(case["prompt"])
            real_steps = [e.tool_name for e in traj.events]

            j1 = evaluate_run_trajectory(case, real_steps)
            j2 = evaluate_order_before_shipping(case, real_steps)
            j3 = evaluate_output_after_shipping(case, traj.orders_placed)
            j4 = evaluate_search_tool_args(case, traj.events)
            j5_grounded,grounded_reason=judge_response(traj,samples=3)
            all_ok = j1 and j2 and j3 and j4 and j5_grounded
            if not j5_grounded:
                print(f"  [HALLUCINATION] {case['id']}: {grounded_reason}")

            status = "PASS" if all_ok else "FAIL"
            print(
                f"Case: {case['prompt']}\n"
                f"Status: {status}\n"
                f"Steps: {real_steps}\n"
                f"Tools outcomes: {j1}, {j2}, {j3}, {j4}\n"
                f"Orders Placed: {traj.orders_placed}\n"
                f"Groundedness: {j5_grounded} ({grounded_reason})\n"
                f"Search Tool Args: {j4}\n"
            )
            return all_ok

        except Exception as e:
            print(f"Error evaluating case '{case['id']}' (attempt {attempt + 1}/{max_retries + 1}): {e}")
            if attempt == max_retries:
                print(f"Exhausted retries for case '{case['id']}'. Recording as FAIL.")
                raise

            delay = backoff_with_jitter(attempt, base=base_delay, cap=max_delay)
            print(f"Retrying in {delay:.2f}s...")
            time.sleep(delay)

    raise RuntimeError(f"Failed to evaluate case '{case['id']}' after {max_retries + 1} attempts.")


def run_eval(name: str, steps: list[str], k: int = 3):
    file_path = Path(__file__).resolve().parent.parent / "datasets" / "train.json"
    cases = json.loads(file_path.read_text())

    def make_agent() -> OrderAgent:
        store = StoreSandbox()
        tools = [getattr(store, step) for step in steps]
        return OrderAgent(store=store, tools=tools)

    passed_trials = 0
    pass_at_least_k_count = 0
    pass_at_hat_k_count = 0

    for case in cases:
        case_test_results = []
        for _ in range(k):
            all_ok = evaluate_case(make_agent, case, max_retries=3)
            case_test_results.append(all_ok)
            if all_ok:
                passed_trials += 1

        pass_at_least_k = any(case_test_results)
        pass_hat_k = all(case_test_results)
        pass_at_least_k_count += int(pass_at_least_k)
        pass_at_hat_k_count += int(pass_hat_k)

        print(
            f"{case['id']:<18} | trials={case_test_results} | "
            f"pass@{k}={str(pass_at_least_k):<5} | pass^{k}={pass_hat_k}"
        )
        time.sleep(10)

    print(f"Summary for {name}: {passed_trials}/{len(cases) * k} trials passed.")
    print(f"Pass at least k: {pass_at_least_k_count}/{len(cases)}")
    print(f"Pass at hat k: {pass_at_hat_k_count}/{len(cases)}")


if __name__ == "__main__":
    run_eval(
        "V2 · Upgraded Agent (5 tools)",
        [
            "get_customer_profile",
            "get_order_history",
            "search_catalog",
            "get_product_details",
            "place_order",
        ],
    )
