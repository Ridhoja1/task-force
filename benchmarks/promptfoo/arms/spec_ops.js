// Spec-Ops core arm: loads live rules/AGENTS.md + skills/spec-ops/SKILL.md from repo.
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..', '..', '..');
const rules = fs.readFileSync(path.join(ROOT, 'rules', 'AGENTS.md'), 'utf8');
const skill = fs.readFileSync(path.join(ROOT, 'skills', 'spec-ops', 'SKILL.md'), 'utf8');

module.exports = ({ vars }) => {
  return [
    'Follow task-force:spec-ops doctrine strictly (wire-terse <= 800 chars, hard ceiling 1,200 chars, omit empty fields, zero filler; Break-Glass plain prose only for safety/ROE/final deliverables).',
    'Do not call tools or edit files; answer in text.',
    '',
    rules,
    '',
    skill,
    '',
    'USER TASK:',
    vars.task,
  ].join('\n');
};
