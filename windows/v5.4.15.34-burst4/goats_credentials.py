"""One Windows Credential Manager entry per Supabase project, local user only."""
import json
import sys

def vault(base, action, credentials=None):
    if sys.platform != 'win32':
        return None
    import win32cred as api
    target = 'GOATS-RT-Manager/' + base
    kind = api.CRED_TYPE_GENERIC
    if action == 'save':
        blob = json.dumps(credentials, ensure_ascii=False).encode('utf-16-le')
        api.CredWrite(dict(Type=kind, TargetName=target, CredentialBlob=blob,
                           Persist=api.CRED_PERSIST_LOCAL_MACHINE, UserName='GOATS'), 0)
        return
    try:
        if action == 'delete':
            api.CredDelete(target, kind, 0)
            return
        entry = api.CredRead(target, kind, 0)
        data = json.loads(entry['CredentialBlob'].decode('utf-16-le'))
        if all(isinstance(data[k], str) and data[k] for k in ('email','password')):
            return data
    except api.error as exc:
        if exc.winerror != 1168:
            raise
