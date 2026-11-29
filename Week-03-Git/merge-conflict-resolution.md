# Git Merge Conflict and Resolution

## 1. What Is a Merge Conflict?

A merge conflict occurs when Git cannot automatically combine changes from different branches. It commonly happens when multiple branches modify the same lines of a file or when one branch modifies a file that another branch deletes.

Git requires manual intervention to determine which changes should be preserved.

## 2. Common Causes

- Multiple branches modify the same section of a file.
- Conflicting changes are introduced into the same file.
- A file is modified on one branch and deleted on another.
- Branches contain incompatible changes that cannot be automatically merged.

## 3. Conflict Demonstration

Assume two branches modify the same README line.

### Branch A

```text
Git is used for collaborative software development.
```

### Branch B

```text
Git supports version tracking and team collaboration.
```

When both changes are merged, Git may display:

```text
<<<<<<< HEAD
Git is used for collaborative software development.
=======
Git supports version tracking and team collaboration.
>>>>>>> branch-b
```

## 4. Understanding Conflict Markers

- `<<<<<<< HEAD` – Beginning of the current branch's conflicting content.
- `=======` – Separates the two conflicting versions.
- `>>>>>>> branch-b` – Marks the end of the incoming branch's conflicting content.

These markers are temporary and must be removed during resolution.

## 5. Conflict Resolution Procedure

1. Identify the conflicted files using `git status`.
2. Open the file in Visual Studio Code.
3. Examine both conflicting versions.
4. Decide which content should be retained.
5. Combine both changes if appropriate.
6. Remove all conflict markers.
7. Save the corrected file.
8. Stage the resolved file.
9. Commit the resolution.
10. Push the updated main branch if required.

## 6. Useful Commands

Check the conflict status:

```bash
git status
```

Open the conflicted file in VS Code:

```bash
code README.md
```

Stage the resolved file:

```bash
git add README.md
```

Commit the resolution:

```bash
git commit -m "Resolve merge conflict in README"
```

Push the resolved changes:

```bash
git push origin main
```

If the merge must be cancelled before resolution:

```bash
git merge --abort
```

## 7. Conflict Prevention Best Practices

- Pull the latest changes before starting work.
- Communicate with collaborators about files being modified.
- Keep branches focused on individual tasks.
- Commit small and logical changes.
- Avoid editing the same sections across multiple branches when possible.

## 8. Learning Outcome

Successfully resolving a merge conflict demonstrates the ability to manage parallel development, interpret conflicting changes, manually reconcile content, and restore a consistent repository state.

## Conclusion

Merge conflicts are a normal part of collaborative development. Understanding Git's conflict markers and resolution workflow helps developers safely integrate changes without losing important work.