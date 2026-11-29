# Git Workflow and Version Control

## 1. Introduction to Git

Git is a distributed version control system (DVCS) that helps developers manage changes to source code and project files. It maintains a history of modifications, allows developers to work independently, and supports collaboration without directly overwriting each other's work.

Git stores project snapshots through commits, allowing previous versions to be inspected or restored when required.

## 2. Git Architecture

A Git repository generally consists of three important working areas:

- **Working Directory:** The files where developers create or modify project content.
- **Staging Area (Index):** The area where selected changes are prepared before committing.
- **Local Repository:** Stores committed snapshots and version history.

### Workflow

Working Directory → Staging Area → Local Repository → Remote Repository

## 3. Repository Initialization

Initialize a repository in a project directory:

```bash
git init
```

Check repository status:

```bash
git status
```

View the configured remote repositories:

```bash
git remote -v
```

## 4. Tracking Changes

Stage all changes:

```bash
git add .
```

Stage a specific file:

```bash
git add README.md
```

Review staged and unstaged changes:

```bash
git status
git diff
git diff --staged
```

## 5. Commit Management

Commits create permanent checkpoints in the repository history.

```bash
git commit -m "Add project documentation"
```

View recent commits:

```bash
git log --oneline
```

A good commit message should be short, meaningful, and describe the change performed.

Examples:
- Add data ingestion documentation
- Update pipeline configuration
- Fix schema validation logic
- Add Git workflow notes

## 6. Synchronizing with GitHub

Push local commits to a remote repository:

```bash
git push origin main
```

Retrieve the latest changes from the remote main branch:

```bash
git pull origin main
```

## 7. Repository Hygiene

Use a `.gitignore` file to prevent unnecessary or sensitive files from entering version control.

Example:

```gitignore
.env
.venv/
__pycache__/
*.pyc
*.parquet
*.log
```

Avoid committing credentials, access tokens, private keys, and unnecessary generated data.

## 8. Best Practices

- Commit frequently using meaningful messages.
- Verify staged files before committing.
- Avoid committing secrets or large generated datasets.
- Pull remote changes before starting collaborative work.
- Keep commits focused on a single logical change.
- Use branches for new features and experiments.

## Conclusion

Git provides a reliable mechanism for maintaining project history, tracking modifications, and coordinating collaborative development. A structured Git workflow improves traceability, reliability, and maintainability of engineering projects.