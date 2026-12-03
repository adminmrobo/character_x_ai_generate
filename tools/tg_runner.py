# -*- coding: utf-8 -*-
"""텔레그램으로 그림 만들기 — 내 컴퓨터에서 켜 두면, 휴대폰 텔레그램으로 run_all.py를 돌리고 결과 zip을 받는다.

준비(처음 한 번)
  1. 텔레그램에서 @BotFather → /newbot → 봇 토큰을 받는다.
  2. 만든 봇에게 아무 말이나 보낸 뒤, 이 파일을 한 번 실행하면 내 chat id가 화면에 나온다.
  3. 환경 변수 세 개를 넣는다(값은 채팅 · 파일 어디에도 붙여 넣지 않는다).
       OPENAI_API_KEY        (이미 넣어 둔 것)
       TELEGRAM_BOT_TOKEN    봇 토큰
       TELEGRAM_CHAT_ID      내 chat id (이 사람의 말만 듣는다)
  4. 이 파일을 run_all.py · gpt_images.py가 있는 폴더(생성편 폴더들이 있는 곳)에 두고 실행:
       python tg_runner.py

휴대폰에서 봇에게 보내는 말
  /help                 쓰는 법
  /status               찾은 꾸러미 폴더, 남은 장수, 지금까지 쓴 돈
  /dry                  남은 장수와 어림 비용만 계산(돈 안 씀)
  /run 10               예산 10달러로 모두 실행(진행 상황을 1분마다 알림)
  /stop                 실행 멈춤(다시 /run 하면 이어서)
  /zip                  각 폴더의 out을 zip으로 묶어 보내 줌
  (zip 파일 보내기)      꾸러미 zip을 보내면 이 폴더에 풀어 둠(텔레그램 봇이 받는 파일은 20MB까지)

API 키는 이 컴퓨터의 환경 변수에만 있고, 텔레그램으로 오가지 않는다. 표준 라이브러리만 쓴다(설치할 것 없음).
"""
import json, os, subprocess, sys, threading, time, urllib.parse, urllib.request, uuid, zipfile, glob, csv

HERE = os.path.dirname(os.path.abspath(__file__))
TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN", "")
CHAT = os.environ.get("TELEGRAM_CHAT_ID", "")
API = f"https://api.telegram.org/bot{TOKEN}/"
FILE_API = f"https://api.telegram.org/file/bot{TOKEN}/"
MAX_SEND = 45 * 1024 * 1024           # 봇이 보내는 파일 한도(50MB)보다 조금 작게
proc = None
log_tail = []


def call(method, data=None, files=None, timeout=60):
    if files:
        b = uuid.uuid4().hex; body = b""
        for k, v in (data or {}).items():
            body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode()
        for k, (name, blob) in files.items():
            body += f'--{b}\r\nContent-Disposition: form-data; name="{k}"; filename="{name}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode() + blob + b"\r\n"
        body += f"--{b}--\r\n".encode()
        req = urllib.request.Request(API + method, body, {"Content-Type": f"multipart/form-data; boundary={b}"})
    else:
        req = urllib.request.Request(API + method, urllib.parse.urlencode(data or {}).encode())
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def say(text):
    for i in range(0, len(text), 3800):
        try:
            call("sendMessage", {"chat_id": CHAT, "text": text[i:i + 3800]})
        except Exception as e:
            print("보내기 실패:", e)


def folders():
    ds = sorted(d for d in glob.glob(os.path.join(HERE, "*")) if os.path.isdir(d) and os.path.exists(os.path.join(d, "jobs.jsonl")))
    if os.path.exists(os.path.join(HERE, "jobs.jsonl")):
        ds = [HERE] + ds
    return ds


def spent(d):
    p = os.path.join(d, "log.csv"); s = 0.0
    if os.path.exists(p):
        for r in csv.reader(open(p, encoding="utf-8-sig")):
            try: s += float(r[7])
            except (ValueError, IndexError): pass
    return s


def status():
    lines, tot = [], 0.0
    for d in folders():
        jobs = sum(1 for _ in open(os.path.join(d, "jobs.jsonl"), encoding="utf-8") if _.strip())
        done = len(glob.glob(os.path.join(d, "out", "*.webp"))); sp = spent(d); tot += sp
        lines.append(f"· {os.path.basename(d)}: {done}/{jobs}장 · ${sp:.2f}")
    run = "실행 중" if proc and proc.poll() is None else "쉬는 중"
    return f"[{run}] 꾸러미 {len(lines)}개 · 쓴 돈 약 ${tot:.2f}\n" + ("\n".join(lines) or "꾸러미 폴더가 없습니다. 꾸러미 zip을 보내 주세요.")


