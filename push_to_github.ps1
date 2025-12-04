# PowerShell script to push to GitHub
# Run this after creating a GitHub repository

param(
    [Parameter(Mandatory=$true)]
    [string]$RepoUrl
)

Write-Host "Adding remote origin: $RepoUrl" -ForegroundColor Green
git remote add origin $RepoUrl

Write-Host "Renaming branch to main..." -ForegroundColor Green
git branch -M main

Write-Host "Pushing to GitHub..." -ForegroundColor Green
git push -u origin main

Write-Host "Done! Your code is now on GitHub." -ForegroundColor Green

