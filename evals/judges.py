
from typing import Any, List
from unittest import case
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
  