def run(args):
    global proc, log_tail
    if proc and proc.poll() is None:
        say("이미 실행 중입니다. /stop 으로 멈춘 뒤 다시 실행하세요."); return
    if not os.environ.get("OPENAI_API_KEY") and "--dry-run" not in args:
        say("이 컴퓨터에 OPENAI_API_KEY 환경 변수가 없습니다."); return
    log_tail = []
    proc = subprocess.Popen([sys.executable, "-u", os.path.join(HERE, "run_all.py")] + args, cwd=HERE,
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")

    def reader():
        for ln in proc.stdout:
            print(ln, end=""); log_tail.append(ln.rstrip()); del log_tail[:-15]
    threading.Thread(target=reader, daemon=True).start()

    def watcher():
        last = time.time()
        while proc.poll() is None:
            time.sleep(5)
            if time.time() - last > 60:
                say(status() + "\n— 최근 —\n" + "\n".join(log_tail[-5:])); last = time.time()
        say("끝났습니다.\n" + status() + "\n— 마지막 —\n" + "\n".join(log_tail[-8:]) + "\n/zip 으로 결과를 받으세요.")
    threading.Thread(target=watcher, daemon=True).start()
    say("시작했습니다: run_all.py " + " ".join(args))


def send_zips():
    for d in folders():
        outs = sorted(glob.glob(os.path.join(d, "out", "*.webp")))
        if not outs:
            continue
        part, size, n = [], 0, 1
        def flush(part, n):
            p = os.path.join(d, f"out_{n}.zip")
            with zipfile.ZipFile(p, "w", zipfile.ZIP_STORED) as z:
                for f in part: z.write(f, os.path.basename(f))
            call("sendDocument", {"chat_id": CHAT, "caption": f"{os.path.basename(d)} · {len(part)}장"},
                 {"document": (f"{os.path.basename(d)}_out_{n}.zip", open(p, "rb").read())}, timeout=600)
        for f in outs:
            s = os.path.getsize(f)
            if part and size + s > MAX_SEND:
                flush(part, n); part, size, n = [], 0, n + 1
            part.append(f); size += s
        if part:
            flush(part, n)
    say("zip 보내기를 마쳤습니다.")


def take_zip(doc):
    if doc.get("file_size", 0) > 20 * 1024 * 1024:
        say("텔레그램 봇은 20MB가 넘는 파일을 받을 수 없습니다. 꾸러미를 컴퓨터에 직접 풀어 주세요."); return
    fp = call("getFile", {"file_id": doc["file_id"]})["result"]["file_path"]
    blob = urllib.request.urlopen(FILE_API + fp, timeout=300).read()
    name = os.path.splitext(doc.get("file_name") or "pack.zip")[0]
    dest = os.path.join(HERE, name); os.makedirs(dest, exist_ok=True)
    zp = os.path.join(dest, "_pack.zip"); open(zp, "wb").write(blob)
    with zipfile.ZipFile(zp) as z:
        for m in z.namelist():                                       # 폴더 밖으로 나가는 이름은 건너뜀
            if m.startswith(("/", "\\")) or ".." in m.replace("\\", "/").split("/"):
                continue
            z.extract(m, dest)
    os.remove(zp)
    inner = [d for d in glob.glob(os.path.join(dest, "*")) if os.path.isdir(d) and os.path.exists(os.path.join(d, "jobs.jsonl"))]
    say(f"풀었습니다: {name}" + (f" (안쪽 폴더 {len(inner)}개)" if inner else "") + "\n" + status())


HELP = __doc__.split("휴대폰에서 봇에게 보내는 말")[1].split("API 키는")[0].strip()


def main():
    if not TOKEN:
        print("TELEGRAM_BOT_TOKEN 환경 변수를 먼저 넣어 주세요."); return
    off = 0
    if not CHAT:
        print("TELEGRAM_CHAT_ID가 없습니다. 봇에게 아무 말이나 보낸 뒤 기다리면 chat id를 보여 줍니다.")
    print("텔레그램 봇 대기 중… (끝내려면 Ctrl+C)")
    while True:
        try:
            r = call("getUpdates", {"offset": off, "timeout": 50}, timeout=70)
        except Exception as e:
            print("연결 오류, 10초 뒤 다시:", e); time.sleep(10); continue
        for u in r.get("result", []):
            off = u["update_id"] + 1
            m = u.get("message") or {}
            cid = str((m.get("chat") or {}).get("id", ""))
            if not CHAT:
                print("이 사람의 chat id:", cid, "→ TELEGRAM_CHAT_ID에 넣고 다시 실행하세요."); continue
            if cid != CHAT:
                continue                                             # 다른 사람의 말은 무시
            t = (m.get("text") or "").strip()
            try:
                if m.get("document"):
                    take_zip(m["document"])
                elif t.startswith("/status"):
                    say(status())
                elif t.startswith("/dry"):
                    run(["--dry-run"])
                elif t.startswith("/run"):
                    parts = t.split()
                    budget = parts[1] if len(parts) > 1 else "5"
                    float(budget); run(["--budget", budget])
                elif t.startswith("/stop"):
                    if proc and proc.poll() is None:
                        proc.terminate(); say("멈췄습니다. /run 으로 이어서 할 수 있습니다.")
                    else:
                        say("실행 중인 작업이 없습니다.")
                elif t.startswith("/zip"):
                    send_zips()
                else:
                    say(HELP)
            except Exception as e:
                say(f"오류: {e}")


if __name__ == "__main__":
    main()
