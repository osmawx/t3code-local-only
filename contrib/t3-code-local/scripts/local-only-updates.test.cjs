const {test} = require('node:test');
const assert = require('node:assert/strict');
const {availableRelease, checkRelease} = require('./local-only-updates.cjs');

const repo = 'osmawx/t3code-local-only';
const name = 'T3-Code-Local-Only-0.1.1-arm64.dmg';
const asset = {state:'uploaded', name, digest:`sha256:${'a'.repeat(64)}`,
  browser_download_url:`https://github.com/${repo}/releases/download/v0.1.1/${name}`};
const release = {tag_name:'v0.1.1', draft:false, prerelease:false, assets:[asset]};

test('offers only newer stable releases of the separate edition with a digest', async () => {
  const picked = await checkRelease('0.1.0', async (url, options) => {
    assert.equal(url, `https://api.github.com/repos/${repo}/releases/latest`);
    assert.equal(options.redirect, 'error');
    return {ok:true, json:async()=>release};
  });
  assert.equal(picked.sha256, 'a'.repeat(64));
  assert.equal(picked.download, asset.browser_download_url);
  for (const replacement of [{digest:undefined}, {browser_download_url:asset.browser_download_url.replace(repo,'osmawx/t3code')}, {name:'T3-Code-Local-0.1.1-arm64.dmg'}]) {
    assert.equal(availableRelease({...release, assets:[{...asset,...replacement}]}, '0.1.0'), undefined);
  }
  assert.equal(availableRelease(release, '0.1.1'), undefined);
  assert.equal(availableRelease({...release, prerelease:true}, '0.1.0'), undefined);
});
