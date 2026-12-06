# Naturopathy & massage website

A single page (`index.html`) whose text comes from `content.json`. She edits the text through Pages CMS (config in `.pages.yml`), and there is no build step.

## Run it locally
```
python3 -m http.server 8765
```
Then open http://localhost:8765. Opening the file directly with file:// won't work, because the page has to fetch `content.json` from a server.

## Put it online (one time, ~20 min)
1. **GitHub**: create a repository and push these files (`.claude/` isn't needed).
2. **Hosting**: Cloudflare Pages → Create → Connect to Git → pick the repository.
   Leave the build command empty and set the output directory to `/`. Every change pushed to GitHub goes live automatically.
3. **Domain**: buy a domain and add it under Cloudflare Pages → Custom domains.
4. **CMS (you)**: sign in at https://app.pagescms.org with your GitHub account, install the Pages CMS GitHub App on the repository, and open the project.
5. **Her access**: in Pages CMS, invite her as a collaborator by e-mail. She doesn't need a GitHub account.
   She'll see "Mon site" with simple forms. When she clicks Save, the site updates about a minute later.

## What she can edit
Every text on the page: the announcement banner (shown only when filled in), the welcome section, her values, her specialty, the "how it works" steps, the treatments (grouped by category, with price, duration and photo), testimonials, the About section, her photo, contact details and the legal notice.

## Changing the design
That part is yours: styles are in the `<style>` block of `index.html`.
To make a new field editable, add it to `content.json`, `.pages.yml` and the script at the bottom of `index.html`.
