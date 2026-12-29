"""Check the pinned build, including policy and isolated updater identity."""
import json
import os
from pathlib import Path
import plistlib
import struct
import subprocess
import unittest

from patch_local_only import BUNDLE_ID, FILES, MAIN, POLICY, SERVER


@unittest.skipUnless(os.getenv('T3_LOCAL_ONLY_APP'), 'requires assembled Local Only app')
class LocalOnlyTest(unittest.TestCase):
    def test_bundled_policy_and_entrypoints(self):
        contents = Path(os.environ['T3_LOCAL_ONLY_APP']) / 'Contents'
        info = plistlib.loads((contents / 'Info.plist').read_bytes())
        self.assertEqual(info['CFBundleIdentifier'], BUNDLE_ID)
        resources = contents / 'Resources'
        with (resources / 'app.asar').open('rb') as src:
            _, size, _, length = struct.unpack('<4I', src.read(16))
            def find(tree):
                for name, entry in tree['files'].items():
                    if 'files' in entry:
                        yield from find(entry)
                    elif name in FILES and 'offset' in entry:
                        src.seek(8 + size + int(entry['offset']))
                        yield name, src.read(entry['size']).decode()
            files = dict(find(json.loads(src.read(length))))
        for name in FILES - {'package.json'}:
            subprocess.run(['node', '--input-type=' + ('commonjs' if name.endswith('.cjs') else 'module'),
                            '--check'], input=files[name], text=True, check=True)
        self.assertIn("'.t3-local-only'", files[MAIN])
        self.assertNotIn('ipc.handle(ensureSshEnvironment)', files[MAIN])
        self.assertNotIn('ipc.handle(setTailscaleServeEnabled)', files[MAIN])
        self.assertIn('clients:[\'desktop\'],connect:false', files[POLICY])
        self.assertIn('yield*gse(n,{host:`127.0.0.1`', files[SERVER])
        self.assertIn('localOnlyDenied(r._tag)', files[SERVER])
        self.assertIn('[Q.terminalOpen]:', files[SERVER])
        self.assertFalse((resources / 'app-update.yml').exists())
