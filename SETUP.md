# Nidhish's animated GitHub profile

This update includes all seven GIFs, original artwork, fonts, icons, calendar, tests and workflow. Use this package alone. The initial tracker is the 21 December 2026 screenshot with 33 contributions across nine dates. Publishing exposes these activity dates and shades, including any seen only when signed in. No private repository names, access tokens or private commit messages are included.

## Install from Windows PowerShell

Save Nidhish-Terminal-AutoSync.zip to Downloads. Open the existing Nidhish-Profile-Upload folder in VS Code. Use the commands below one at a time. Stop on any error. Check that origin is Nidhishbhanse/Nidhishbhanse, the current branch is main, and status shows a clean working tree.

    Set-Location "$HOME\Downloads\Nidhish-Profile-Upload"
    git remote -v
    git status
    git pull --ff-only origin main
    git branch backup-before-streak-update
    Expand-Archive -LiteralPath "$HOME\Downloads\Nidhish-Terminal-AutoSync.zip" -DestinationPath . -Force
    git add README.md SETUP.md .github/workflows/refresh-profile.yml assets source data scripts
    git diff --cached --stat

Review the file list before publishing. Stop if unrelated files appear.

    git commit -m "Refresh animated terminal and blue streaks twice hourly"
    git push origin main

Open https://github.com/Nidhishbhanse/Nidhishbhanse/actions and check Refresh GitHub profile. Inspect the Test calendar and update public data log for the source, date range and active days. Run workflow on main also refreshes manually. To undo, revert your installation commit using git revert and push. If automated refreshes have changed files since installation, resolve conflicts before pushing.

## What updates

Checks run at minute 17 and 47 of each hour UTC, after relevant changes on main, and on manual dispatch. GitHub may delay or skip runs. A push to a different repository is picked up on a later check once GitHub credits the contribution. A day has one cell regardless of how many commits it includes. The visible year rolls forward. New public repos affect the count. Featured cards remain manually curated. The card dates track pushes, including those that are not credited as contributions.

The script prefers the public contribution graph's dates and levels. It falls back to GitHub GraphQL if the page format changes. The workflow uses only its built-in token. If the current response lacks an active day from the original screenshot within the window, the tracker uses the original levels through December 21, 2026 and new activity from the response after that. It labels this mixed view and suppresses an unverifiable total. This fallback cannot reconstruct missing future private activity or backdated edits to the reference period. A full response restores the normal view. If both sources fail the workflow fails before publishing. If you intentionally remove or hide activity, review data/reference.json and the public repository history. A scheduled workflow can be disabled after inactivity. Review Actions if updates stop.

The GitHub runner needs write access to main. The current profile query handles up to 100 owned public repositories. The schedule rerenders only changed cards. All GIFs play once. Reload to replay where supported.

## Local verification

Use Python 3.11 or later and run python scripts/test_calendar.py. For a cached build run python scripts/update_profile.py --offline and python scripts/render_gifs.py on Linux with Inkscape, ImageMagick and Fontconfig installed.
