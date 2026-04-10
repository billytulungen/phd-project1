#!/bin/bash

cd "/Users/billytulungen/PhD Project"

# Cek apakah ada perubahan
if [[ -n $(git status --porcelain) ]]; then
    git add \
        "1. data management/1. do/" \
        "2. paper 1/1. dofiles/" \
        "2. paper 1/6. paper/" \
        "2. paper 1/CLAUDE.md" \
        "2. paper 1/PIPELINE.md" \
        "CLAUDE.md" \
        ".gitignore" 2>/dev/null

    git commit -m "auto: sync $(date '+%Y-%m-%d %H:%M')"
    git push origin main
fi
