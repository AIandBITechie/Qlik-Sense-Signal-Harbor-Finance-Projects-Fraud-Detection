"""Offline sample producer. Writes JSONL to stdout, never to a remote service."""
import argparse,json,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--delay',type=float,default=0);p.add_argument('--limit',type=int,default=186)
args=p.parse_args()
if args.delay<0 or args.limit<0:p.error('delay and limit must be non-negative')
rows=(Path(__file__).resolve().parents[1]/'data/raw/events.jsonl').read_text().splitlines()
for row in rows[:args.limit]:
    print(json.dumps(json.loads(row)),flush=True)
    if args.delay:time.sleep(args.delay)
