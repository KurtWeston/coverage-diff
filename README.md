# coverage-diff

Compare code coverage between git commits to catch coverage regressions in pull requests

## Features

- Parse coverage reports in lcov, cobertura, and coverage.py JSON formats
- Compare coverage between two git commits, branches, or tags
- Highlight lines that lost test coverage in the diff
- Show lines that gained coverage (newly tested code)
- Calculate overall coverage percentage change
- Display file-by-file coverage delta with color-coded output
- Filter results to show only files with coverage regressions
- Support configurable coverage threshold for CI/CD gates
- Generate exit codes for CI integration (fail on coverage drop)
- Show inline annotations with before/after coverage per line
- Output results in JSON format for programmatic consumption
- Handle renamed and moved files correctly using git history

## How to Use

Use this project when you need to:

- Quickly solve problems related to coverage-diff
- Integrate python functionality into your workflow
- Learn how python handles common patterns with click

## Installation

```bash
# Clone the repository
git clone https://github.com/KurtWeston/coverage-diff.git
cd coverage-diff

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

## Built With

- python using click

## Dependencies

- `click`
- `gitpython`
- `coverage`
- `lxml`
- `colorama`

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
