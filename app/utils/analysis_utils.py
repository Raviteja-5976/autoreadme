import os
from typing import Dict, List, Optional

def analyze_repo(repo_path: str) -> Dict:
    """Analyze the repository structure."""
    analysis = {
        'main_language': detect_main_language(repo_path),
        'dependencies': detect_dependencies(repo_path),
        'entry_points': detect_entry_points(repo_path),
        'license': detect_license(repo_path),
        'files': list_files(repo_path)
    }
    return analysis

def detect_main_language(repo_path: str) -> str:
    """Detect the main programming language based on file extensions."""
    extensions = {}
    for root, dirs, files in os.walk(repo_path):
        for file in files:
            ext = os.path.splitext(file)[1]
            if ext:
                extensions[ext] = extensions.get(ext, 0) + 1

    # Map extensions to languages
    lang_map = {
        '.py': 'Python',
        '.js': 'JavaScript',
        '.ts': 'TypeScript',
        '.java': 'Java',
        '.cpp': 'C++',
        '.c': 'C',
        '.go': 'Go',
        '.rs': 'Rust',
        '.php': 'PHP',
        '.rb': 'Ruby',
        '.html': 'HTML',
        '.css': 'CSS'
    }

    if extensions:
        main_ext = max(extensions, key=extensions.get)
        return lang_map.get(main_ext, main_ext[1:].upper())

    return 'Unknown'

def detect_dependencies(repo_path: str) -> List[str]:
    """Detect dependencies from common files."""
    deps = []

    # Python
    req_file = os.path.join(repo_path, 'requirements.txt')
    if os.path.exists(req_file):
        with open(req_file, 'r') as f:
            deps.extend([line.strip() for line in f if line.strip() and not line.startswith('#')])

    # Node.js
    package_file = os.path.join(repo_path, 'package.json')
    if os.path.exists(package_file):
        try:
            import json
            with open(package_file, 'r') as f:
                data = json.load(f)
                deps.extend(data.get('dependencies', {}).keys())
        except:
            pass

    # Java
    pom_file = os.path.join(repo_path, 'pom.xml')
    if os.path.exists(pom_file):
        # Simple parsing for dependencies
        with open(pom_file, 'r') as f:
            content = f.read()
            # This is a simple extraction, could be improved
            deps.append('Maven dependencies')

    return deps

def detect_entry_points(repo_path: str) -> List[str]:
    """Detect entry points like main.py, index.js, etc."""
    entry_points = []
    common_entries = [
        'main.py', 'app.py', '__main__.py',
        'index.js', 'app.js', 'server.js',
        'main.go', 'index.html',
        'Program.cs', 'Main.java'
    ]

    for entry in common_entries:
        if os.path.exists(os.path.join(repo_path, entry)):
            entry_points.append(entry)

    return entry_points

def detect_license(repo_path: str) -> Optional[str]:
    """Detect if there's a LICENSE file."""
    license_files = ['LICENSE', 'LICENSE.txt', 'LICENSE.md']
    for lf in license_files:
        if os.path.exists(os.path.join(repo_path, lf)):
            return lf
    return None

def list_files(repo_path: str, max_files: int = 20) -> List[str]:
    """List important files in the repo."""
    files = []
    ignore_dirs = {'.git', '__pycache__', 'node_modules', '.env'}

    for root, dirs, files_list in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in ignore_dirs]
        for file in files_list:
            if len(files) >= max_files:
                break
            files.append(os.path.relpath(os.path.join(root, file), repo_path))

    return files
