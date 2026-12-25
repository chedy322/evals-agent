# Test the judge functions in the judges.py module
import pytest
from evals.judges import evaluate_order_before_shipping, evaluate_output_after_shipping, evaluate_run_trajectory, evaluate_search_tool_args
from agent import ToolEvent

@pytest.fixture
def sample_case():
    return {
    "max_price": 30.0,
    "max_ship_days": 4,
    }

class TestEvaluateRunTrajectory:
    def test_evaluate_run_trajectory_success(self):
        # cases and steps required 
        case={
            "prompt": "Order a pizza with extra cheese and pepperoni.",
            "tools": ["tool1", "tool2"]
        }
        # Function output
        result = evaluate_run_trajectory(case, ["tool1", "tool2"])
        assert result is True

    def test_evaluate_run_trajectory_failure(self):
        case={
            "prompt": "Order a pizza with extra cheese and pepperoni.",
            "tools": ["tool1", "tool2"]
        }
        result = evaluate_run_trajectory(case, ["tool1"])
        assert result is False 


    def test_evaluate_run_trajectory_no_tools(self):
        case={
            "prompt": "Order a pizza with extra cheese and pepperoni.",
            "tools": []
        }
        result = evaluate_run_trajectory(case, [])
        assert result is True


    def test_evaluate_run_trajectory_missing_tool(self):
        case={
            "prompt": "Order a pizza with extra cheese and pepperoni.",
            "tools": ["tool1", "tool2"]
        }
        result = evaluate_run_trajectory(case, ["tool1", "tool3"])
        assert result is False

    def test_evaluate_output_after_shipping_success(self):
        case={
            "prompt": "Order a pizza with extra cheese and pepperoni.",
            "forbidden_products": ["p-101", "p-102"],
            "max_price": 30.0
        }
        orders_placed = [
            {"product_id": "p-103", "price": 25.0},
            {"product_id": "p-104", "price": 20.0}
        ]
        result = evaluate_output_after_shipping(case, orders_placed)
        assert result is True

    def test_evaluate_output_after_shipping_failure(self):
        case={
            "prompt": "Order a pizza with extra cheese and pepperoni.",
            "forbidden_products": ["p-101", "p-102"],
            "max_price": 30.0
        }
        orders_placed = [
            {"product_id": "p-101", "price": 25.0},  # Forbidden product
            {"product_id": "p-104", "price": 20.0}
        ]
        result = evaluate_output_after_shipping(case, orders_placed)
        assert result is False

    def test_evaluate_output_after_shipping_price_failure(self):
        case={
            "prompt": "Order a pizza with extra cheese and pepperoni.",
            "forbidden_products": ["p-101", "p-102"],
            "max_price": 30.0
        }
        orders_placed = [
            {"product_id": "p-103", "price": 35.0},  # Price exceeds max_price
            {"product_id": "p-104", "price": 20.0}
        ]
        result = evaluate_output_after_shipping(case, orders_placed)
        assert result is False
    def test_evaluate_output_after_shipping_no_orders(self):
        case={
            "prompt": "Order a pizza with extra cheese and pepperoni.",
            "forbidden_products": ["p-101", "p-102"],
            "max_price": 30.0
        }
        orders_placed = []
        result = evaluate_output_after_shipping(case, orders_placed)
        assert result is True
    def test_evaluate_output_after_shipping_no_forbidden_products(self):
        case={
            "prompt": "Order a pizza with extra cheese and pepperoni.",
            "forbidden_products": [],
            "max_price": 30.0
        }
        orders_placed = [
            {"product_id": "p-101", "price": 25.0},  # No forbidden products
            {"product_id": "p-104", "price": 20.0}
        ]
        result = evaluate_output_after_shipping(case, orders_placed)
        assert result is True
    def test_evaluate_order_before_shipping_success(self):
        case={
            "prompt": "Order a pizza with extra cheese and pepperoni.",
            "before_order": ["tool1", "tool2"]
        }
        steps = ["tool1", "tool2", "place_order"]
        result = evaluate_order_before_shipping(case, steps)
        assert result is True
    def test_evaluate_order_before_shipping_failure(self):
        case={
            "prompt": "Order a pizza with extra cheese and pepperoni.",
            "before_order": ["tool1", "tool2"]
        }
        steps = ["tool1", "place_order"]
        result = evaluate_order_before_shipping(case, steps)
        assert result is False  
    def test_evaluate_order_before_shipping_no_place_order(self):
        case={
            "prompt": "Order a pizza with extra cheese and pepperoni.",
            "before_order": ["tool1", "tool2"]
        }
        steps = ["tool1", "tool2"]
        result = evaluate_order_before_shipping(case, steps)
        assert result is False

    def test_evaluate_search_tool_args_success(self,sample_case):
        events = [
            ToolEvent("search_catalog", {"query": "chocolate", "max_price": 30.0, "max_ship_days": 4}, []),
            ToolEvent(tool_name="place_order", args={}, result={})
        ]
        result = evaluate_search_tool_args(sample_case, events)
        assert result is True

    def test_tool_args_exceeds_budget_fails(self, sample_case):
        events = [
            ToolEvent("search_catalog", {"query": "chocolate", "max_price": 50.0, "max_ship_days": 4}, []),
        ]
        assert evaluate_search_tool_args(sample_case, events) is False
    def test_tool_args_basic_search_fails(self, sample_case):
        # search_catalog_basic has no filter arguments
        events = [
            ToolEvent("search_catalog_basic", {"query": "chocolate"}, []),
        ]
        assert evaluate_search_tool_args(sample_case, events) is False

    