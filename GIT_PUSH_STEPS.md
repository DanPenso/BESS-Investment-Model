# Git workflow – push to GitHub

Run these in **Cursor Terminal** (Ctrl + `) or any terminal, from the project folder.

---

## 1. Initialize Git

```bash
cd "c:\Users\MSI Katana Gaming\BESS_Investment_Appraisal"
git init
```

---

## 2. Create the repo on GitHub

1. Go to **https://github.com/new**
2. **Repository name:** `BESS-Investment-Model`
3. Set visibility to **Public**
4. Do **not** add a README, .gitignore, or license (they already exist here).
5. Click **Create repository**.

---

## 3. Stage, commit, add remote, and push

**Stage and commit:**

```bash
git add .
git status
git commit -m "Initial commit: UK BESS Investment Appraisal - Day Ahead Arbitrage Model"
```

**Add the remote and push:**

```bash
git remote add origin https://github.com/DanPenso/BESS-Investment-Model.git
```

**Set branch and push:**

```bash
git branch -M main
git push -u origin main
```

---

## If Git is not recognized

Install Git for Windows: https://git-scm.com/download/win  
Then close and reopen the terminal and run the steps again.
