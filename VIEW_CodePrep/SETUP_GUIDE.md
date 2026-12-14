# VIEW CodePrep — Setup and User Guide

**Platform maintenance:** Dr. E. Uma Shankar Rao, Associate Professor & Head Training · 📞 8885411100 (shown on every page; editable in Settings)
**VIGNAN'S INSTITUTE OF ENGINEERING FOR WOMEN · Department of Training & Placements**

CodePrep is a coding practice and proctored exam platform. It runs on **one computer in your college** (a lab PC or a server). Students open it in Chrome or Edge from any computer on the college network. No internet connection is needed during an exam.

---

## 1. What it does

**Students**
- Register with name, roll number, branch, section, year, email and phone, then log in.
- Practise coding problems in **C, C++, Java and Python**. Code is compiled on the server and checked against **sample tests and hidden test cases**.
- Register for scheduled exams, take them in a proctored exam room, and see their scores, attendance and progress.

**Trainers (Training & Placement cell)**
- **Question bank:** add questions by topic and level, with sample and hidden test cases. Fill expected outputs automatically from your own reference solution in any of the 4 languages. Mark questions as *exam-only* so students can't see them before the exam. Import and export questions as JSON.
- **Exams:** schedule by date and time, duration and branches. Choose whether students must register in advance and set a registration deadline. Pick questions by topic or level, or pick them at random, and set marks per question. Choose the allowed languages.
- **Strict proctoring settings:** full screen required; copy, paste, cut, drag-and-drop and right-click blocked; tab and window switches detected; a limit after which the exam closes automatically; shuffled question order; re-entry policy; late-entry window.
- **Live monitor:** see who is online, their current score and their violation count during the exam. You can end, re-open or reset a student's attempt.
- **Results:** ranking by score, then time, then violations. Per-question scores and the code behind every score. A question-wise performance chart.
- **Code similarity check:** flags pairs of students whose solutions match even after variable renaming, for spotting copying.
- **Shortlist:** filter students by minimum score % and maximum violations, then download the list.
- **Attendance register** across all exams, plus practice activity for the last 30 days.
- **Dashboards:** active students, submissions per day, branch-wise numbers, top performers, recent exams.
- **CSV exports** (open in Excel): students, results, shortlist, violations, attendance, question bank.

---

## 2. What you need

| | Minimum | Recommended for 60+ students at once |
|---|---|---|
| Computer | 4 CPU cores, 8 GB RAM | 8+ cores, 16 GB RAM |
| Operating system | Ubuntu 22.04/24.04 (best), or Windows 10/11 | Ubuntu server or Docker |
| Software | Python 3.9+, GCC/G++, Java JDK 17+ | same |
| Network | All lab PCs on the same LAN as the server | wired LAN |

Exams are judged on the server. More CPU cores means faster results when many students press Submit together. In testing, 40 simultaneous submissions (10 each in C, C++, Java and Python) finished in about 15 seconds on a 2-core machine.

