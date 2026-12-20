# Engineering Standards

The quality bar for code and tests in this project. The official instructions override anything here.

## Design

- Choose the simplest design that meets the requirements.
- Add an abstraction only when the current requirements need it, not for possible future use.
- Give each module and function one clear purpose.
- Where practical, keep core logic separate from input and output so it can be tested directly.

## Python code

- Target Python 3.12, as the official instructions require.
- Follow PEP 8 naming and layout.
- Use descriptive names and short, focused functions.
- Add type hints to public functions.
- Add docstrings where the purpose or behaviour is not obvious from the name and signature.
- Use comments to explain why, not to repeat what the code says.
- Remove dead code, debug output, and unused imports before submission.
- Never put secrets or machine-specific paths in the code.

## Error handling

- Validate input at the boundaries of the program.
- Follow the error behaviour given in the official instructions. If none is given, record the chosen behaviour as an assumption.
- Raise specific exceptions with useful messages.
- Never hide errors with a bare `except` or an empty handler.

## Dependencies

- Do not add packages. The official instructions forbid it.
- Use the standard library and the packages already listed in `pyproject.toml`.
- Install them with `uv sync`, and do not edit `pyproject.toml` or `uv.lock`.
- pytest is the test framework. Run it with `uv run pytest`.

## Testing

- Derive tests from the requirements, not from the implementation.
- Cover normal cases, edge cases, and error handling.
- Include every example given in the official instructions.
- Give each test a name that describes the expected behaviour.
- Keep tests independent and repeatable.
- When a defect is found, add a test that reproduces it where practical.
- Never weaken or remove a valid test to make the suite pass.

A test result may be reported only after the tests have been run. State the command used and the number passed, failed, and skipped. After any code change, earlier results are out of date and the relevant tests must be run again.

## Code review checklist

- **Correctness:** does the code do what each requirement says?
- **Edge cases:** are empty, invalid, boundary, and duplicate inputs handled where relevant?
- **Failures:** are errors handled deliberately and reported clearly?
- **Readability:** can the code be understood without extra explanation?
- **Maintainability:** is there duplication or unnecessary complexity?
- **Scope:** is there anything the requirements do not ask for?

For each finding, state the problem, its effect, and the correction.

## Performance

- Start with clear, correct code and suitable data structures.
- Optimize only when a requirement, a measurement, or an obvious scaling problem justifies it.
- Run the tests again after every optimization.
- If no optimization is needed, say so and explain why.
