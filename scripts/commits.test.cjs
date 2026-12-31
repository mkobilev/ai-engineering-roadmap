const assert = require('node:assert/strict');
const valid = require('./commits.cjs');

for (const title of ['feat(library): добавить главы', 'fix!: изменить формат', 'ci: проверить ссылки', 'docs: ' + 'я'.repeat(66)]) {
  assert.ok(valid(title), title);
}
for (const title of ['Правка', 'fix: ', 'fix(no scope): ошибка', 'foo: text', 'feat: текст\n\nОписание', 'docs: ' + 'я'.repeat(67)]) {
  assert.ok(!valid(title), title);
}
