import json,hashlib,subprocess

class LiveReadOnlyMCPClient:
 def __init__(s,c,r=True):s.c,s.ro,s.p=c,r,None
 def _rpc(s,m):raise NotImplementedError
