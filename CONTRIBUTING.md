# Contributing to SentinelAI

Thank you for your interest in contributing to SentinelAI! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/Jersonnn/sentinelai.git`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test your changes
6. Commit: `git commit -m "Add your feature"`
7. Push: `git push origin feature/your-feature-name`
8. Open a Pull Request

## Development Setup

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
# Add your You.com API key to .env

# Run the server
python -m uvicorn app.main:app --reload
```

## Code Style

- Follow PEP 8 guidelines
- Use type hints for function parameters and return values
- Add docstrings to classes and methods
- Keep functions focused and single-purpose
- Use async/await for I/O operations

## Testing

Before submitting a PR:

1. Test the API endpoints
2. Test the web interface
3. Ensure no console errors
4. Verify all features work as expected

## Pull Request Guidelines

- Keep PRs focused on a single feature or fix
- Update documentation if needed
- Add comments for complex logic
- Ensure code passes all tests
- Follow the existing code structure

## Areas for Contribution

- **Features**: New analysis capabilities, integrations
- **Performance**: Optimization, caching improvements
- **Documentation**: Tutorials, examples, API docs
- **Testing**: Unit tests, integration tests
- **UI/UX**: Frontend improvements, accessibility
- **Bug Fixes**: Report and fix issues

## Questions?

Open an issue for:
- Bug reports
- Feature requests
- Questions about the codebase
- Suggestions for improvements

Thank you for contributing!
