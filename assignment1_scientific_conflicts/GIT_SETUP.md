# Git setup for Assignment 1

The assignment brief requires the code to be in a Git repository. Keep using the same repository for Assignments 2 and 3. The brief does not identify a hosting service or the channel for submitting the repository URL.

## One-time setup

1. Extract the project and open CMD in its `assignment1_scientific_conflicts` folder.
2. Install Git for Windows if `git --version` is not recognized.
3. Create an empty GitHub or GitLab repository (do not pre-create a README/license).
4. Run:

```cmd
git init
git add .
git status
git commit -m "Prepare Assignment 1 scientific conflict prompting"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPOSITORY.git
git push -u origin main
```

Replace the URL with your own remote URL.

## After the TA checkpoint and experiments

After the TA has approved the pairs, the six valid model outputs have been generated, and you have completed the manual review and report, commit the finished results:

```cmd
git add data gold_labels prompts sources run_experiments.py evaluate.py check_groq.py README.md reports evaluation outputs
git status
git commit -m "Complete Assignment 1 experiments and evaluation"
git push
```

Check `git status` before committing. Never commit `.env`, API keys, private credentials, or virtual environments. `.gitignore` excludes them. Keep the six JSON outputs and `run_metadata.json` in the repository after the final run.

The assignment brief only specifies a Git repository; it does not name GitHub, GitLab, OLAT, or another submission endpoint. Confirm where to provide the repository URL with the course instructions or TA.
