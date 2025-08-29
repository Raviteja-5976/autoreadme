import os
import tempfile
import shutil
from git import Repo
from typing import Optional

def clone_repo(repo_url: str) -> str:
    """Clone a GitHub repository to a temporary directory."""
    temp_dir = tempfile.mkdtemp()
    try:
        Repo.clone_from(repo_url, temp_dir)
        return temp_dir
    except Exception as e:
        shutil.rmtree(temp_dir)
        raise e

def create_branch_and_commit(repo_path: str, branch_name: str, file_path: str, commit_message: str) -> None:
    """Create a new branch, add file, commit and push."""
    repo = Repo(repo_path)

    # Create and checkout new branch
    new_branch = repo.create_head(branch_name)
    new_branch.checkout()

    # Add the file
    repo.index.add([file_path])

    # Commit
    repo.index.commit(commit_message)

def push_branch(repo_path: str, branch_name: str) -> None:
    """Push the branch to remote."""
    repo = Repo(repo_path)
    origin = repo.remote(name='origin')
    origin.push(refspec=f"{branch_name}:{branch_name}")

def cleanup_temp_repo(repo_path: str) -> None:
    """Remove temporary repository directory."""
    shutil.rmtree(repo_path)
