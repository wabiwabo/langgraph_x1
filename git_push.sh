#!/bin/bash
# Script to initialize git and push to GitHub

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo "======================================================================"
echo "🚀 Git Push to GitHub"
echo "======================================================================"
echo ""

# GitHub repository
GITHUB_REPO="https://github.com/wabiwabo/langgraph_x1.git"

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo -e "${RED}✗ Git is not installed${NC}"
    echo "Please install git first"
    exit 1
fi

echo -e "${GREEN}✓ Git is installed${NC}"

# Check if already a git repository
if [ -d ".git" ]; then
    echo -e "${YELLOW}⚠ Already a git repository${NC}"
    read -p "Reinitialize? This will remove existing git history [y/N]: " reinit
    if [[ "$reinit" =~ ^[Yy]$ ]]; then
        rm -rf .git
        echo "Removed existing .git directory"
    else
        echo "Keeping existing repository"
    fi
fi

# Initialize git if needed
if [ ! -d ".git" ]; then
    echo ""
    echo "📦 Initializing git repository..."
    git init
    echo -e "${GREEN}✓ Git initialized${NC}"
fi

# Configure git user if not set
if [ -z "$(git config user.name)" ]; then
    echo ""
    echo "🔧 Git user not configured"
    read -p "Enter your name: " git_name
    git config user.name "$git_name"
fi

if [ -z "$(git config user.email)" ]; then
    read -p "Enter your email: " git_email
    git config user.email "$git_email"
fi

echo ""
echo "Git user: $(git config user.name) <$(git config user.email)>"

# Add files
echo ""
echo "📁 Adding files to git..."
git add .

# Show status
echo ""
echo "📊 Git status:"
git status --short

# Create commit
echo ""
echo "💾 Creating commit..."
read -p "Enter commit message (default: 'Initial commit - Enterprise LangGraph Chatbot'): " commit_msg
commit_msg=${commit_msg:-"Initial commit - Enterprise LangGraph Chatbot"}

git commit -m "$commit_msg

🚀 Features:
- Multi-agent architecture (Supervisor + 6 specialists)
- RAG system with ChromaDB vector store
- Human-in-the-loop approval workflows
- Real-time streaming (WebSocket + SSE)
- State persistence with PostgreSQL
- Redis caching layer
- Prometheus + Grafana monitoring
- JWT authentication & rate limiting
- LangGraph Studio integration
- LangSmith tracing support

🤖 Generated with Claude Code
"

echo -e "${GREEN}✓ Commit created${NC}"

# Add remote if not exists
echo ""
echo "🔗 Configuring remote repository..."
if git remote | grep -q "origin"; then
    echo "Remote 'origin' already exists"
    current_remote=$(git remote get-url origin)
    echo "Current remote: $current_remote"

    if [ "$current_remote" != "$GITHUB_REPO" ]; then
        read -p "Update remote to $GITHUB_REPO? [Y/n]: " update_remote
        update_remote=${update_remote:-Y}
        if [[ "$update_remote" =~ ^[Yy]$ ]]; then
            git remote set-url origin "$GITHUB_REPO"
            echo "Remote updated"
        fi
    fi
else
    git remote add origin "$GITHUB_REPO"
    echo -e "${GREEN}✓ Remote added: $GITHUB_REPO${NC}"
fi

# Check if repository exists on GitHub
echo ""
echo "🔍 Checking if GitHub repository exists..."
if git ls-remote "$GITHUB_REPO" &> /dev/null; then
    echo -e "${GREEN}✓ Repository exists on GitHub${NC}"

    # Check if we need to pull first
    echo ""
    read -p "Pull from remote first? [Y/n]: " do_pull
    do_pull=${do_pull:-Y}

    if [[ "$do_pull" =~ ^[Yy]$ ]]; then
        echo "Pulling from remote..."
        git pull origin main --allow-unrelated-histories || git pull origin master --allow-unrelated-histories || echo "No changes to pull"
    fi
else
    echo -e "${YELLOW}⚠ Repository not found on GitHub${NC}"
    echo "Make sure you've created the repository at:"
    echo "  https://github.com/wabiwabo/langgraph_x1"
    echo ""
    read -p "Continue anyway? [Y/n]: " continue_anyway
    continue_anyway=${continue_anyway:-Y}
    if [[ ! "$continue_anyway" =~ ^[Yy]$ ]]; then
        echo "Aborted"
        exit 0
    fi
fi

# Push to GitHub
echo ""
echo "🚀 Pushing to GitHub..."
echo "Repository: $GITHUB_REPO"
echo ""

# Determine branch name
current_branch=$(git branch --show-current)
if [ -z "$current_branch" ]; then
    # No branch yet, create main
    git branch -M main
    current_branch="main"
fi

echo "Branch: $current_branch"
echo ""

read -p "Push to GitHub now? [Y/n]: " do_push
do_push=${do_push:-Y}

if [[ "$do_push" =~ ^[Yy]$ ]]; then
    # Try to push
    if git push -u origin "$current_branch" 2>&1 | tee /tmp/git_push_output.log; then
        echo ""
        echo "======================================================================"
        echo -e "${GREEN}✅ Successfully pushed to GitHub!${NC}"
        echo "======================================================================"
        echo ""
        echo "Repository: $GITHUB_REPO"
        echo "Branch: $current_branch"
        echo ""
        echo "View your repository:"
        echo "  https://github.com/wabiwabo/langgraph_x1"
        echo ""
    else
        echo ""
        echo -e "${RED}✗ Push failed${NC}"
        echo ""
        echo "Common issues:"
        echo "1. Repository doesn't exist on GitHub"
        echo "   → Create it at: https://github.com/new"
        echo ""
        echo "2. Authentication failed"
        echo "   → Configure GitHub credentials:"
        echo "     git config --global user.name \"Your Name\""
        echo "     git config --global user.email \"your@email.com\""
        echo "   → Set up SSH key or Personal Access Token"
        echo ""
        echo "3. Remote branch exists with different history"
        echo "   → Force push (dangerous): git push -f origin $current_branch"
        echo "   → Or pull and merge first: git pull origin $current_branch"
        echo ""
        exit 1
    fi
else
    echo ""
    echo "Push cancelled. You can push manually later with:"
    echo "  git push -u origin $current_branch"
fi

# Clean up
rm -f /tmp/git_push_output.log

echo ""
echo "======================================================================"
echo "📝 Next Steps:"
echo "======================================================================"
echo ""
echo "1. Visit your repository:"
echo "   https://github.com/wabiwabo/langgraph_x1"
echo ""
echo "2. Add a description and topics"
echo ""
echo "3. Enable GitHub Pages (optional) for documentation"
echo ""
echo "4. Set up GitHub Actions for CI/CD (optional)"
echo ""
echo "5. Share your project! 🎉"
echo ""
echo "======================================================================"
