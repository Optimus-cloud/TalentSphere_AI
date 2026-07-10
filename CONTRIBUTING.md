# Contributing Guidelines

Thank you for your interest in contributing to the **Enterprise AI Workforce Intelligence Platform**!

## 1. Code Standards
- **Backend:** Code must compile under Python 3.10 and conform to PEP 8.
- **Frontend:** Code must build cleanly using Vite and TypeScript without compilation errors.
- **Typing:** Strict typing is enforced in both Python (Pydantic, type hints) and TypeScript.

## 2. Branching & Pull Requests
1. Fork the repository.
2. Create your feature branch: `git checkout -b feature/amazing-feature`.
3. Commit your changes: `git commit -m 'Add amazing feature'`.
4. Push to the branch: `git push origin feature/amazing-feature`.
5. Open a Pull Request for review.

## 3. Testing Requirements
Before submitting a pull request, verify that the test suite passes successfully:
```bash
cd backend
.venv\Scripts\pytest
```
Ensure all tests execute successfully without syntax warnings.
