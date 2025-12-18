@echo off
REM Push current repo to GitHub remote (Windows cmd)
REM Usage: run this script from repository root: scripts\push_to_github.cmd

set REMOTE_URL=https://github.com/saeprojet/SAE_Biodiversite.git

echo Vérification des changements...
 git status --porcelain

echo Ajout des fichiers...
 git add .

echo Commit...
 git commit -m "chore: prepare repo, add requirements/README, webdriver-manager support, LPO scrapers" || (
   echo Aucun changement à committer
 )

echo Forcer la branche principale en 'main'...
 git branch -M main

echo Définition du remote origin...
 git remote remove origin 2>nul || echo Remote origin non existant
 git remote add origin %REMOTE_URL%

echo Push vers GitHub (vous devrez peut-être vous authentifier)...
 git push -u origin main

echo Terminé.
pause
