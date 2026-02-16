# CLAUDE.md

> Guidelines for AI assistants working on the `alecprostok.github.io` repository.

## Repository Overview

This is a **GitHub Pages personal site** for the `Aprostok` GitHub account, hosted at `https://alecprostok.github.io`. The repository is in its initial state and does not yet contain site content or a build system.

## Project Status

- **State**: New/empty repository — no existing site content, build tooling, or CI/CD configuration
- **Hosting**: GitHub Pages (inferred from `<username>.github.io` naming convention)
- **Default branch**: To be established with the first commit

## Development Guidelines

### Getting Started

When building out this site, consider the following GitHub Pages-compatible approaches:

| Approach | Description |
|---|---|
| **Static HTML/CSS/JS** | Plain files served directly by GitHub Pages |
| **Jekyll** | GitHub Pages' built-in static site generator (Ruby-based, no build step needed on GitHub) |
| **Hugo / Astro / Next.js (static export)** | Requires a GitHub Actions workflow to build and deploy |

### File Conventions

- Place the main entry point at `index.html` (or `index.md` for Jekyll)
- Use lowercase filenames with hyphens for multi-word names (e.g., `about-me.html`)
- Keep assets organized: `assets/css/`, `assets/js/`, `assets/images/`

### Git Workflow

- Write clear, descriptive commit messages
- Keep commits focused — one logical change per commit
- The primary branch for GitHub Pages deployment is typically `main`

### Code Style

- Use consistent indentation (2 spaces for HTML/CSS/JS)
- Prefer semantic HTML elements (`<header>`, `<nav>`, `<main>`, `<footer>`, `<article>`, `<section>`)
- Keep CSS organized and avoid inline styles where possible

## Key Files (to be created)

| File | Purpose |
|---|---|
| `index.html` | Site homepage / entry point |
| `README.md` | Repository description and setup instructions |
| `.gitignore` | Ignore OS files, editor files, build artifacts |
| `CNAME` | Custom domain (if applicable) |

## Useful Commands

```bash
# Serve locally with Python (quick static server)
python3 -m http.server 8000

# If using Jekyll
bundle exec jekyll serve

# If using Node-based tooling
npm run dev
```

## Notes for AI Assistants

- This repository is starting from scratch — there are no existing patterns to preserve yet
- When adding features, prefer simplicity and standard GitHub Pages conventions
- Always verify that generated HTML is valid and accessible
- Do not add unnecessary dependencies — keep the site lightweight
- If a build system is introduced later, update this file to document it
