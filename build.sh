#!/bin/bash
set -e

# Step 0: Fetch new micro-posts from GoToSocial into the vault
echo "Step 0: Fetching new micro-posts from GoToSocial..."
python3 fetch_micro.py

# Step 1: Sync from Obsidian vault to /content/
echo "Step 1: Syncing content from Obsidian vault..."
rsync -a --exclude '.*' --exclude '_*' --delete "$CONTENT_SOURCE" content

# Step 2: Move pages to root
echo "Step 2: Moving pages to root..."
mv content/pages/* content/
rmdir content/pages

# Step 3: Rename index.md to _index.md
echo "Step 3: Renaming index.md files to _index.md..."
find content -name "index.md" -execdir mv {} _index.md \;

# Step 4: Stamp lastmod on notes from vault mtimes (lost in CI, so baked into front matter)
echo "Step 4: Stamping lastmod on notes..."
python3 stamp_lastmod.py

# Step 5: Pre-build processing (images, page bundles, etc.)
echo "Step 5: Running pre-build image processing..."
python3 prebuild.py

# Step 6: Build Hugo (from /content-processed/)
echo "Step 6: Building Hugo site..."
hugo --contentDir content-processed

echo "Build complete!"
