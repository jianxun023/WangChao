"""Run ten preregistered candidates in isolated directories, two at a time."""
from pathlib import Path
import os,subprocess,sys

ROOT=Path(__file__).resolve().parents[1]
environment=dict(os.environ,PYTHONPATH=str(ROOT/'src'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='2')
for seed in range(101,106):
    jobs=[]
    for index,arm in enumerate(('boundary','inverse')):
        run_id=f'E041-20261201-{index*5+seed-100:03d}'
        command=[sys.executable,str(ROOT/'scripts/run_inverse_training.py'),'--run-id',run_id,'--arm',arm,'--seed',str(seed)]
        print('START',run_id,arm,seed,flush=True)
        jobs.append((run_id,subprocess.Popen(command,cwd=ROOT,env=environment)))
    codes=[(name,p.wait()) for name,p in jobs]
    print('FINISHED',codes,flush=True)
    if any(code for _,code in codes):raise SystemExit('A candidate failed; preserve it and stop the remaining batch.')
