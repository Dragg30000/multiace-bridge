"""Comme run_all.py, mais 3 suites en même temps (environ 20 min au lieu de 45). Usage : python run_all_par.py"""
import os, sys, subprocess, concurrent.futures as cf
here=os.path.dirname(os.path.abspath(__file__))
src=open(os.path.join(here,"run_all.py"),encoding="utf-8").read()
ns={"__file__":os.path.join(here,"run_all.py")}
exec(src.split("bad = []")[0], ns)
tests=ns["tests"]
env=dict(os.environ, PYTHONPATH=os.path.dirname(here))
def run(t):
    r=subprocess.run([sys.executable,os.path.join(here,t+".py")],cwd=here,capture_output=True,text=True,env=env,timeout=1700)
    ok=r.returncode==0 and "FAIL" not in r.stdout
    return t,ok,r.stdout[-800:]+r.stderr[-800:]
bad=[]
with cf.ThreadPoolExecutor(3) as ex:
    for t,ok,out in ex.map(run,tests):
        print(("OK   " if ok else "ECHEC"),t,flush=True)
        if not ok: bad.append(t)
print("TOTAL",len(tests),"ECHECS",bad)
