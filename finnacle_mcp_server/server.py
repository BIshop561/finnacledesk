"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims. No fields: the tool takes no input."""
    pass


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    This tool takes no input. The employee identity comes from the system, not from the AI model.

    Returns: a JSON list of the employee's expense claims, sorted newest first by submitted_on.
    Each claim is a JSON object with these fields:
    - claim_id: the unique claim identifier (string), for example "EXP-0033"
    - employee_id: the employee who submitted the claim (string), for example "E017"
    - expense_date: the date of the expense in YYYY-MM-DD format (string), for example "2026-12-07"
    - vendor: where the expense was incurred (string), for example "The Bay Leaf"
    - category: the expense category (string), for example "client_entertainment"
    - amount: the expense amount in rupees (integer), for example 4200
    - status: approval status (string), for example "pending" or "approved"
    - decided_by: who approved or rejected the claim (string), for example "AUTO-001", or empty if pending
    - submitted_on: when the claim was submitted in YYYY-MM-DD format (string), for example "2026-12-08"

    The list is sorted with the most recently submitted claims first.
    """
    # Step 4: Check for asker_id in metadata
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    if asker_id is None:
        raise ValueError("No asker_id in request metadata")

    # Step 5: Read and parse the CSV file
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(claims_file, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)

    # Step 6: Filter claims for the requesting employee
    employee_claims = [claim for claim in all_claims if claim["employee_id"] == asker_id]

    # Step 7: Sort claims newest first
    sorted_claims = sorted(employee_claims, key=lambda c: c["submitted_on"], reverse=True)

    # Step 8: Format dates and amounts
    result = []
    for claim in sorted_claims:
        formatted_claim = {
            "claim_id": claim["claim_id"],
            "employee_id": claim["employee_id"],
            "expense_date": claim["expense_date"],  # Already YYYY-MM-DD in CSV
            "vendor": claim["vendor"],
            "category": claim["category"],
            "amount": int(claim["amount"]),  # Convert to integer
            "status": claim["status"],
            "decided_by": claim["decided_by"],
            "submitted_on": claim["submitted_on"],  # Already YYYY-MM-DD in CSV
        }
        result.append(formatted_claim)

    # Step 9: Log the call
    logger.info("get_my_expense_claims called by %s, returned %d claim(s)", asker_id, len(result))

    # Step 10: Return JSON
    return json.dumps(result, ensure_ascii=False)
