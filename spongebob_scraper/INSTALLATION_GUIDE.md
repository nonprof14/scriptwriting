# Complete Beginner's Installation Guide

Welcome! This guide will walk you through every step of setting up and running the SpongeBob Wiki scraper, even if you've never used Python before.

## Step 1: Check if Python is Installed

### On Windows:
1. Press `Windows Key + R`
2. Type `cmd` and press Enter
3. In the black window that opens, type:
   ```
   python --version
   ```
4. Press Enter

### On Mac:
1. Press `Command + Space`
2. Type `terminal` and press Enter
3. In the window that opens, type:
   ```
   python3 --version
   ```
4. Press Enter

### On Linux:
1. Open Terminal (usually Ctrl + Alt + T)
2. Type:
   ```
   python3 --version
   ```
3. Press Enter

### What You Should See:
- ✅ **Good**: Something like `Python 3.8.10` or `Python 3.9.7` or any version 3.8+
- ❌ **Not Installed**: "command not found" or an error message

---

## Step 2: Install Python (If Needed)

If Python is not installed:

### Windows:
1. Go to https://www.python.org/downloads/
2. Click the big yellow "Download Python" button
3. Run the downloaded file
4. **IMPORTANT**: Check the box that says "Add Python to PATH"
5. Click "Install Now"
6. Wait for installation to complete

### Mac:
1. Go to https://www.python.org/downloads/
2. Click "Download Python"
3. Open the downloaded .pkg file
4. Follow the installation steps

### Linux (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install python3 python3-pip
```

After installing, close and reopen your terminal/command prompt, then verify Python is installed (repeat Step 1).

---

## Step 3: Download the Code from GitHub

You have two options:

### Option A: Download ZIP (Easier for Beginners)

1. On the GitHub page, look for a green button that says **"Code"**
2. Click it
3. Click **"Download ZIP"**
4. Save the file somewhere you'll remember (like your Desktop or Documents)
5. Right-click the downloaded ZIP file and select **"Extract All"** (Windows) or double-click it (Mac)
6. You should now have a folder with the code inside

### Option B: Clone with Git (If You Have Git Installed)

```bash
git clone <your-repository-url>
```

---

## Step 4: Navigate to the Scraper Folder

### Windows:
1. Open the folder where you extracted the code
2. Find the `spongebob_scraper` folder
3. Hold Shift and right-click inside the folder (on empty space)
4. Select **"Open PowerShell window here"** or **"Open Command window here"**

### Mac/Linux:
1. Open Terminal
2. Type `cd ` (with a space after cd)
3. Drag the `spongebob_scraper` folder into the Terminal window
4. Press Enter

You should now see something like:
```
C:\Users\YourName\Downloads\scriptwriting\spongebob_scraper>
```
or
```
~/Downloads/scriptwriting/spongebob_scraper$
```

---

## Step 5: Install Required Packages

Now we need to install the packages the scraper needs.

### Windows:
```bash
pip install -r requirements.txt
```

### Mac/Linux:
```bash
pip3 install -r requirements.txt
```

**Press Enter and wait.**

You'll see lots of text scrolling. This is normal! It's downloading and installing packages.

### What You Should See:
```
Collecting requests>=2.28.0
  Downloading requests-2.31.0-py3-none-any.whl
Collecting beautifulsoup4>=4.11.0
  Downloading beautifulsoup4-4.12.2-py3-none-any.whl
...
Successfully installed beautifulsoup4-4.12.2 lxml-4.9.3 requests-2.31.0 tqdm-4.66.1
```

✅ **Success**: You see "Successfully installed..."

❌ **Error**: If you see red text with errors, try:
- **Windows**: `python -m pip install -r requirements.txt`
- **Mac/Linux**: `python3 -m pip install -r requirements.txt`

---

## Step 6: Run the Scraper!

### For a Test Run (Recommended First Time)

Start with just 10 pages to make sure everything works:

**Windows:**
```bash
python scraper.py --max-pages 10
```

**Mac/Linux:**
```bash
python3 scraper.py --max-pages 10
```

### What You'll See:

```
============================================================
SpongeBob Wiki Scraper
============================================================
Max pages: 10
Output file: spongebob_wiki_chunks.jsonl
============================================================

Scraping:  10%|████          | 1/10 [00:02<00:18, 2.10s/pages]
```

**This is working perfectly!** 🎉

The scraper is:
- Fetching pages from the SpongeBob wiki
- Cleaning the content
- Breaking it into chunks
- Saving everything to a file

### How Long Will It Take?

- **10 pages**: ~30 seconds
- **50 pages**: ~2-3 minutes
- **100 pages**: ~5 minutes
- **2000 pages**: 30-60 minutes

---

## Step 7: Understanding the Output

As the scraper runs, you'll see:

```
Scraping:  40%|███████▌      | 4/10 [00:08<00:12, 2.10s/pages]

[4/10] Progress: 40.0% complete, 47 chunks so far
```

This tells you:
- **4/10**: Scraped 4 out of 10 pages
- **40%**: 40% complete
- **47 chunks**: Created 47 text chunks so far
- **2.10s/pages**: Taking about 2 seconds per page

### When It Finishes:

```
========================================
SCRAPING COMPLETE
========================================
Total pages scraped: 10
Total pages skipped: 0 (duplicates/errors)
Total chunks created: 123

