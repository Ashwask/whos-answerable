import sys, time, subprocess
for u in sys.argv[1:]:
    r = subprocess.run(["curl","-s","-o","/dev/null","-w","%{http_code} %{url_effective} %{size_download}","-L","--max-time","15","-A","whos-answerable-civic/0.1 (transparency research)",u],capture_output=True,text=True)
    print(u, "->", r.stdout, "exit", r.returncode); time.sleep(1)
