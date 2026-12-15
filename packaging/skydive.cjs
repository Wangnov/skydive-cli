#!/usr/bin/env node
const {spawnSync} = require('node:child_process');
const path = require('node:path');
const child = spawnSync('/usr/bin/xcrun', ['swift', path.join(__dirname, '..', 'skydive.swift'), ...process.argv.slice(2)], {stdio: 'inherit'});
if (child.error) console.error(child.error.message);
process.exitCode = child.status ?? 1;
