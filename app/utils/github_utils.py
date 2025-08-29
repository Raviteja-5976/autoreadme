from github import Github
from typing import Optional

def create_pull_request(repo_url: str, github_token: str, branch_name: str, title: str, body: str) -> Optional[str]:
    """Create a pull request on GitHub."""
    try:
        # Extract owner and repo name from URL
        # URL format: https://github.com/owner/repo
        parts = repo_url.rstrip('/').split('/')
        owner = parts[-2]
        repo_name = parts[-1]

        # Authenticate
        g = Github(github_token)

        # Get repository
        repo = g.get_repo(f"{owner}/{repo_name}")

        # Create pull request
        pr = repo.create_pull(
            title=title,
            body=body,
            head=branch_name,
            base="main"
        )

        return pr.html_url

    except Exception as e:
        print(f"Failed to create PR: {e}")
        # Try with 'master' as base if 'main' fails
        try:
            pr = repo.create_pull(
                title=title,
                body=body,
                head=branch_name,
                base="master"
            )
            return pr.html_url
        except:
            return None
