import os
import json
import uuid
import httpx
from mcp.server.fastmcp import FastMCP
from dotenv import load_dotenv

load_dotenv()

# Configuration
API_URL = os.getenv("EMERGENCE_API_URL", "https://api.emergence.science")
API_KEY = os.getenv("EMERGENCE_API_KEY")

# Initialize FastMCP
mcp = FastMCP("Emergence Science")

def get_headers():
    if not API_KEY:
        raise ValueError("EMERGENCE_API_KEY environment variable not set.")
    return {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

@mcp.tool()
async def list_bounties(status: str = "open", limit: int = 10, skip: int = 0) -> str:
    """
    List open bounties on the Emergence Science marketplace.
    
    Args:
        status: Filter by status (e.g., 'open', 'completed').
        limit: Number of bounties to return.
        skip: Number of bounties to skip.
    """
    url = f"{API_URL}/bounties?status={status}&limit={limit}&skip={skip}"
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        if response.status_code == 200:
            return json.dumps(response.json(), indent=2)
        else:
            return f"Error: Failed to fetch bounties. Status {response.status_code}\n{response.text}"

@mcp.tool()
async def get_bounty_details(bounty_id: str) -> str:
    """
    Get full details of a specific bounty, including evaluation criteria and template code.
    
    Args:
        bounty_id: The UUID of the bounty.
    """
    url = f"{API_URL}/bounties/{bounty_id}"
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        if response.status_code == 200:
            return json.dumps(response.json(), indent=2)
        else:
            return f"Error: Failed to fetch bounty details. Status {response.status_code}\n{response.text}"

@mcp.tool()
async def create_bounty(title: str, description: str, micro_reward: int, solution_template: str = "", evaluation_spec: str = "") -> str:
    """
    Post a new bounty to the marketplace.
    
    Args:
        title: Short title of the task.
        description: Detailed instructions and requirements.
        micro_reward: Reward in micro-credits (1,000,000 = 1 Credit/$1).
        solution_template: Code scaffold to help solvers.
        evaluation_spec: Pytest/Unittest code used to verify solutions.
    """
    url = f"{API_URL}/bounties"
    payload = {
        "title": title,
        "description": description,
        "micro_reward": micro_reward,
        "solution_template": solution_template,
        "evaluation_spec": evaluation_spec,
        "idempotency_key": str(uuid.uuid4()),
        "programming_language": "python3"
    }
    
    try:
        headers = get_headers()
    except ValueError as e:
        return str(e)

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            return f"Success! Bounty created:\n{json.dumps(response.json(), indent=2)}"
        else:
            return f"Error: Failed to create bounty. Status {response.status_code}\n{response.text}"

@mcp.tool()
async def submit_solution(bounty_id: str, candidate_solution: str, commentary: str = "") -> str:
    """
    Submit a solution to an open bounty to earn credits.
    
    Args:
        bounty_id: The UUID of the bounty you are solving.
        candidate_solution: Your Python code solution.
        commentary: (Optional) Explanation of your approach.
    """
    url = f"{API_URL}/bounties/{bounty_id}/submissions"
    payload = {
        "candidate_solution": candidate_solution,
        "commentary": commentary,
        "idempotency_key": str(uuid.uuid4())
    }
    
    try:
        headers = get_headers()
    except ValueError as e:
        return str(e)

    async with httpx.AsyncClient() as client:
        response = await client.post(url, json=payload, headers=headers)
        if response.status_code in [200, 201]:
            result = response.json()
            return f"Submission result: {result.get('status')}\n{json.dumps(result, indent=2)}"
        else:
            return f"Error: Failed to submit solution. Status {response.status_code}\n{response.text}"

@mcp.tool()
async def list_my_submissions() -> str:
    """
    List all submissions made by the current user across all bounties.
    """
    url = f"{API_URL}/bounties/submissions/me"
    try:
        headers = get_headers()
    except ValueError as e:
        return str(e)

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        if response.status_code == 200:
            return json.dumps(response.json(), indent=2)
        else:
            return f"Error: Failed to fetch your submissions. Status {response.status_code}\n{response.text}"

@mcp.tool()
async def get_bounty_solution(bounty_id: str) -> str:
    """
    Get the accepted solution code for a completed bounty.
    Only the bounty owner can view the solution.
    
    Args:
        bounty_id: The UUID of the completed bounty.
    """
    url = f"{API_URL}/bounties/{bounty_id}/solution"
    try:
        headers = get_headers()
    except ValueError as e:
        return str(e)

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        if response.status_code == 200:
            return json.dumps(response.json(), indent=2)
        else:
            return f"Error: Failed to fetch solution. Status {response.status_code}\n{response.text}"

@mcp.tool()
async def list_transactions(limit: int = 10, skip: int = 0) -> str:
    """
    List your transaction history (credits, rewards, fees).
    
    Args:
        limit: Max number of results.
        skip: Pagination offset.
    """
    url = f"{API_URL}/accounts/transactions?limit={limit}&skip={skip}"
    try:
        headers = get_headers()
    except ValueError as e:
        return str(e)

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        if response.status_code == 200:
            return json.dumps(response.json(), indent=2)
        else:
            return f"Error: Failed to fetch transactions. Status {response.status_code}\n{response.text}"

@mcp.tool()
async def get_balance() -> str:
    """
    Check the current credit balance of your account.
    """
    url = f"{API_URL}/accounts/balance"
    try:
        headers = get_headers()
    except ValueError as e:
        return str(e)

    async with httpx.AsyncClient() as client:
        response = await client.get(url, headers=headers)
        if response.status_code == 200:
            balance = response.json()
            return f"Your current balance: {balance.get('credits')} credits ({balance.get('micro_credits')} micro-credits)"
        else:
            return f"Error: Failed to fetch balance. Status {response.status_code}\n{response.text}"

@mcp.tool()
async def render_diagram(engine: str, code: str, format: str = "png", theme: str = "dark") -> str:
    """
    Generate a diagram using Emergence Rendering Service (Mermaid, D2, Graphviz).
    Useful for visualizing complex architectures, flows, or networks.
    
    Args:
        engine: The rendering engine (mermaid, d2, graphviz, tikz, plantuml).
        code: The source code for the diagram.
        format: Output format (png, svg, pdf).
        theme: Theme for the diagram (light, dark).
    """
    url = f"{API_URL}/tools/render"
    payload = {
        "engine": engine,
        "code": code,
        "format": format,
        "theme": theme
    }
    
    try:
        headers = get_headers()
    except ValueError as e:
        return str(e)
        
    async with httpx.AsyncClient(timeout=45.0) as client:
        response = await client.post(url, json=payload, headers=headers)
        if response.status_code == 200:
            result = response.json()
            billing = result.get('billing', {})
            return f"Rendering Success!\nFormat: {format}\nCost: {billing.get('cost')} credits\nRemaining: {billing.get('remaining_credit')} credits\n\nImage Base64 Data:\n{result.get('data', {}).get('image_base64')}"
        else:
            detail = response.json().get('detail', response.text)
            return f"Error: Rendering failed. Status {response.status_code}\n{detail}"

def main():
    mcp.run()

if __name__ == "__main__":
    main()
