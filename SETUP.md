# GitHub Profile — setup guide (Krishna Kumar)

## What is included?

- `README.md` — full profile, project cards, stats, city, fish tank and snake
- `assets/banner.svg` — terminal-style custom banner
- `assets/city.svg` — isometric city with animated rooftop lights
- `assets/fish-tank.svg` — aquarium with moving fish, bubbles and contribution tiles
- `scripts/generate_profile.py` — fetches real contribution data from GitHub GraphQL and generates both SVGs
- `.github/workflows/generate-visuals.yml` — automatic refresh for city and aquarium
- `.github/workflows/update-profile.yml` — automatic contribution snake, published to output branch
- `tests/test_generate_profile.py` — offline tests

The initial visuals are explicitly marked **DESIGN PREVIEW / NOT LIVE DATA**. After the first successful workflow, their illustrated previews are replaced by contribution data. No real contribution totals are fabricated. The city is a 3D-style isometric SVG, not a WebGL scene; GitHub profile README images cannot run custom JavaScript. SVG animations may be static depending on the browser/image viewer and reduced-motion settings.

## Option A — upload to a new empty repository (VS Code / PowerShell)

1. Create a public repository named exactly **krishna-kumar-0** at https://github.com/new. Leave "Add a README", .gitignore and license unchecked if the repository is empty.
2. Extract this ZIP, open the extracted `krishna-kumar-0-github-profile` folder in VS Code, and open its terminal.
3. Run the commands below:

```powershell
git init
git add .
git commit -m "Build GitHub profile with city and aquarium"
git branch -M main
git remote add origin https://github.com/krishna-kumar-0/krishna-kumar-0.git
git push -u origin main
```

If a remote already exists, check it using `git remote -v`. If push is rejected, do not force push. Use Option B if the remote repository already contains your profile.

## Option B — update an existing repository without deleting history (recommended)

1. In PowerShell run `git clone https://github.com/krishna-kumar-0/krishna-kumar-0.git` in a separate folder (unless you already have a local clone).
2. Copy the extracted package's contents into your clone (not the containing ZIP folder). Merge/replace matching files after reviewing them. Do not delete the clone's hidden `.git` directory. Make sure the hidden `.github` directory is copied.
3. In the clone, run:

```powershell
git status
git add README.md SETUP.md assets scripts tests .github
git commit -m "Add contribution city and animated aquarium"
git push
```

## Run GitHub Actions

1. Open the profile repository -> **Actions**. Enable Actions if prompted.
2. Select **Generate 3D City and Fish Tank** -> **Run workflow** -> choose main -> **Run workflow**. The initial push may already start it.
3. Select **Generate contribution snake** -> **Run workflow** as well.
4. Wait until both workflow runs show a green check. Refresh your public profile at https://github.com/krishna-kumar-0. GitHub image caching may delay new graphics.
5. City and aquarium update daily at 00:35 UTC (06:05 IST); snake updates at 00:20 UTC (05:50 IST). Scheduled jobs can be delayed by GitHub.

### Troubleshooting

- **Actions cannot push**: Check repository **Settings -> Actions -> General** and allow appropriate workflow permissions. The workflow requests `contents: write`. Branch protection rules may still block generated commits.
- **GraphQL authentication/permission error**: The workflow first tries GitHub's automatically provided token. If it cannot read your contribution calendar, create an appropriately scoped personal access token for a public contribution calendar, then save it as an Actions repository secret named `PROFILE_TOKEN` in **Settings -> Secrets and variables -> Actions**. Do not put tokens into code, README files, commits, or chat. Rerun the workflow. Private contributions depend on account visibility and token access; only counts/dates (not commit messages) are used.
- **City still says DESIGN PREVIEW**: Check that the city workflow succeeded and committed the new SVGs on the default branch. Verify the updated file under `assets/city.svg`.
- **Snake not visible**: Check that the contribution snake workflow succeeded and the `output` branch contains both generated snake SVGs.
- Third-party stats and skill icons may occasionally be unavailable or rate-limited.

## Local checks (optional)

Requires Python 3.10+; no additional libraries for the generators.

```powershell
python -m unittest discover -s tests -v
python scripts/generate_profile.py --placeholder --output preview
```

Open `preview/city.svg` and `preview/fish-tank.svg` directly in Chrome or Edge to view the art and animations. For live data, make a GitHub API token available in the `GH_TOKEN` environment variable locally (never commit it), then run `python scripts/generate_profile.py`. The example data used by tests are never included as live stats.

The profile uses the confirmed LinkedIn and GitHub URLs. The previously included email was removed because it has not been confirmed for public sharing. Check the project link and descriptions before publishing. Nothing is pushed to GitHub by this ZIP itself.
