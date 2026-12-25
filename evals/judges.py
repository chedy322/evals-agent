
from typing import Any, List
from unittest import case
from agent import ToolEvent
def evaluate_run_trajectory(case:dict,steps:List[str]) -> bool:
  """
  Evaluate the outcome of a RunTrajectory based on the provided case and steps.
  Arguments:
        case (dict): A dictionary containing the details of the evaluation case.(prompt and expected outcome)
        steps (List[str]): A list of steps taken during the RunTrajectory.
  """

  for tool in case.get("tools", []):
    if tool not in steps:
      return False
  return True


def evaluate_order_before_shipping(case:dict,steps:List[str]) -> bool:
  
  """
  Evaluate the outcome of a RunTrajectory based on the provided case and steps.
  Arguments:
        case (dict): A dictionary containing the details of the evaluation case.(prompt and expected outcome)
        steps (List[str]): A list of steps taken during the RunTrajectory.
  """ 
  if "place_order" not  in steps:
    return False   
     #   get the index of order placemeent
  order_idx= steps.index("place_order")
  precalled_steps=steps[:order_idx]
  for tool in case.get("before_order", []):
        if tool not in precalled_steps:

            return False
  return True



def evaluate_output_after_shipping(case:dict,orders_placed: list[dict[str, Any]]) -> bool:
  """
  Evaluate the outcome of a RunTrajectory based on the provided case and steps.
  Arguments:
        case (dict): A dictionary containing the details of the evaluation case.(prompt and expected outcome)
        steps (List[str]): A list of steps taken during the RunTrajectory.
  """

  forbidden_products = case.get("forbidden_products", [])
  max_price = case.get("max_price", float('inf')) 
  for order in orders_placed:
    product_id = order.get("product_id")
    price = order.get("price", 0)
    if product_id in forbidden_products or price > max_price:
      return False
  return True


def evaluate_search_tool_args(case:dict,events:List[ToolEvent]):
  """
  Evaluate the arguments passed to the search tool during the RunTrajectory based on the provided case.
  Arguments:
        case (dict): A dictionary containing the details of the evaluation case.(prompt and expected outcome)
        events (List[ToolEvent]): A list of ToolEvent objects representing the events during the RunTrajectory.
  """
  args=[event.args for event in events if event.tool_name=="search_catalog"]
  for arg in args:
    max_price=arg.get("max_price",float('inf'))
    max_days=arg.get("max_ship_days",float('inf'))
    expected_max_price=case.get("max_price",float('inf'))
    expected_max_days=case.get("max_ship_days",float('inf'))
    if (
       0<max_price<=expected_max_price
       and 0<max_days<=expected_max_days
       and isinstance(max_price,(int,float))
       and isinstance(max_days,(int,float))
    ):
      
      return True
  return False
