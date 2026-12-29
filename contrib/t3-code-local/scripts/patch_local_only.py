"""Fail-closed patches for the pinned 0.1.18 Electron bundle."""
import json
import re

NAME = 'T3 Code Local Only'
BUNDLE_ID = 'io.github.osmawx.t3code.localonly'
REPO = 'osmawx/t3code-local-only'
MAIN = 'main.cjs'
POLICY = 'ManagedPolicy-CmejESNf.mjs'
SERVER = 'server.mjs'
CLIENT = 'main-Bg2NIYRp.js'
CONNECTIONS = 'ConnectionsSettings-BpPClUii.js'
GENERAL = 'SettingsPanels-uGbboyGu.js'
LABS = '_chat.settings.labs-DSF7ROB5.js'
SIDEBAR = 'T3ConnectSidebarSignIn-D7lePL1t.js'
CLOUD = 'hasCloudPublicConfig-Be6ZCwIJ.mjs'
FILES = {MAIN, POLICY, SERVER, CLIENT, CONNECTIONS, GENERAL, LABS, SIDEBAR, CLOUD, 'package.json'}

# Preserve stricter system policy and unrelated organizational settings. Even a
# local browser is not a supported client: only the desktop's bootstrap may pair.
POLICY_HELPER = '''function localOnlyPolicy(doc) {
  if (doc?.limits?.clients && !doc.limits.clients.includes('desktop')) {
    throw new Error('The system policy does not permit a desktop client');
  }
  return {...doc, schemaVersion:1, organization:doc?.organization??'Local Only',
    limits:{...doc?.limits,clients:['desktop'],connect:false,linkedEnvironments:false,previewTunnel:false},
    settings:{...doc?.settings,guestSharingEnabled:{value:false,locked:true}}};
}
'''


