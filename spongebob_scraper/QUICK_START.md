# Quick Start Checklist ✅

Follow these steps in order. Check off each one as you complete it!

## ☐ Step 1: Check Python

Open Terminal/Command Prompt and type:

**Windows:**
```
python --version
```

**Mac/Linux:**
```
python3 --version
```

**Need Python?** → Go to https://www.python.org/downloads/

---

## ☐ Step 2: Download the Code

1. On GitHub, click the green **"Code"** button
2. Click **"Download ZIP"**
3. Extract the ZIP file
4. Open the `spongebob_scraper` folder

---

## ☐ Step 3: Open Terminal in the Folder

**Windows:**
- Hold Shift + Right-click in the folder
- Select "Open PowerShell window here"

**Mac:**
- Drag the folder into Terminal after typing `cd `

**Linux:**
- Right-click → "Open Terminal here"

---

## ☐ Step 4: Install Packages

Copy and paste this command:

**Windows:**
```bash
pip install -r requirements.txt
```

**Mac/Linux:**
```bash
pip3 install -r requirements.txt
```

Wait for "Successfully installed..." ✅

---

## ☐ Step 5: Test Run (10 pages)

**Windows:**
```bash
python scraper.py --max-pages 10
```

**Mac/Linux:**
```bash
python3 scraper.py --max-pages 10
```

**Wait ~30 seconds**. You should see a progress bar! 🎉

---

## ☐ Step 6: Check the Results

**Windows:**
```bash
python verify_data.py
```

**Mac/Linux:**
```bash
python3 verify_data.py
```

You should see statistics about the scraped data!

---

## ☐ Step 7: Run Full Scrape (Optional)

When you're ready for the full 2000 pages (~30-60 minutes):

**Windows:**
```bash
python scraper.py
```

**Mac/Linux:**
```bash
python3 scraper.py
```

**Done!** Your data is in `spongebob_wiki_chunks.jsonl`

---

## 🆘 Having Issues?

- **"python not found"** → Try `py` instead of `python` on Windows
- **"No module named X"** → Run the install command again (Step 4)
- **Scraper seems stuck** → It's normal! It waits 1.5 seconds between pages
- **Other problems** → See `INSTALLATION_GUIDE.md` for detailed troubleshooting

---

## 📊 What You'll Get

After the full scrape:
- **~18,000+ text chunks** about SpongeBob
- Characters, episodes, locations, transcripts
- Ready for embedding and Pinecone upload
- Perfect for your RAG pipeline!

---

**That's it! You're all set!** 🧽⭐
