#!/usr/bin/env node
import readline from 'node:readline';
import { run } from './main.mjs';

// A question is asked only when a person is at the keyboard. Anything but a clear yes is a no.
const person = Boolean(process.stdin.isTTY && process.stdout.isTTY);
const ask = (question) => new Promise((resolve) => {
  const rl = readline.createInterface({ input: process.stdin, output: process.stdout });
  let said = '';
  rl.question(`${question} `, (line) => { said = line.trim(); rl.close(); });
  rl.on('close', () => resolve(said));
});

process.exitCode = await run(process.argv.slice(2), { ask: person ? ask : null });
