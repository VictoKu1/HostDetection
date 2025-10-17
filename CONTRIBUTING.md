# Contributing to HostDetection

Thank you for your interest in contributing to HostDetection! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR-USERNAME/HostDetection.git`
3. Create a branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test your changes
6. Commit: `git commit -am 'Add new feature'`
7. Push: `git push origin feature/your-feature-name`
8. Create a Pull Request

## Development Setup

### Prerequisites
- Raspberry Pi 4B (or similar development environment)
- Python 3.7+
- Git

### Local Setup
```bash
# Clone the repository
git clone https://github.com/VictoKu1/HostDetection.git
cd HostDetection

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies (if available)
pip install pylint black pytest
```

## Code Style

### Python
- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and small

Example:
```python
def get_host_info(mac_address):
    """Retrieve information for a specific host.
    
    Args:
        mac_address: MAC address of the host
        
    Returns:
        Dictionary containing host information or None if not found
    """
    # Implementation here
    pass
```

### JavaScript
- Use ES6+ features where appropriate
- Use meaningful variable names
- Add comments for complex logic
- Follow consistent indentation (2 spaces)

### HTML/CSS
- Use semantic HTML5 elements
- Keep CSS organized and commented
- Ensure responsive design
- Test on multiple screen sizes

## Testing

Before submitting a PR, please test:

1. **Syntax Check**
   ```bash
   python3 -m py_compile ap_recorder/*.py
   python3 -m py_compile flask_ui/*.py
   ```

2. **Manual Testing**
   - Start the application
   - Test AP creation
   - Test packet capture
   - Test web interface
   - Check all buttons and links

3. **Code Quality**
   ```bash
   # Run pylint (if installed)
   pylint ap_recorder flask_ui
   ```

## Project Structure

```
ap_recorder/     - Core functionality (AP, capture, detection)
flask_ui/        - Web interface and API
docs/            - Documentation
```

When adding features:
- Add backend logic to `ap_recorder/`
- Add API endpoints to `flask_ui/routes.py`
- Add frontend to `flask_ui/templates/` and `flask_ui/static/`
- Update documentation in `docs/`

## Commit Messages

Use clear, descriptive commit messages:

```
Add host filtering by IP address

- Added filter_by_ip() method to HostDetector
- Updated API endpoint to accept IP filter parameter
- Added UI controls for filtering
```

Format:
- First line: Brief summary (50 chars max)
- Blank line
- Detailed description (if needed)

## Pull Request Process

1. Update README.md with details of changes if needed
2. Update documentation in `docs/` folder
3. Ensure your code follows the style guidelines
4. Test thoroughly on Raspberry Pi if possible
5. Describe your changes in the PR description

## Feature Requests

- Open an issue describing the feature
- Explain the use case
- Discuss implementation approach
- Wait for feedback before starting work

## Bug Reports

When reporting bugs, include:
- System information (Raspberry Pi model, OS version)
- Steps to reproduce
- Expected behavior
- Actual behavior
- Error messages/logs
- Screenshots if applicable

## Areas for Contribution

Current areas where contributions are welcome:

1. **Features**
   - Additional packet analysis tools
   - Export functionality for captured data
   - Advanced filtering and search
   - Real-time traffic graphs
   - Email/SMS notifications

2. **Improvements**
   - Performance optimization
   - Better error handling
   - Additional tests
   - UI/UX enhancements
   - Mobile responsiveness

3. **Documentation**
   - Additional examples
   - Video tutorials
   - Translations
   - FAQ section

4. **Security**
   - Authentication system
   - HTTPS support
   - Input validation
   - Security audits

## Code Review

All submissions require code review. We will:
- Check code quality and style
- Verify functionality
- Ensure documentation is updated
- Test on actual hardware when possible

## Questions?

- Open an issue for questions
- Use GitHub Discussions for general topics
- Tag maintainers for urgent matters

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Recognition

Contributors will be recognized in:
- README.md (Contributors section)
- Release notes
- GitHub contributors page

Thank you for contributing to HostDetection!
