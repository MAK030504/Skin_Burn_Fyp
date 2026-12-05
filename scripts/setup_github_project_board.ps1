# Creates a GitHub Projects v2 board and adds repo issues (Trello-style kanban).
# Prerequisite: gh auth refresh -s project,read:project

$ErrorActionPreference = "Stop"
$Owner = "MAK030504"
$Repo = "Skin_Burn_Fyp"
$ProjectTitle = "Skin Burn FYP — Roadmap"
$RepoFull = "$Owner/$Repo"

function Test-GhProjectScope {
    $null = gh project list --owner $Owner --limit 1 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host ""
        Write-Host "GitHub CLI needs the 'project' scope." -ForegroundColor Yellow
        Write-Host "Run:  gh auth refresh -s project,read:project" -ForegroundColor Cyan
        Write-Host "Then run this script again." -ForegroundColor Yellow
        exit 1
    }
}

Test-GhProjectScope

Write-Host "Creating project: $ProjectTitle ..." -ForegroundColor Green
$created = gh project create --owner $Owner --title $ProjectTitle --format json | ConvertFrom-Json
$projectNumber = $created.number
if (-not $projectNumber) {
    Write-Host "Could not read project number from gh output." -ForegroundColor Red
    exit 1
}

Write-Host "Linking to repository $RepoFull ..." -ForegroundColor Green
gh project link $projectNumber --owner $Owner --repo $Repo

Write-Host "Adding issues to the project (open + recently closed) ..." -ForegroundColor Green
$issues = gh issue list --repo $RepoFull --state all --limit 100 --json number,state,title
$items = $issues | ConvertFrom-Json
$added = 0
foreach ($issue in $items) {
    $url = "https://github.com/$RepoFull/issues/$($issue.number)"
    gh project item-add $projectNumber --owner $Owner --url $url 2>$null
    if ($LASTEXITCODE -eq 0) { $added++ }
}
Write-Host "Added $added / $($items.Count) issues." -ForegroundColor Green

$url = gh project view $projectNumber --owner $Owner --format json --jq .url 2>$null
if (-not $url) {
    $url = "https://github.com/users/$Owner/projects/$projectNumber"
}

Write-Host ""
Write-Host "Project #$projectNumber is ready." -ForegroundColor Green
Write-Host "URL: $url"
Write-Host ""
Write-Host "In the browser: open the project -> Layout -> Board -> group by Status." -ForegroundColor Cyan
Write-Host "Move closed issues to Done; see Documenations/GITHUB_PROJECT_BOARD.md" -ForegroundColor Cyan

try {
    gh project view $projectNumber --owner $Owner --web
} catch {
    # optional
}