from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
from dotenv import load_dotenv
from typing import Optional
import re

# Import utils
from .utils.git_utils import clone_repo, create_branch_and_commit, push_branch, cleanup_temp_repo
from .utils.analysis_utils import analyze_repo
from .utils.readme_utils import generate_readme_content
from .utils.github_utils import create_pull_request

# Load environment variables
load_dotenv()

app = FastAPI(title="AutoReadme Bot", description="Generate README.md and create PR for GitHub repos")

# Setup templates
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Render the home page with the form."""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/generate", response_class=HTMLResponse)
async def generate_readme_web(request: Request, repo_url: str = Form(...)):
    """Handle web form submission."""
    try:
        result = await process_repo(repo_url)
        return templates.TemplateResponse("result.html", {
            "request": request,
            "status": "success",
            "pr_url": result["pr_url"]
        })
    except Exception as e:
        return templates.TemplateResponse("result.html", {
            "request": request,
            "status": "error",
            "error_message": str(e)
        })

@app.post("/api/generate")
async def generate_readme_api(request: Request):
    """API endpoint for generating README."""
    try:
        data = await request.json()
        repo_url = data.get("repo_url")
        if not repo_url:
            raise HTTPException(status_code=400, detail="repo_url is required")

        result = await process_repo(repo_url)
        return {"status": "success", "pr_url": result["pr_url"]}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

async def process_repo(repo_url: str) -> dict:
    """Main processing pipeline."""
    # Validate GitHub URL
    if not is_valid_github_url(repo_url):
        raise ValueError("Invalid GitHub repository URL")

    # Get tokens from environment
    github_token = os.getenv("GITHUB_TOKEN")
    openrouter_key = os.getenv("OPENROUTER_API_KEY")

    if not github_token:
        raise ValueError("GITHUB_TOKEN not found in environment variables")

    temp_repo_path = None
    try:
        # 1. Clone repository
        temp_repo_path = clone_repo(repo_url)

        # 2. Analyze repository
        analysis = analyze_repo(temp_repo_path)

        # 3. Extract repo name
        repo_name = extract_repo_name(repo_url)

        # 4. Generate README content
        readme_content = generate_readme_content(analysis, repo_name, openrouter_key)

        # 5. Write README.md to repo
        readme_path = os.path.join(temp_repo_path, "README.md")
        with open(readme_path, "w", encoding="utf-8") as f:
            f.write(readme_content)

        # 6. Create branch and commit
        branch_name = "auto-readme-bot"
        create_branch_and_commit(
            temp_repo_path,
            branch_name,
            "README.md",
            "Add auto-generated README.md"
        )

        # 7. Push branch
        push_branch(temp_repo_path, branch_name)

        # 8. Create pull request
        pr_url = create_pull_request(
            repo_url,
            github_token,
            branch_name,
            "Add auto-generated README.md",
            "This PR adds a generated README.md based on the project structure."
        )

        if not pr_url:
            raise ValueError("Failed to create pull request")

        return {"pr_url": pr_url}

    finally:
        # Cleanup
        if temp_repo_path and os.path.exists(temp_repo_path):
            cleanup_temp_repo(temp_repo_path)

def is_valid_github_url(url: str) -> bool:
    """Validate GitHub repository URL."""
    pattern = r"^https://github\.com/[^/]+/[^/]+/?$"
    return bool(re.match(pattern, url))

def extract_repo_name(url: str) -> str:
    """Extract repository name from GitHub URL."""
    parts = url.rstrip('/').split('/')
    return parts[-1]
