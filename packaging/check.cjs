const {readFileSync, statSync} = require('node:fs');
for (const [f, magic] of [['native/skydive','cafebabe'],['native/skydive.exe','4d5a']]) {
  if (!readFileSync(f).toString('hex',0,4).startsWith(magic) ||
      (f.endsWith('skydive') && !(statSync(f).mode & 0o111))) {
    throw Error('Expected both executable release binaries in native/');
  }
}
