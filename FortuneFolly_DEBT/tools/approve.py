# Records a human approval, not a security boundary. Invoke only after explicit owner approval.
import argparse,datetime
from common import ROOT,local,load,dump,sha
p=argparse.ArgumentParser();p.add_argument('gate');p.add_argument('--by',required=True);p.add_argument('--note',required=True);p.add_argument('--files',nargs='+',required=True);p.add_argument('--confirm-owner-approved',action='store_true');a=p.parse_args()
if not a.confirm_owner_approved: p.error('Explicit owner approval is required.')
if a.gate not in [f'G{i:02}' for i in range(15)]:p.error('Unknown gate')
reg=ROOT/'locks/approvals.json';v=load(reg);v['gates'][a.gate]={'approved_by':a.by,'note':a.note,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':{str(local(x).relative_to(ROOT)).replace('\\','/'):sha(local(x)) for x in a.files}};dump(reg,v)
