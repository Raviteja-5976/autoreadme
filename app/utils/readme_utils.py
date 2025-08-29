import os
from jinja2 import Template
from typing import Dict, Optional
from openai import OpenAI

def generate_readme_content(analysis: Dict, repo_name: str, openrouter_key: Optional[str] = None) -> str:
    """Generate README content using LLM if available, otherwise basic template."""

    # Get LLM content if key provided
    llm_content = {}
    if openrouter_key:
        llm_content = get_llm_content(analysis, repo_name, openrouter_key)

    # Generate README using template
    template_str = get_readme_template()
    template = Template(template_str)

    context = {
        'repo_name': repo_name,
        'description': llm_content.get('description', f'A {analysis["main_language"]} project.'),
        'features': llm_content.get('features', '- Feature 1\n- Feature 2'),
        'installation': generate_installation(analysis),
        'usage': llm_content.get('usage', f'Run the main entry point: {", ".join(analysis["entry_points"]) or "main file"}'),
        'license': analysis.get('license', 'MIT')
    }

    return template.render(**context)

def get_llm_content(analysis: Dict, repo_name: str, api_key: str) -> Dict:
    """Get content from OpenRouter LLM."""
    try:
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
        )

        prompt = f"""
        Based on the following repository analysis, generate content for a README.md file:

        Repository Name: {repo_name}
        Main Language: {analysis['main_language']}
        Dependencies: {', '.join(analysis['dependencies'][:10]) if analysis['dependencies'] else 'None detected'}
        Entry Points: {', '.join(analysis['entry_points']) if analysis['entry_points'] else 'None detected'}
        Sample Files: {', '.join(analysis['files'][:10])}

        Please provide:
        1. A brief project description (2-3 sentences)
        2. Key features (3-5 bullet points)
        3. Basic usage instructions (2-3 sentences)

        Format your response as JSON with keys: description, features, usage
        """

        completion = client.chat.completions.create(
            extra_headers={
                "HTTP-Referer": "https://autoreadme-bot.com",
                "X-Title": "AutoReadme Bot",
            },
            model="openai/gpt-oss-120b:free",
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        response = completion.choices[0].message.content

        # Try to parse as JSON
        import json
        try:
            content = json.loads(response)
            return content
        except:
            # Fallback: extract manually
            return {
                'description': response.split('1.')[1].split('2.')[0].strip() if '1.' in response else response[:200],
                'features': '- Feature 1\n- Feature 2',
                'usage': 'Run the application as described in the installation.'
            }

    except Exception as e:
        print(f"LLM call failed: {e}")
        return {}

def generate_installation(analysis: Dict) -> str:
    """Generate installation instructions based on dependencies."""
    lang = analysis['main_language'].lower()
    deps = analysis['dependencies']

    if lang == 'python' and deps:
        return f"""## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd {analysis.get('repo_name', 'project')}
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   python {" ".join(analysis['entry_points']) or "main.py"}
   ```"""

    elif lang in ['javascript', 'typescript'] and deps:
        return f"""## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd {analysis.get('repo_name', 'project')}
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run the application:
   ```bash
   npm start
   ```"""

    else:
        return f"""## Installation

1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd {analysis.get('repo_name', 'project')}
   ```

2. Follow standard installation procedures for {lang}."""

def get_readme_template() -> str:
    """Get the Jinja2 template for README."""
    return """# {{ repo_name }}

{{ description }}

## Features

{{ features }}

## Installation

{{ installation }}

## Usage

{{ usage }}

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the {{ license }} License.
"""