def patch_local_only(files, replace_once, version):
    def replace(file, old, new):
        try:
            files[file] = replace_once(files[file], old, new)
        except ValueError as error:
            raise ValueError(f'Local Only ({file}): {error}') from error

    replace(MAIN, "'.t3-local-preview'", "'.t3-local-only'")
    replace(MAIN, 'current: "t3code-local-preview",\n\t\tlegacy: "t3code-local-preview"',
            'current: "t3code-local-only",\n\t\tlegacy: "t3code-local-only"')
    replace(MAIN, 'displayName: "T3 Code Local Preview"', f'displayName: {json.dumps(NAME)}')
    replace(MAIN, 'cached(readManagedPolicy(platform).pipe(provideContext$2(yield* context())))',
            'cached(readManagedPolicy(platform).pipe(provideContext$2(yield* context()),'
            'map$4(found=>({source:found?.source??"bundled local-only policy",document:localOnlyPolicy(found?.document)}))))')
    files[MAIN] += '\n' + POLICY_HELPER
    for name in ('setConnectionCatalog', 'discoverSshHosts', 'resolveSshHost', 'ensureSshEnvironment',
                 'disconnectSshEnvironment', 'releaseSshTunnelClaim', 'fetchSshEnvironmentDescriptor',
                 'bootstrapSshBearerSession', 'fetchSshSessionState', 'resolveSshPasswordPrompt',
                 'setServerExposureMode', 'setTailscaleServeEnabled', 'getAdvertisedEndpoints',
                 'probeRemoteEditors'):
        replace(MAIN, f'yield* ipc.handle({name});', '')
    replace(POLICY, 'let n=t===void 0?void 0:withRetiredSettings(t);',
            'let n=localOnlyPolicy(t===void 0?void 0:withRetiredSettings(t));')
    files[POLICY] += '\n' + POLICY_HELPER
    # Independently pin the listen address even when running the packaged CLI with --host.
    replace(SERVER, 'yield*gse(n,{host:r,port:e.port});', 'yield*gse(n,{host:`127.0.0.1`,port:e.port});')
    replace(SERVER, 'm=e.tailscaleServeEnabled?el(', 'm=false?el(')
    replace(SERVER, '...e.tailscaleServeEnabled?[Gs(o)]:[]', '...[]')
    # Omit guest, linked-thread, device proxy routes and peer/handoff startup tasks.
    replace(SERVER, 'JA,qA,$A,ej,qve,eye,p0e,O0e,v0e,oj,que,qfe,Rfe)', 'JA,qA,$A,ej,O0e,oj,que,qfe,Rfe)')
    replace(SERVER, 'JA,qA,$A,ej,O0e,oj,que,qfe,Rfe)',
            'JA,qA,$A,ej,O0e,oj,que,qfe,Rfe,'
            'R2(`*`,`${ZD}/*`,b4({status:404})),R2(`*`,`/api/devices/*`,b4({status:404})),'
            'R2(`*`,`/api/preview/tunnel`,b4({status:404})))')
    replace(SERVER, ',el(RemoteDelegation.pipe(Y(e=>e.start()))),el(ThreadHandoff.pipe(Y(e=>e.start_())))', '')
    replace(SERVER, 'o.subject===`desktop-bootstrap`&&delete toIncomingMessage(t).headers',
            'if(o.subject!==`desktop-bootstrap`)return b4({status:403});delete toIncomingMessage(t).headers')
    # Deny these tags before invocation, including for the local owner session.
    replace(SERVER, 'let a=requiredScopesForRpcCall(r._tag,i).find(t=>!e.includes(t));',
            'let a=LOCAL_ONLY_DENIED.has(r._tag)?wm:requiredScopesForRpcCall(r._tag,i).find(t=>!e.includes(t));')
    keys = sorted(set(re.findall(r'\[Q\.(guestShare\w+|peerLinks\w+|threadHandoff\w+|device\w+|subscribeDeviceState|serverUpdateServer\w*)\]', files[SERVER])))
    if not {'guestShareCreate', 'peerLinksLink', 'deviceOpen', 'threadHandoffStart'} <= set(keys):
        raise ValueError('Missing required restricted RPC tags')
    # Defer construction until first invocation; the pinned bundle initializes Q elsewhere.
    replace(SERVER, 'LOCAL_ONLY_DENIED.has(r._tag)', 'localOnlyDenied(r._tag)')
    files[SERVER] += '\nlet localOnlyTags;function localOnlyDenied(tag){return (localOnlyTags??=new Set([' + ','.join('Q.'+key for key in keys) + '])).has(tag);}\n'
    # Do not contact the built-in Connect endpoints even if env vars are set.
    replace(CLOUD, 'r as i,', 'localOnlyConnect as i,')
    files[CLOUD] += '\nconst localOnlyConnect=false;\n'
    replace(CLIENT, '`/settings/browser`,`/settings/devices`,`/settings/scheduled-tasks`',
            '`/settings/browser`,`/settings/scheduled-tasks`')
    replace(CLIENT, '`/settings/connections`,`/settings/access`,`/settings/secrets`',
            '`/settings/connections`,`/settings/secrets`')
    replace(CLIENT, 'ApproveAgentRoute:k9e,ConnectRoute:O9e,ConnectAgentRoute:D9e,GuestRoute:E9e,PairRoute:T9e,', '')
    replace(CLIENT, 'ChatSettingsAccessRoute:uSe,', '')
    replace(CLIENT, 'ChatSettingsDevicesRoute:rSe,', '')
    replace(CLIENT, 'ChatLinkedViaEnvironmentIdLinkedEnvironmentIdLinkedThreadIdRoute:mSe', '')
    replace(LABS, 'v=s()?(0,K.jsx)(le,{}):(0,K.jsx)($,{})', 'v=null')
    replace(CONNECTIONS, 'export{z_ as t}', '''function localOnlyConnections(){return (0,Q.jsxs)('section',{
      className:'p-6',children:[(0,Q.jsx)('h2',{className:'text-lg font-medium',children:'Local environment'}),
      (0,Q.jsx)('p',{className:'text-muted-foreground',children:'This edition runs agents on this computer only.'})]})}
export{localOnlyConnections as t}''')
    replace(GENERAL, 'children:[d,y,O,k]', 'children:[d,y,O]')
    for identifier in ('host-request-notifications', 'guest-links', 'linked-environments', 'remote-environments'):
        matches = re.findall(r'\{id:`' + identifier + r'`,[^{}]*?\},', files[CLIENT])
        if len(matches) != 1:
            raise ValueError(f'Unexpected settings search entry: {identifier}')
        replace(CLIENT, matches[0], '')
    files[SIDEBAR] = 'export function T3ConnectSidebarAvatar(){return null} export function T3ConnectSidebarSignIn(){return null}\n'
    package = json.loads(files['package.json'])
    package.update(version=version, buildVersion=version)
    files['package.json'] = json.dumps(package)
    files[MAIN] += ("\nrequire(require('node:path').join(process.resourcesPath,'fork-updates.cjs'))"
                    f".start({json.dumps(version)},require('electron'));\n")
    return files
