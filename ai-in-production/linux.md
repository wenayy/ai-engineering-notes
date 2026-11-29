# 🐧 Linux & the command line: remembering notes

> The course uses the command line everywhere (Docker, AWS CLI, Terraform, uv, git), but its own guide (`guides/02_command_line.ipynb`) only links to ChatGPT briefings. So this page is **general Linux knowledge**, focused on the commands this course uses. Every command was run and checked in a Linux shell. macOS (zsh + BSD tools) differences are in section 9. Memory tricks are *(mine)*.

## Words decoded
| Word | English root → picture | Meaning |
|---|---|---|
| **Kernel** | the seed inside a nut | the core of the OS that talks to the hardware |
| **Shell** | the shell around the nut | the program that reads your commands (bash, zsh) and asks the kernel |
| **Terminal** | "terminus" = the end point | the window where you type into the shell |
| **Directory** | a list that directs you | a folder |
| **Path** | a footpath to a place | `/home/vinay/proj/app.py` |
| **Root** (`/`) | the root of a tree | the top folder; also the admin user `root` |
| **sudo** | "**s**uper**u**ser **do**" | run one command as admin |
| **Process** | a process in a factory | a running program with an ID (**PID**) |
| **Pipe** (`\|`) | a water pipe | output of one command flows into the next |
| **stdin / stdout / stderr** | standard in, out, error | streams 0, 1, 2 |
| **Environment variable** | the environment around the program | a named setting (`$AWS_REGION`) |
| **Exit code** | the exit door number | 0 = success, else failure |
| **Daemon** | a helpful background spirit | a background service (`dockerd`, `sshd`) |

## 1 · Moving around — mnemonic **P-L-C**: Print, List, Change
```bash
pwd                # where am I?
ls -la             # list all files, long format (dot-files like .env too)
cd backend         # go into backend/
cd ..              # one level up
cd ~               # home folder
cd -               # back to the previous folder
```
`.` = this folder, `..` = parent; `./deploy.sh` = "the `deploy.sh` here". Tab completes, ↑ history, Ctrl+R search, Ctrl+C stop.

## 2 · Files and folders
```bash
mkdir -p twin/backend      # -p: make parents too, no error if it exists
touch notes.txt            # empty file
cp app.log backup.log      # copy
mv backup.log old.log      # move OR rename
rm old.log                 # remove (no Trash!)
rm -r folder/              # remove folder and contents ⚠️
ln -s app.log link.log     # symbolic link (shortcut)
```

## 3 · Reading and searching
```bash
cat .env ; head -n 5 app.log ; tail -n 20 app.log
tail -f app.log            # follow new lines (like aws logs tail --follow)
less big.log               # scroll; q quits, /word searches
grep ERROR app.log ; grep -c ERROR app.log ; grep -rn "CORS" backend/
find . -name "*.tf" ; wc -l app.log
```

## 4 · Pipes and redirection ⭐ — `>` overwrite (one arrow, fresh page), `>>` append
```bash
echo hi > out.txt
echo again >> out.txt
grep ERROR app.log | wc -l
sort app.log | uniq -c | sort -rn | head
some_cmd 2> /dev/null      # throw away errors (stream 2)
some_cmd > all.txt 2>&1    # output and errors together
```

## 5 · Permissions ⭐ — "4-2-1, Read Write Run"
`-rw-r--r--` = type + owner / group / others; r = 4, w = 2, x = 1.

| Number | Letters | Use |
|---|---|---|
| `755` | `rwxr-xr-x` | scripts, folders |
| `644` | `rw-r--r--` | normal files |
| `600` | `rw-------` | private keys, `.env` |

```bash
chmod +x scripts/deploy.sh     # fixes "Permission denied" (Week 2)
chmod 600 ~/.ssh/id_ed25519
sudo command
```

## 6 · Environment variables
```bash
export AWS_REGION=us-east-1
echo $AWS_REGION ; env | grep AWS
export $(cat .env | grep -v '^#' | xargs)          # Weeks 1 & 3
export TF_VAR_project_id="cyber-analyzer-123456"   # Week 3
echo $PATH ; which python3
```
`export` lasts only in that terminal; permanent ones go in `~/.zshrc` (Mac) / `~/.bashrc` (Linux). "command not found" = not installed or not on `$PATH`.

## 7 · Processes and ports
```bash
ps aux | grep uvicorn
kill 12345        # polite stop (TERM)
kill -9 12345     # force (KILL)
lsof -i :8000     # who uses port 8000? (Week 3 troubleshooting)
command &          # run in the background
jobs ; fg          # list jobs; bring one back
top                # live CPU/memory (q quits)
```
The Cyber analyzer's Semgrep was killed with SIGKILL (-9) when out of memory.

## 8 · Exit codes and chaining — `&&` "and then", `||` "or else"
```bash
echo $?
cd backend && uv run server.py
cmd || echo "it failed"
set -e        # scripts stop at the first error (the course's deploy.sh uses it)
```

## 9 · Disk, network, macOS
```bash
df -h ; du -sh *
curl -X POST $URL -H "Content-Type: application/json" -d '{"text": "hi"}'
ssh user@host
```
| Linux (GNU) | macOS (BSD / zsh) |
|---|---|
| bash, `~/.bashrc` | zsh, `~/.zshrc` |
| `stat -c '%a' f` | `stat -f '%Lp' f` |
| `sed -i 's/a/b/' f` | `sed -i '' 's/a/b/' f` |
| `apt install pkg` | `brew install pkg` |
| `date -d '7 days ago'` | `date -v-7d` |

Lambda, Docker images and CI runners are Linux → build with `--platform linux/amd64` on Apple silicon.

## 10 · Course commands decoded
| Command | Pieces |
|---|---|
| `export $(cat .env \| xargs)` | print .env → lines become arguments → export each `KEY=VALUE` |
| `aws ecr get-login-password \| docker login --password-stdin ...` | password piped into stdin, never shown |
| `chmod +x scripts/deploy.sh && ./scripts/deploy.sh dev` | make runnable, run with `$1 = dev` |
| `aws s3 rm s3://bucket --recursive` | empty a bucket (like `rm -r`) |
| `lsof -i :8000` | find what blocks port 8000 |
| `curl -LsSf https://astral.sh/uv/install.sh \| sh` | download a script and run it (trusted sources only) |

## ✅ Recall check
1. Shell vs terminal? 2. `chmod 755`: what can others do? 3. `>` vs `>>`? 4. Exported variable gone in a new terminal — why? 5. Who blocks port 8000? 6. `2> /dev/null`? 7. Why `--platform linux/amd64` on a Mac?

<details><summary>Answers</summary>

1. Shell runs commands; terminal is the window. 2. Read + execute. 3. Overwrite vs append. 4. `export` lasts per shell; use `~/.zshrc`. 5. `lsof -i :8000`. 6. Hides errors. 7. Servers are Linux x86_64; Apple silicon is arm64.
</details>
