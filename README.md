# Content Agent

A command-line social media content agent that uses the Anthropic Claude API to generate post ideas, draft a selected post, support revisions, and save approved posts to a local JSON file.

## Features

- Takes a topic from the command line or an interactive prompt
- Generates 3 social media post ideas
- Lets the user select one idea
- Drafts a full post using Claude
- Allows the user to approve or request revisions
- Saves the final approved post to `output/posts.json`
- Includes timestamp, platform, topic, and content in the saved output
- Uses `.env` for API key management
- Includes basic error handling for empty inputs, invalid selections, empty model responses, and API errors

## Tech Stack

- Python
- Anthropic Claude API
- python-dotenv
- JSON file storage

## Setup

Clone the repository:

```bash
git clone https://github.com/rishabsanjay/content-agent.git
cd content-agent
