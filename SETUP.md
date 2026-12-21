# Nidhish Bhanse · Terminal profile

Open Nidhish-Terminal.html locally in a browser. Reload to replay the intro. Reduced motion disables animation. The standalone preview is a snapshot. GitHub uses the SVGs in assets.

## Review a branch before publishing

Extract the ZIP separately. In your current Nidhishbhanse-GitHub-Profile folder in VS Code, run each line in PowerShell. Stop if the working tree has changes or a command fails. Check origin is Nidhishbhanse/Nidhishbhanse.

    git status --short
    git remote -v
    git switch main
    git pull --ff-only
    git switch -c grayscale-terminal

Copy the extracted contents into the repository, including .github and source. Merge folders and replace matching files. Keep the original .git folder. The new workflow replaces refresh-profile.yml so the old design won't regenerate.

    git add README.md SETUP.md .github/workflows/refresh-profile.yml scripts/update_profile.py assets source data/dashboard.json
    git diff --cached --stat
    git commit -m "Build grayscale ASCII terminal profile with PowerShell activity"
    git push -u origin grayscale-terminal

Review the README on this branch, then open https://github.com/Nidhishbhanse/Nidhishbhanse/compare/main...grayscale-terminal and create a pull request. Merge when satisfied. To restore the previous version, revert the pull request.

## Data and animation

The offline calendar contains 18 indexed commits from lockBox, media-library-web-application and the profile repository across three UTC dates. The three profile metrics are snapshot values. The first successful run replaces these with the GitHub API results. The initial grid is deliberately sparse.

After merge, check Actions → Refresh GitHub profile. Run manually on main if necessary. Scheduled daily at 12:23 UTC. Requires Actions with contents write access and permission to push to main. Uses the automatic GITHUB_TOKEN. No personal token needed. For more than 100 public repositories add pagination. Project dates update from pushedAt.

A streak counts consecutive calendar dates with contributions through the last date displayed. Blue intensities represent 1, 2–3, 4–6 and 7+ contributions. GitHub's separate built-in graph stays unchanged. A client may suppress motion or substitute fonts.

Edit scripts/update_profile.py and run python scripts/update_profile.py --offline to rebuild from the cache. The portrait is the original grayscale PNG. Text uses Monaspace Neon from lockBox. The heading requests Helvetica Neue 27 Ultra Light Condensed by name, with bolder styling and embedded Open Sans Condensed Light as fallback. Icons from devicons/devicon. License files are in source.
