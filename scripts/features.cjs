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

lines.push('', '[История изменений](CHANGELOG.md)');
const history = ['# Журнал изменений', '',
  'Записи сгруппированы по дате архивации в OpenSpec. Дата публикации сайта может отличаться.',
  '', '[Возможности проекта](FEATURES.md) · [План работ](ROADMAP.md)'];
let lastDate;
for (const dir of Array.from(fs.globSync('openspec/changes/archive/*')).sort().reverse()) {
  if (!fs.statSync(dir).isDirectory()) continue;
  const path = dir.replaceAll('\\', '/') + '/proposal.md';
  const name = dir.split(/[\\/]/).pop();
  assert(/^\d{4}-\d{2}-\d{2}-.+/.test(name), 'Проверьте дату архива ' + name);
  const date = name.slice(0, 10);
  if (date !== lastDate) history.push('', '## ' + date);
  lastDate = date;
  history.push('', '### [' + name.slice(11) + '](' + path + ')', '',
    section(path, read(path), 'What Changes'));
}

for (const [file, contents] of [['FEATURES.md', lines], ['CHANGELOG.md', history]]) {
  const output = contents.join('\n') + '\n';
  if (!process.argv.includes('--check')) {
    fs.writeFileSync(file, output);
  } else if (!fs.existsSync(file) || read(file) !== output) {
    console.error(file + ' отсутствует или устарел. Выполните npm run features');
    process.exitCode = 1;
  }
}
