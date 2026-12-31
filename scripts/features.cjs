const fs = require('node:fs');
const assert = require('node:assert/strict');

function read(path) {
  return fs.readFileSync(path, 'utf8').replaceAll('\r\n', '\n');
}

function section(path, text, title) {
  const value = text.split(/^## /m).slice(1)
    .find(part => part.startsWith(title + '\n'))
    ?.slice(title.length).replace(/<!--[\s\S]*?-->/g, '').trim();
  assert(value && !/^TBD\b/i.test(value), path + ' — заполните ' + title);
  return value;
}

const lines = ['# Возможности проекта', '', 'Собрано из OpenSpec командой `npm run features`.'];
const specs = Array.from(fs.globSync('openspec/specs/**/spec.md')).sort();
assert(specs.length, 'Нет спецификаций');
for (const file of specs) {
  const path = file.replaceAll('\\', '/');
  const spec = read(path);
  const name = path.slice('openspec/specs/'.length, -'/spec.md'.length);
  lines.push('', '## [' + name + '](' + path + ')', '', section(path, spec, 'Purpose'), '');
  for (const [, title] of spec.matchAll(/^### Requirement: (.+)$/gm)) {
    lines.push('- ' + title);
  }
}

lines.push('', '## История изменений');
for (const dir of Array.from(fs.globSync('openspec/changes/archive/*')).sort().reverse()) {
  if (!fs.statSync(dir).isDirectory()) continue;
  const path = dir.replaceAll('\\', '/') + '/proposal.md';
  lines.push('', '### [' + dir.split(/[\\/]/).pop() + '](' + path + ')', '',
    section(path, read(path), 'What Changes'));
}

const output = lines.join('\n') + '\n';
if (process.argv.includes('--check')) {
  if (read('FEATURES.md') !== output) {
    console.error('FEATURES.md устарел. Выполните npm run features');
    process.exitCode = 1;
  }
} else {
  fs.writeFileSync('FEATURES.md', output);
}