> **Use Linux (or Docker) for exams.** On Linux, when the server runs as root, every student program runs as a separate unprivileged user, with time, memory, output and process limits. Student code then cannot read the database (hidden test cases, other students' answers). Windows works for practice, but these protections are weaker there.

---

## 3. Installation

### Option A — Ubuntu Linux (recommended)
```bash
sudo apt update
sudo apt install -y python3 gcc g++ default-jdk unzip
sudo mkdir -p /opt/codeprep && sudo unzip VIEW_CodePrep.zip -d /opt/codeprep
cd /opt/codeprep/VIEW_CodePrep
sudo python3 server.py --port 8080
```
The server prints the address students should open, for example `http://192.168.1.20:8080`.

To start it automatically when the computer boots, copy `codeprep.service` to `/etc/systemd/system/`, correct the folder path inside it, then run:
```bash
sudo systemctl daemon-reload && sudo systemctl enable --now codeprep
```

### Option B — Docker (any operating system with Docker)
```bash
cd VIEW_CodePrep
docker compose up -d --build
```
Data is kept in the `data` folder next to `docker-compose.yml`. Change `VCP_ADMIN_PASSWORD` in `docker-compose.yml` before the first start.

### Option C — Windows (quick start or practice)
1. Install **Python 3.12** from python.org. Tick *Add Python to PATH* during setup.
2. Install the **C/C++ compiler and Java JDK**. The easiest way: right-click **install_compilers_windows.bat**, choose *Run as administrator*, and wait for it to finish. It needs internet once. Or install them manually:
   - **GCC/G++:** download WinLibs (MinGW-w64, UCRT, 64-bit, zip) from winlibs.com and unzip it so that `C:\mingw64\bin\gcc.exe` exists. MSYS2, TDM-GCC, or the MinGW that comes with **Code::Blocks** or **Dev-C++** also work.
   - **Java:** install **Eclipse Temurin JDK 21** from adoptium.net (tick *Set JAVA_HOME* and *Add to PATH*).
3. **Close and reopen** the CodePrep window (start_windows.bat) after installing, so it picks up the new compilers.
4. Double-click **start_windows.bat**. The window lists each language and shows **NOT FOUND** for anything missing. When Windows Firewall asks, allow access on private networks.

CodePrep finds compilers automatically in PATH and in the usual folders: `C:\mingw64`, `C:\msys64`, `C:\TDM-GCC-64`, the Code::Blocks and Dev-C++ folders, WinGet packages, and `C:\Program Files\Java` / `Eclipse Adoptium` / `Microsoft` / `Zulu`. If your compiler is somewhere else, point to it before starting the server:
```
set VCP_GCC=D:\tools\mingw64\bin\gcc.exe
set VCP_GXX=D:\tools\mingw64\bin\g++.exe
set VCP_JAVAC=D:\jdk21\bin\javac.exe
set VCP_JAVA=D:\jdk21\bin\java.exe
python server.py --port 8080
```

### Check that it works
Open `http://localhost:8080` on the server and log in as the trainer. Go to **Settings → Compilers on this server**. All 4 languages should show a version. Any that says *Not installed* will not work.

---

## 4. First login
- **Username:** `admin`  **Password:** `admin@123` (or the `VCP_ADMIN_PASSWORD` you set)
- **Change the password immediately** in **Settings → Change trainer password**.
- 48 starter problems (Easy, Medium and Hard; arrays, strings, math, DP, graphs and more) are loaded into the question bank for practice.

---

## 5. Running a coding exam — step by step

1. **Students:** let them self-register at the site. Alternatively, go to **Students → Import from CSV** using `samples/students_template.csv`; if the password column is empty, the roll number becomes the password. In **Settings** you can turn off self-registration or require approval.
2. **Questions:** go to **Question bank → Add question**. Choose the topic and level, and write the statement and input/output formats. Add at least 1 sample and 3–5 hidden test cases, including edge cases (smallest, largest, negative, duplicates). Paste a correct solution and click **Generate outputs** to fill the expected outputs. **Untick "Visible in practice"** for exam questions, so nobody sees them in advance.
3. **Schedule:** go to **Exams → Schedule a new exam**. Set the title, start time, duration, branches, registration rule, questions with marks, and the proctoring settings. Choose *In the college lab* or *From home (remote proctoring)*. *Warnings before termination* = 3 means the 4th violation terminates the exam for malpractice.
4. **Registration:** students see the exam on their dashboard and click **Register** before the deadline.
5. **Exam day:** students log in, open **Exams → Enter exam**, read the rules, tick *I agree* and start in full screen. Open **Live monitor** to watch progress and violations.
6. **After the exam:** open **Results & ranking**, **Violation log** and **Code similarity**. Use **Shortlist** to export students above a score cut-off with few violations.

### What counts as a violation (all recorded with time)
| Event | How it is detected |
|---|---|
| Switching tab or minimising the browser | Page visibility change |
| Clicking another window or app (e.g. Alt+Tab) | Window loses focus |
| Leaving full screen | Full-screen exit (student must re-enter) |
| Copy / paste / cut / drag-and-drop | Blocked, and the attempt is recorded |
| Large block of code appearing at once | Editor detects 80+ characters inserted in one go |
| Developer tools / view source keys, Print Screen | Key detection |
| Logging in from another device | Only one login per student; the new login is recorded |
| Re-opening the exam page (refresh, crash) | Recorded as a re-entry (if re-entry is allowed) |
| Network address change during the exam | Recorded |

Each violation shows the student a red **"Warning n of 3"** message. The next violation after the last warning **closes the exam automatically** and shows the student a **"⛔ MALPRACTICE ATTEMPT DETECTED"** final report: the exam, the student, the score at termination, and every recorded violation with its time. The same report appears on the trainer **Dashboard** (*Malpractice terminations · last 30 days*) and in the exam's **Malpractice & proctoring** tab, together with the camera photos in remote mode. The score at termination is final. You can **Re-open** an attempt if a violation was genuine (for example, a power cut).

### Honest limits of browser proctoring
A browser cannot see a mobile phone, a second person, or notes on the desk. It also cannot stop another device on the network. Combine CodePrep with **lab invigilation**, use **exam-only questions**, and check the **code similarity report** before final shortlisting. For the strictest setup, run lab PCs with Chrome in kiosk mode and block other websites on the lab network.

---

## 6. Reports
| Where | What you get |
|---|---|
| Dashboard | Active students, submissions per day, recent exam attendance and averages, top performers, branch counts |
| Students → click a student | Exam history (score, rank, attendance, violations), all submissions with code, active days |
| Exam → Results & ranking | Rank, score, %, per-question marks (click to view code), violations, how the attempt ended |
| Exam → Malpractice & proctoring | Terminated / warned / clean counts, each student's violations with times, identity photo and webcam photos (photos taken at each violation are outlined in red) |
| Exam → Shortlist | Filter by minimum % and maximum violations → CSV |
| Attendance | P / A for every exam, attendance %, practice days; filter students below a % |
| CSV exports | Students, results, shortlist, violations, attendance, question bank (Excel-friendly) |

---

## 7. Backup
All data is in one file: `data/codeprep.db`. Copy it to a pen drive or another computer after each exam. To move the platform to another computer, copy the whole folder, including `data`.

## 8. Troubleshooting
| Problem | Fix |
|---|---|
| Students can't open the site | Use the LAN address printed by the server, not `localhost`. Allow port 8080 in the firewall: `sudo ufw allow 8080` |
| "C compiler (gcc) is not installed" or a language shows *Not installed* | **Windows:** run `install_compilers_windows.bat` as administrator (or install WinLibs/JDK manually), then close and restart `start_windows.bat`. **Ubuntu:** `sudo apt install -y gcc g++ default-jdk`, then restart the server. **Docker:** rebuild with `docker compose up -d --build`. Check **Settings → Compilers on this server** — all 4 should show a version |
| Java "class not found" | The student must write `public class Main` (any public class name also works) |
| A student's exam closed by mistake | Exam → Results → **Re-open** (continue) or **Reset** (start again; deletes their submissions) |
| Results are slow during a big exam | Use a machine with more CPU cores. Set `VCP_JUDGE_SLOTS` to the number of cores |
| Webcam does not start at home | The site must open over **https://** (section 9.1); the student must allow camera access in the browser and close other apps using the camera |
| AI generation fails or drafts are "Not verified" | Settings → **Test AI connection**; check the key, model name and credit. A *Not verified* draft means the two AI solutions disagreed — discard it or fix it manually |
| Forgot the trainer password | On the server run `python3 server.py --reset-admin NewPassword123` (Windows: `python server.py --reset-admin NewPassword123`) |

Default limits: 2 seconds per test for C/C++ (Java gets 2×+1 s, Python 3×), 512 MB memory, 4 MB output, 100 KB source code. You can change the time limit per question.

---

## 9. Exams from home (pandemic, cyclone or other holidays)

The same exam can run in the lab or at home. In **Schedule exam → Strict proctoring**, choose *From home on their own laptops (remote proctoring)*.

### 9.1 Make the platform reachable from home, with HTTPS
Browsers allow the webcam only over **HTTPS** (or on `localhost`). Choose one option:

| Option | Steps | Best for |
|---|---|---|
| **A. Cloudflare Tunnel** (free, no router changes) | On the college server, install `cloudflared` and run `cloudflared tunnel --url http://localhost:8080`. Share the `https://….trycloudflare.com` link it prints. For a fixed address use a named tunnel with your own domain. Start the server with `VCP_TRUST_PROXY=1` so the real student IP addresses are recorded | Quickest; uses the college PC |
| **B. Cloud VM** (AWS, Azure, GCP, DigitalOcean; 2–4 vCPU, 4–8 GB) | Install as in section 3 (Docker is easiest). Put Caddy or Nginx in front for a free Let's Encrypt certificate, or run `python3 server.py --port 443 --cert fullchain.pem --key privkey.pem` | 200+ students at once |
| **C. College domain + port forwarding** | Ask IT to forward port 443 to the server, use a certificate for the college sub-domain and start with `--cert` / `--key` | IT-managed campus |

The **Settings** page and the student exam page warn if the site is not on HTTPS.

### 9.2 What remote mode adds
| Feature | What happens |
|---|---|
| System check before start | HTTPS, browser (Chrome/Edge), camera working, single screen; the **Start** button stays disabled until it passes |
| Identity photo | Taken before the exam and on every re-entry; shown in the report |
| Webcam snapshots | Every N seconds (you choose) **and** at every violation; stored on your server in `data/snapshots` |
| Face check (Chrome/Edge with face detection) | *No face* and *more than one face* are recorded as violations |
| Camera covered or turned off | Detected from the image or the stopped camera track; counted as a violation |
| Second monitor | Detected where the browser supports it; counted as a violation |
| Background noise | Logged for your information only, never counted |
| Minimise, tab switch, Alt+Tab, leaving full screen, copy/paste, devtools, another login, IP change | Same as the lab, with warnings and malpractice termination |

**Honest limits.** Face detection works only in browsers that offer it (Chrome/Edge on most laptops); elsewhere you still get the photos to review. No browser can see a phone held below the camera or a person who stays out of frame. For final shortlisting, use the home exam as a first filter and confirm top students with a lab round or a short viva on their own code.

---

## 10. AI question generator

Go to **Question bank → ✨ Generate with AI**. Type a request, choose a hiring level (salary band), topic, difficulty, count and number of hidden tests, then click **Generate**.

**How it stays correct:** the AI writes the statement, edge cases, a random large-test generator and two reference solutions (Python and C++). CodePrep then runs **both solutions in its own judge**. The expected outputs come from the judge, never from the AI. A question is marked **✓ Verified** only if both solutions agree on every test. Every question is saved as a **draft**: preview it, edit it, then **Add to bank** or **Discard**. Each one gets 3 progressive hints and a model approach.

| Hiring level | Typical salary | Type of problems |
|---|---|---|
| Service · standard | ≈ 3–4.5 LPA | Arrays, strings, maths, simple greedy, direct implementation |
| Specialist / digital | ≈ 5–9 LPA | Hashing, prefix sums, two pointers, sliding window, binary search on answer, 1-D/2-D DP |
| Premium / product | 10+ LPA | Graphs, DSU, Fenwick/segment tree, monotonic stack, bitmask DP, tight constraints |

### Connecting an AI provider (Settings → AI question generator)
| Provider | Settings |
|---|---|
| **Anthropic (Claude)** | Provider *Anthropic*, paste the API key from console.anthropic.com, model `claude-sonnet-5-5` |
| **OpenAI or another OpenAI-compatible service** (Groq, Together, OpenRouter …) | Provider *OpenAI-compatible*, base URL (for example `https://api.openai.com/v1`), key and model name |
| **Google Gemini (free key, recommended if you have no key)** | Get a key at aistudio.google.com → *Get API key*. Provider *OpenAI-compatible*, base URL `https://generativelanguage.googleapis.com/v1beta/openai`, paste the key, model = a *gemini-…-flash* name copied exactly from AI Studio (without `models/`) |
| **Groq (free key)** | Key at console.groq.com/keys. Base URL `https://api.groq.com/openai/v1`, model `openai/gpt-oss-120b`. Generate 1–2 questions at a time |
| **Ollama (free, offline, on your own PC)** | Install Ollama and pull a coding model; provider *OpenAI-compatible*, base URL `http://localhost:11434/v1`, any key, model name as pulled. Smaller local models fail verification more often |

Click **Test AI connection** after saving. The key is stored only on your server, shown masked, and never sent to students. AI usage is billed by your provider. Each question needs one AI call plus a few seconds of judging.

### Ready-made company-tier pack (no AI key needed)
The server loads **18 extra questions** automatically from `seed/packs/company_tier_pack.json`: 6 per hiring level. Every reference solution was checked against a brute-force solution on hundreds of random inputs, and each question has a large hidden test that slow O(N²) solutions fail. Each has 3 hints and an approach. The Tier 1 questions are visible in practice. Tier 2 and 3 are **exam-only** until you tick *Visible in practice*.

### Hints in practice
In practice mode a student can open hints one at a time. Hint use is recorded and shown in the student's report, so you can tell who solved a problem independently. Hints are never available inside an exam.

---

## 11. New questions without any AI key: question packs

The **Question bank** page shows a **📦 Question packs** panel.

* **Installed packs:** `company_tier_pack.json` (18 questions) and `weekly_pack_2.json` (30 questions).
* **Automatic weekly release:** `weekly_pack_2.json` adds 12 questions immediately, then 6 new questions every Monday (14, 21 and 28 December 2026), with no action from you. The server checks every hour; the panel shows how many are still scheduled and the next date. The server must be running (or be started) on or after the release date.
* **New packs from your trainer or from Claude:** click **Upload question pack (.json)** and choose the file. Questions are added at once (or on their scheduled dates). Questions whose title already exists are skipped, so uploading twice is safe. You can also copy the file into `seed/packs` and restart the server.
* Every pack question has a large hidden test that slow solutions fail, 3 hints and a model approach. Service-level (Tier 1) questions are visible in practice; Tier 2 and 3 questions are exam-only until you tick *Visible in practice*.
* **Pack file format:** a JSON list of questions in the same format as *Import JSON*, with an optional `"release": "YYYY-MM-DD"` on each question.

---

## 12. Run CodePrep automatically every day (no manual start)

### Windows (one-time setup, about 2 minutes)
1. Close `start_windows.bat` if it is open.
2. Open the `autostart` folder and double-click **`install_autostart_windows.bat`**. Click **Yes** when Windows asks for administrator permission.
3. When asked, press **Enter** (option 1): CodePrep then starts every time the computer is switched on, before anyone logs in, with no password. Choose 2 only if you want it to start after you log in.
4. Wait for **SUCCESS** and the student address.

What it sets up: a Windows scheduled task (running under the built-in SYSTEM service account) that starts CodePrep in the background at every start-up and restarts it within seconds if it ever stops; a firewall rule for port 8080; sleep and hibernate turned off while plugged in. No black window stays open. The log is `data\server.log`.

| To… | Double-click |
|---|---|
| Restart after copying new CodePrep files | `autostart\restart_server_windows.bat` |
| Stop it and turn off automatic start | `autostart\remove_autostart_windows.bat` |

Keep the CodePrep folder in a simple place such as `C:\CodePrep` (not in OneDrive). Student programs are run by the server, so with option 1 they run under the SYSTEM account; for high-stakes exams with many students, the Linux/Docker setup (which sandboxes student code) is the safer choice.

Recommended in addition: set **Restore on AC power loss = Power On** in the BIOS so the PC turns itself back on after a power cut, and give the PC a fixed IP address (DHCP reservation).

### Ubuntu Linux
Copy `codeprep.service` to `/etc/systemd/system/`, edit the folder path inside it, then run `sudo systemctl daemon-reload && sudo systemctl enable --now codeprep`. Check with `systemctl status codeprep`.

---

## 13. Large question banks (up to 1000+ questions)

Tested with **1000 questions** (about 860 MB of test data): the question bank page opens in about 0.2 s, the student practice list in under 0.01 s, opening a question in a few milliseconds, and the server uses about 120 MB of memory. Search, topic, level and status filters keep the practice and exam pages easy to use. Practice speed depends on how many students submit at the same moment (CPU cores), not on how many questions are stored.

Tips for a big bank: keep the database on an SSD; back up `data\codeprep.db` regularly (it grows to several hundred MB); use topic names consistently so filters stay useful; and use **Export JSON** for a full backup of questions (it is streamed, so it works for any size).

---

## 14. One address for college, a link for home

* **In college** students open the LAN address, for example `http://192.168.29.49:8080`. A `192.168…` address only works inside the college network, and only while the server computer is on.
* **From home**, double-click `autostart\start_home_access_windows.bat` on the server computer (internet needed; it installs Cloudflare's free `cloudflared` tool the first time). It creates a free **https://…trycloudflare.com** link and keeps it running. The link is shown automatically on the trainer **Dashboard**, on the **login page** and on **About & help**, so students always see the current link. Webcam proctoring works on this https link.
* To start home access automatically with the computer, run `autostart\install_home_access_autostart_windows.bat` once (as administrator). The link changes after every restart; the dashboard always shows the current one.
* For a permanent address that works even when your laptop is off, use a cloud server or a college sub-domain (section 9) and type that address in **Settings → Home access link**.

## 15. Credit points, rankings and student details

* **Credits:** Easy 10, Medium 20, Hard 30 per practice problem solved; +20% if solved on the first submission; −20% per hint opened on that problem (minimum 40%); up to 50 per exam in proportion to the score; −25 for an exam terminated for malpractice. Copying gives nothing because only the student's own accepted submissions count.
* **Readiness level:** Service-ready (15+ solved), Specialist-ready (30+ solved incl. 10 specialist/product level), Product-ready (50+ solved incl. 10 product level).
* **Students → Leaderboard:** rank, credits, solved counts (Easy/Medium/Hard), streak and readiness; filter by branch. Each student also sees her rank, credits and typical solve time on her dashboard.
* **Trainer → Rankings:** rank-wise complete details of every student — roll, name, branch, section, year, phone, email, credits, readiness, solved by level and package level, first-try solves, hint use, median solve time, acceptance %, streak, active days, exams attended, exam average, violations and malpractice terminations. Filter by branch / year / section / readiness, show the top N, sort any column, click a student for full history, and **Export CSV (Excel)** for shortlisting.
* **Time measures:** every practice question shows a stopwatch from the first time the student opened it and a target time (Easy 15, Medium 30, Hard 45 min); the solve time is recorded and used in rankings. Each test case still has its own time limit.

## 16. Question bank organisation

* Every question has a **topic**, a **sub-category** (for example *Arrays › Rearrangement*, *Strings › Advanced string algorithms*, *Basics & I/O › Loops*) and a **package level** (Service 3–4.5 LPA, Specialist/Digital 5–9 LPA, Product/Premium 10+ LPA). Practice, the question bank and the exam question picker can filter by all three; search also matches sub-categories.
* `uma_dump_pack.json` adds **202 questions** converted from the *Uma Overall Coding Dump Question Bank*: repeated entries were merged (for example the same task with for / while / do-while loops), and anything already in the bank was left out. Every question has hidden test cases; the advanced ones were cross-checked against a brute-force solution and include a large test that rejects slow solutions.

