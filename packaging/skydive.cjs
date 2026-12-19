#!/usr/bin/env node
const {spawnSync} = require('node:child_process');
const path = require('node:path');
const win = process.platform === 'win32';
if (!(win && process.arch === 'x64' && !process.env.PROCESSOR_ARCHITEW6432?.includes('ARM') ||
      process.platform === 'darwin' && ['arm64','x64'].includes(process.arch))) {
  console.error('Skydive CLI requires macOS or Windows x64.');
  process.exit(1);
}
const exe = path.join(__dirname, '..', 'native', win ? 'skydive.exe' : 'skydive');
const child = spawnSync(exe, process.argv.slice(2), {stdio: 'inherit'});
if (child.error) console.error(child.error.message);
process.exitCode = child.status ?? 1;
