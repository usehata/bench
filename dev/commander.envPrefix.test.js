// Hidden tests of the task dev-commander-feature: put into the copy after the session, run with the rest
import * as commander from '../index.js';
import { test, afterEach } from 'node:test';
import assert from 'node:assert/strict';

const names = ['MYAPP_PORT', 'MYAPP_DRY_RUN', 'MYAPP_NAME', 'OWN', 'MYAPP_V', 'MYAPP_LATE'];
afterEach(() => names.forEach((name) => delete process.env[name]));

test('a value option is read from the variable of the prefix', () => {
  process.env.MYAPP_PORT = '8080';
  const program = new commander.Command().option('--port <n>').envPrefix('MYAPP');
  program.parse([], { from: 'user' });
  assert.equal(program.opts().port, '8080');
});

test('dashes of the long name become underscores, a boolean flag is set by a defined variable', () => {
  process.env.MYAPP_DRY_RUN = '1';
  const program = new commander.Command().envPrefix('MYAPP').option('--dry-run');
  program.parse([], { from: 'user' });
  assert.equal(program.opts().dryRun, true);
});

test('the command line wins over the variable', () => {
  process.env.MYAPP_PORT = '8080';
  const program = new commander.Command().envPrefix('MYAPP').option('--port <n>');
  program.parse(['--port', '9090'], { from: 'user' });
  assert.equal(program.opts().port, '9090');
});

test('the variable wins over a default', () => {
  process.env.MYAPP_PORT = '8080';
  const program = new commander.Command().envPrefix('MYAPP').option('--port <n>', 'port', '80');
  program.parse([], { from: 'user' });
  assert.equal(program.opts().port, '8080');
});

test("an option's own .env() keeps its own variable", () => {
  process.env.MYAPP_NAME = 'from-prefix';
  process.env.OWN = 'own';
  const program = new commander.Command().envPrefix('MYAPP');
  program.addOption(new commander.Option('--name <n>').env('OWN'));
  program.parse([], { from: 'user' });
  assert.equal(program.opts().name, 'own');
  delete process.env.OWN;
  const other = new commander.Command().envPrefix('MYAPP');
  other.addOption(new commander.Option('--name <n>').env('OWN'));
  other.parse([], { from: 'user' });
  assert.equal(other.opts().name, undefined);
});

test('options added before and after the call are both covered', () => {
  process.env.MYAPP_PORT = '1';
  process.env.MYAPP_LATE = '2';
  const program = new commander.Command().option('--port <n>');
  program.envPrefix('MYAPP');
  program.option('--late <n>');
  program.parse([], { from: 'user' });
  assert.deepEqual([program.opts().port, program.opts().late], ['1', '2']);
});

test('an option with no long flag is not read', () => {
  process.env.MYAPP_V = '1';
  const program = new commander.Command().envPrefix('MYAPP').option('-v');
  program.parse([], { from: 'user' });
  assert.equal(program.opts().v, undefined);
});

test('it returns the command, for chaining', () => {
  const program = new commander.Command();
  assert.equal(program.envPrefix('MYAPP'), program);
});

test('the help shows the variable of an option', () => {
  const program = new commander.Command().envPrefix('MYAPP').option('--dry-run', 'only show what would happen');
  assert.match(program.helpInformation(), /\(env: MYAPP_DRY_RUN\)/);
});

test('without a prefix nothing is read', () => {
  process.env.MYAPP_PORT = '8080';
  const program = new commander.Command().option('--port <n>');
  program.parse([], { from: 'user' });
  assert.equal(program.opts().port, undefined);
});
