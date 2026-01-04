#!/bin/bash

# Shopify App Scaffold - Project Kickoff Script
# This script automates the initial setup of a new Shopify app project
# Repository: https://github.com/agiprolabs/ShopifyAI-Scaffold

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Helper functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."

    # Check Node.js
    if ! command -v node &> /dev/null; then
        log_error "Node.js is not installed. Please install Node.js v16 or higher."
        exit 1
    fi

    # Check npm
    if ! command -v npm &> /dev/null; then
        log_error "npm is not installed. Please install npm."
        exit 1
    fi

    # Check Python
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 is not installed. Please install Python 3.8 or higher."
        exit 1
    fi

    # Check git
    if ! command -v git &> /dev/null; then
        log_error "Git is not installed. Please install Git."
        exit 1
    fi

    log_success "Prerequisites check passed"
}

# Get project name
get_project_name() {
    if [ -z "$1" ]; then
        echo -n "Enter your project name: "
        read PROJECT_NAME
    else
        PROJECT_NAME=$1
    fi

    if [ -z "$PROJECT_NAME" ]; then
        log_error "Project name cannot be empty"
        exit 1
    fi

    log_info "Project name: $PROJECT_NAME"
}

# Setup project
setup_project() {
    log_info "Setting up project: $PROJECT_NAME"

    # Clone scaffold from GitHub
    if [ -d "$PROJECT_NAME" ]; then
        log_warning "Directory $PROJECT_NAME already exists. Backing up..."
        mv "$PROJECT_NAME" "${PROJECT_NAME}.backup.$(date +%s)"
    fi

    log_info "Cloning ShopifyAI-Scaffold from GitHub..."
    git clone https://github.com/agiprolabs/ShopifyAI-Scaffold.git "$PROJECT_NAME"
    cd "$PROJECT_NAME"

    log_success "Project scaffold cloned from GitHub"
}

# Install Shopify CLI
install_shopify_cli() {
    log_info "Installing Shopify CLI..."

    if command -v shopify &> /dev/null; then
        log_info "Shopify CLI already installed"
    else
        npm install -g @shopify/cli
        log_success "Shopify CLI installed"
    fi
}

# Setup environment
setup_environment() {
    log_info "Setting up environment..."

    # Copy env template
    cp .env.template .env

    # Check for Claude API key
    if [ -z "$CLAUDE_API_KEY" ]; then
        log_warning "CLAUDE_API_KEY environment variable not set"
        echo -e "${YELLOW}Please edit .env file and add your Claude API key${NC}"
        echo -e "${YELLOW}Get your key from: https://console.anthropic.com/${NC}"
    else
        sed -i.bak "s/CLAUDE_API_KEY=.*/CLAUDE_API_KEY=$CLAUDE_API_KEY/" .env
        log_success "Claude API key configured"
    fi
}

# Initialize git
init_git() {
    log_info "Setting up Git repository..."

    # Remove the origin remote (points to scaffold repo)
    git remote remove origin

    # Initialize as new project
    git add .
    git commit --amend --no-edit --reset-author

    log_success "Git repository configured for new project"
}

# Install dependencies
install_dependencies() {
    log_info "Installing dependencies..."

    # Backend dependencies
    cd web/backend
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cd ../..

    # Frontend dependencies
    cd web/frontend
    npm install
    cd ../..

    log_success "Dependencies installed"
}

# Authenticate with Shopify
authenticate_shopify() {
    log_info "Authenticating with Shopify..."
    log_warning "Please complete authentication in your browser"

    shopify auth login

    # Verify authentication
    if shopify auth whoami &> /dev/null; then
        log_success "Shopify authentication successful"
    else
        log_error "Shopify authentication failed"
        exit 1
    fi
}

# Final instructions
show_final_instructions() {
    echo
    log_success "🎉 Project setup complete!"
    echo
    echo -e "${BLUE}Next steps:${NC}"
    echo "1. cd $PROJECT_NAME"
    echo "2. Edit .env file with your Claude API key (if not set)"
    echo "3. Run: shopify app dev"
    echo "4. Open your browser to the provided URL"
    echo "5. Use the AI Code Generator to create new CRUD entities"
    echo
    echo -e "${BLUE}Useful commands:${NC}"
    echo "- shopify app dev          # Start development server"
    echo "- shopify app deploy       # Deploy to production"
    echo "- shopify app clean        # Clean development environment"
    echo
    echo -e "${BLUE}Project structure:${NC}"
    echo "- web/backend/             # FastAPI application"
    echo "- web/frontend/            # React application"
    echo "- shopify.app.toml         # Shopify CLI configuration"
    echo "- .env                     # Environment variables"
    echo
    echo -e "${GREEN}Happy coding! 🚀${NC}"
}

# Main execution
main() {
    echo -e "${BLUE}🚀 Shopify App Scaffold - Project Kickoff${NC}"
    echo "========================================"
    echo

    check_prerequisites
    get_project_name "$1"
    setup_project
    install_shopify_cli
    setup_environment
    init_git
    install_dependencies
    authenticate_shopify
    show_final_instructions
}

# Run main function with all arguments
main "$@"