"""기존 이미지와 최소 런타임 설정으로 근거 경계를 검증한다."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

CLONE = Path('/home/ubuntu/welfare_helper-rag-rerank-compare')
ROOT = CLONE / '.local/co-op/checks-runtime/rag-r1-20261118/g-20-8-budget-20261124'
INPUT = Path('/home/ubuntu/welfare_helper/.local/co-op/checks-runtime/rag-r1-20261118/candidate-20261120/input.json.gz')
IMAGE = 'sha256:31b1f5245278ab1e4ff0930f82a50af572c927c4b72ecedc1b39dafdc421323c'
ALLOWED = {'DATABASE_URL','DATABASE_PASSWORD','DATABASE_MODE','DB_HOST','DB_PORT','DB_NAME','DB_USER','DB_PASSWORD','OLLAMA_BASE_URL','OLLAMA_LLM','OLLAMA_EMBED','OLLAMA_TIMEOUT','EMBED_DIM','EMBED_CPU_ONLY','LLM_NUM_CTX','LLM_TEMPERATURE','LLM_NUM_PREDICT','LLM_NUM_THREAD','RETRIEVE_TOP_N','DENSE_TOP_K','KEYWORD_TOP_K','CORE_EVIDENCE_K','MIN_DENSE_SIM','RERANK_MODEL','RERANK_REVISION','RERANK_CACHE_DIR','RERANK_MAX_LENGTH','RERANK_THREADS','MIN_RERANK_SCORE','DOCUMENTS_ENABLED','REFERRAL_RECORDS_ENABLED'}
mode = sys.argv[1]
if mode not in ('preflight', 'run'): raise SystemExit('invalid_mode')
def git(*args):
    return subprocess.check_output(['git', '-C', str(CLONE), *args], text=True).strip()
identity = {'root': git('rev-parse', '--show-toplevel'), 'git_dir': git('rev-parse', '--git-dir'), 'branch': git('branch', '--show-current'), 'head': git('rev-parse', 'HEAD')}
if identity != {'root': str(CLONE), 'git_dir': '.git', 'branch': 'codex/rag-rerank-compare', 'head': '4add72a15fced70d66e8e77b789741d0c8459d89'}: raise SystemExit('clone_identity_changed')
if mode == 'preflight':
    with (ROOT / 'clone-preflight.json').open('x', encoding='utf-8') as f:
        json.dump(identity, f); f.flush(); os.fsync(f.fileno())
if hashlib.sha256(INPUT.read_bytes()).hexdigest() != '133ebd940f6b9294cd28090f0e33c90d9ea2eec28031476a685d2ccff7368394': raise SystemExit('input_changed')
info = json.loads(subprocess.check_output(['docker', 'inspect', 'welfare-backend']))[0]
if info['Image'] != IMAGE: raise SystemExit('backend_image_changed')
cache = [item['Source'] for item in info['Mounts'] if item['Destination'] == '/app/.reranker_cache']
if len(cache) != 1: raise SystemExit('cache_mount_missing')
raw = dict(entry.split('=', 1) for entry in info['Config']['Env'] if '=' in entry)
env = {'PATH': os.environ.get('PATH', '/usr/bin:/bin')}
env.update({key: value for key, value in raw.items() if key in ALLOWED})
if mode == 'preflight': env['G_PREFLIGHT_ONLY'] = '1'
env.update(CORE_EVIDENCE_K='8', RETRIEVE_TOP_N='20', LLM_NUM_CTX='30000', LLM_NUM_PREDICT='10000')
env.update(PYTHONPATH='/work', PYTHONDONTWRITEBYTECODE='1', HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HOME='/tmp')
original=(CLONE / 'BackEnd/core/settings.py').read_text(encoding='utf8')
overlay=(ROOT / 'settings_overlay.py').read_text(encoding='utf8')
if original.count('core_evidence_k: int = Field(default=6, ge=1, le=6)') != 1 or overlay != original.replace('core_evidence_k: int = Field(default=6, ge=1, le=6)','core_evidence_k: int = Field(default=6, ge=1, le=8)'): raise SystemExit('settings_overlay_mismatch')
if mode == 'run':
    if any(not (ROOT / variant / 'preflight.json').is_file() for variant in ('G01','G02','G03','G04','G05','G06','G07')): raise SystemExit('preflight_missing')
    with (ROOT / 'coordinator-started.marker').open('x', encoding='utf-8') as marker:
        marker.write('single grounding boundary run'); marker.flush(); os.fsync(marker.fileno())
for variant in ('G01','G02','G03','G04','G05','G06','G07'):
    target = ROOT / variant
    if mode == 'run' and ((target / 'started.json').exists() or any(target.glob('*-started.json'))):
        raise SystemExit('already_started')
    args = ['docker', 'run', '--rm', '--pull=never', '--read-only', '--network', 'container:welfare-backend',
        '--user', f'{os.getuid()}:{os.getgid()}', '--tmpfs', '/tmp:rw,nosuid,size=256m', '--workdir', '/work',
        '--mount', f'type=bind,src={CLONE},dst=/work,readonly',
        '--mount', f'type=bind,src={ROOT / "settings_overlay.py"},dst=/work/BackEnd/core/settings.py,readonly',
        '--mount', f'type=bind,src={target},dst=/results',
        '--mount', f'type=bind,src={INPUT},dst=/input/input.json.gz,readonly',
        '--mount', 'type=bind,src=/home/ubuntu/welfare_helper-rag-rerank-compare/.local/co-op/checks-runtime/rag-r1-20261118/grounding-boundary-20261122/requests.json,dst=/input/requests.json,readonly',
        '--mount', f'type=bind,src={cache[0]},dst=/app/.reranker_cache,readonly']
    for key in sorted(set(env) - {'PATH'}): args.extend(['--env', key])
    args += [IMAGE, 'python', '-u', '/work/.local/co-op/checks-runtime/rag-r1-20261118/g-20-8-budget-20261124/runner.py', variant]
    with (ROOT / (mode + '-' + variant + '.log')).open('x', encoding='utf-8') as log:
        completed = subprocess.run(args, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=log)
    if completed.returncode != 0 or mode == 'run' and not (target / 'completed.json').is_file():
        with (ROOT / (mode + '-failed.json')).open('x', encoding='utf-8') as f:
            json.dump({'variant': variant, 'exit_code': completed.returncode}, f); f.flush(); os.fsync(f.fileno())
        sys.exit(1)
with (ROOT / (mode + '-completed.json')).open('x', encoding='utf-8') as f:
    json.dump({'variants': ['G01','G02','G03','G04','G05','G06','G07']}, f); f.flush(); os.fsync(f.fileno())
