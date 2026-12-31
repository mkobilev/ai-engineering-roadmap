const {execFileSync} = require('node:child_process');

function valid(message) {
  const title = message.trimEnd();
  return [...title].length <= 72 &&
    /^(feat|fix|docs|test|refactor|perf|style|build|ci|chore|revert)(\([a-z0-9][a-z0-9-]*\))?!?: \S[^\r\n]*$/u.test(title);
}

function check(message, id) {
  if (valid(message)) return;
  console.error(id + ' — нужна одна строка до 72 символов, например «feat(library): добавить главы». Подробности перенесите в OpenSpec.');
  process.exitCode = 1;
}

if (require.main === module) {
  const [mode, value] = process.argv.slice(2);
  if (mode === '--message') {
    check(value || '', 'Заголовок');
  } else {
    const git = (...args) => execFileSync('git', args, {encoding:'utf8'}).trimEnd();
    const base = process.env.BASE_SHA;
    const head = process.env.HEAD_SHA || 'HEAD';
    const range = base && !/^0+$/.test(base) ? base + '..' + head : head + '^!';
    const ids = git('rev-list', '--no-merges', range).split('\n').filter(Boolean);
    for (const id of ids) check(git('show', '-s', '--format=%B', id), id.slice(0, 8));
  }
}
module.exports = valid;
