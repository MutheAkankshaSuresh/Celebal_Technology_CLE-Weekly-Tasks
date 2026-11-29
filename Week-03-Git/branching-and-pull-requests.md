# Branching Strategy and Pull Request Workflow

## 1. Introduction

Branching allows developers to work on new features, fixes, and documentation independently from the stable main branch. It supports parallel development while reducing the risk of introducing unfinished changes into the main codebase.

## 2. Main Branch

The `main` branch represents the primary project version. It should contain stable, reviewed, and integrated changes.

Developers should avoid directly modifying the main branch for every feature or experiment.

## 3. Feature Branch Strategy

A feature branch is created to implement a specific change.

Example branch naming conventions:

- `feature/add-documentation`
- `feature/data-validation`
- `fix/incorrect-schema`
- `docs/update-readme`

Create a branch:

```bash
git switch -c feature/add-week3-documentation
```

List branches:

```bash
git branch
```

Switch between branches:

```bash
git switch main
```

## 4. Feature Development Workflow

### Step 1 – Create a branch

```bash
git switch -c feature/add-week3-documentation
```

### Step 2 – Modify project files

Create or update the required documentation or source files.

### Step 3 – Stage changes

```bash
git add .
```

### Step 4 – Commit changes

```bash
git commit -m "Add Week 3 Git documentation"
```

### Step 5 – Push the branch

```bash
git push -u origin feature/add-week3-documentation
```

## 5. Pull Request Workflow

A Pull Request (PR) is a mechanism for proposing changes from one branch into another branch. It allows contributors to discuss, review, and validate changes before integration.

### Pull Request Lifecycle

1. Develop changes on a feature branch.
2. Commit the changes locally.
3. Push the feature branch to GitHub.
4. Create a Pull Request targeting `main`.
5. Review the modified files.
6. Add comments or request modifications if needed.
7. Approve the PR.
8. Merge the approved changes.
9. Synchronize the local main branch.

## 6. Updating Local Main

After merging a PR on GitHub:

```bash
git switch main
git pull origin main
```

## 7. Benefits of Branching and Pull Requests

- Isolates unfinished work from the stable project.
- Enables multiple contributors to work simultaneously.
- Improves collaboration and accountability.
- Supports review before integration.
- Provides traceability through commit and PR history.
- Reduces the possibility of accidental changes to production code.

## Conclusion

Branching and Pull Requests form an essential collaborative development workflow. They allow developers to contribute independently while maintaining code quality, visibility, and controlled integration into the main codebase.