By type:
  character: 45 chunks
  location: 30 chunks
  episode: 25 chunks
  other: 23 chunks

Output file: spongebob_wiki_chunks.jsonl
Checkpoint file: scrape_checkpoint.json
========================================
```

---

## Step 8: Verify the Data

To check that everything worked correctly:

**Windows:**
```bash
python verify_data.py
```

**Mac/Linux:**
```bash
python3 verify_data.py
```

You'll see a detailed report like:

```
======================================================================
DATA VERIFICATION RESULTS
======================================================================

📊 Total chunks: 123
📄 Unique pages: 10
📏 Average chunk length: 1,524 characters

By Page Type:
  character     :     45 chunks ( 36.6%)
  location      :     30 chunks ( 24.4%)

Top 15 Most Mentioned Characters:
  SpongeBob           :     67 mentions
  Patrick             :     45 mentions
  Squidward           :     32 mentions
```

This confirms your data is good! ✅

---

## Step 9: Run the Full Scrape (When Ready)

Once you've confirmed the test works, run the full scrape:

**Windows:**
```bash
python scraper.py
```

**Mac/Linux:**
```bash
python3 scraper.py
```

This will:
- Scrape up to 2,000 pages
- Take 30-60 minutes
- Create ~18,000+ chunks
- Save to `spongebob_wiki_chunks.jsonl`

### Can I Stop and Resume?

Yes! If you need to stop:
1. Press `Ctrl + C` (Windows/Linux) or `Command + C` (Mac)
2. The scraper will save a checkpoint

To resume later:

**Windows:**
```bash
python scraper.py --resume
```

**Mac/Linux:**
```bash
python3 scraper.py --resume
```

---

## Step 10: Find Your Output Files

After scraping, you'll have these files in the `spongebob_scraper` folder:

### `spongebob_wiki_chunks.jsonl`
- This is your main output file
- Contains all the scraped and chunked data
- Each line is one chunk of text
- Ready to be embedded and uploaded to Pinecone

### `scrape_checkpoint.json`
- Saves your progress
- Lets you resume if interrupted
- Contains URLs visited and statistics

---

## Common Issues and Solutions

### Issue: "python is not recognized as a command"

**Solution**:
- On Windows, try `py` instead of `python`
- Or reinstall Python and check "Add Python to PATH"

### Issue: "No module named 'requests'"

**Solution**:
```bash
# Windows
pip install requests beautifulsoup4 lxml tqdm

# Mac/Linux
pip3 install requests beautifulsoup4 lxml tqdm
```

### Issue: "Permission denied"

**Solution**:
- **Mac/Linux**: Try `chmod +x scraper.py`
- Or run with `python3 scraper.py` instead of `./scraper.py`

### Issue: Script is very slow or stuck

**Solution**:
- This is normal! The scraper waits 1.5 seconds between pages to be polite
- For 10 pages = ~20-30 seconds minimum
- If it's truly stuck (no progress for 5+ minutes), press Ctrl+C and try again

### Issue: "Rate limited" message

**Solution**:
- The scraper automatically handles this
- It will wait and retry
- Just be patient - this is expected

---

## What to Do With the Output

Your `spongebob_wiki_chunks.jsonl` file is now ready for your RAG pipeline!

### Next Steps:
1. **Embed the chunks** using OpenAI's embedding API
2. **Upload to Pinecone** vector database
3. **Query during script generation** for accurate SpongeBob lore

Example code is in the main README.md file.

---

## Quick Command Reference

### First Time Setup:
```bash
# Windows
pip install -r requirements.txt

# Mac/Linux
pip3 install -r requirements.txt
```

### Test Run (10 pages):
```bash
# Windows
python scraper.py --max-pages 10

# Mac/Linux
python3 scraper.py --max-pages 10
```

### Full Scrape:
```bash
# Windows
python scraper.py

# Mac/Linux
python3 scraper.py
```

### Resume Interrupted Scrape:
```bash
# Windows
python scraper.py --resume

# Mac/Linux
python3 scraper.py --resume
```

### Verify Data:
```bash
# Windows
python verify_data.py

# Mac/Linux
python3 verify_data.py
```

---

## Still Need Help?

If you run into issues:

1. **Check Python version**: Must be 3.8 or higher
2. **Check you're in the right folder**: You should see `scraper.py` when you type `dir` (Windows) or `ls` (Mac/Linux)
3. **Try reinstalling packages**: Run the `pip install` command again
4. **Read error messages carefully**: They often tell you exactly what's wrong

---

## You're All Set! 🎉

You now know how to:
- ✅ Install Python and required packages
- ✅ Run the scraper
- ✅ Verify the output
- ✅ Resume if interrupted
- ✅ Troubleshoot common issues

Start with a small test (`--max-pages 10`) to make sure everything works, then run the full scrape when you're ready!

Good luck with your SpongeBob scriptwriting project! 🧽🌊
