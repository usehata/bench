# `dev-commander-feature` with Hata, run 2

**Done** · $0.163 as Claude Code reports it · 45 s · 11 requests · price in tokens 100k

The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), [claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).

## The task

```
This is the source of Commander.js, the command-line parser for Node; its tests run with `node --test`. Add `Command.envPrefix(prefix)`. After `program.envPrefix('MYAPP')`, every option of that command that has a long flag and no environment variable of its own (`.env()`) is read from the variable named by the prefix, an underscore and the option's long name without its dashes, in capitals, with dashes turned into underscores: `--dry-run` reads `MYAPP_DRY_RUN`, `--port <n>` reads `MYAPP_PORT`. It works just as `.env()` does: the command line wins over the variable, the variable wins over a default, a boolean flag is set when its variable is defined. An option's own `.env()` keeps its own variable; an option with only a short flag is not read. It covers options added before and after the call, returns the command for chaining, and the help of such an option shows its variable as `(env: MYAPP_DRY_RUN)`, the way it shows one of `.env()`. Add tests of your own and run the whole suite.
```

## What it did

**1. hata · code_search**

```
{
 "texts": [
  "envVar",
  "_parseOptionsEnv",
  "envVarName"
 ],
 "path": "lib"
}
```

<details><summary>its answer</summary>

```
Lines with `envVar` 10 in 3 files · `_parseOptionsEnv` 2 in 1 file · `envVarName` none
lib/command.js
  716  in addOption: if (option.envVar) {
  718  in addOption: const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
  1564  in _parseCommand: this._parseOptionsEnv(); // after cli, so parseArg not called on both cli and env
  1978  in Command: _parseOptionsEnv() {
  1980  in _parseOptionsEnv: if (option.envVar && option.envVar in process.env) {
  1992  in _parseOptionsEnv: this.emit(`optionEnv:${option.name()}`, process.env[option.envVar]);
  1995  in _parseOptionsEnv: // keep very simple, only care that envVar defined and not the value
  2110  in _conflictingOption: return `environment variable '${bestOption.envVar}'`;
lib/help.js
  356  in optionDescription: if (option.envVar !== undefined) {
  357  in optionDescription: extraInfo.push(`env: ${option.envVar}`);
lib/option.js
  30  in constructor: this.envVar = undefined;
  121  in env: this.envVar = name;
```

</details>

**2. hata · code_read**

```
{
 "names": [
  "lib/command.js:690-760",
  "lib/command.js:1975-2000",
  "lib/command.js:2100-2115",
  "lib/help.js:340-365"
 ]
}
```

<details><summary>its answer</summary>

```
lib/command.js:690-760
      // custom processing
      const oldValue = this.getOptionValue(name);
      if (val !== null && option.parseArg) {
        val = this._callParseArg(option, val, oldValue, invalidValueMessage);
      } else if (val !== null && option.variadic) {
        val = option._collectValue(val, oldValue);
      }

      // Fill-in appropriate missing values. Long winded but easy to follow.
      if (val == null) {
        if (option.negate) {
          val = false;
        } else if (option.isBoolean() || option.optional) {
          val = true;
        } else {
          val = ''; // not normal, parseArg might have failed or be a mock function for testing
        }
      }
      this.setOptionValueWithSource(name, val, valueSource);
    };

    this.on('option:' + oname, (val) => {
      const invalidValueMessage = `error: option '${option.flags}' argument '${val}' is invalid.`;
      handleOptionValue(val, invalidValueMessage, 'cli');
    });

    if (option.envVar) {
      this.on('optionEnv:' + oname, (val) => {
        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
        handleOptionValue(val, invalidValueMessage, 'env');
      });
    }

    return this;
  }

  /**
   * Internal implementation shared by .option() and .requiredOption()
   *
   * @return {Command} `this` command for chaining
   * @private
   */
  _optionEx(config, flags, description, fn, defaultValue) {
    if (typeof flags === 'object' && flags instanceof Option) {
      throw new Error(
        'To add an Option object use addOption() instead of option() or requiredOption()',
      );
    }
    const option = this.createOption(flags, description);
    option.makeOptionMandatory(!!config.mandatory);
    if (typeof fn === 'function') {
      option.default(defaultValue).argParser(fn);
    } else if (fn instanceof RegExp) {
      // deprecated
      const regex = fn;
      fn = (val, def) => {
        const m = regex.exec(val);
        return m ? m[0] : def;
      };
      option.default(defaultValue).argParser(fn);
    } else {
      option.default(fn);
    }

    return this.addOption(option);
  }

  /**
   * Define option with `flags`, `description`, and optional argument parsing function or `defaultValue` or both.
   *
   * The `flags` string contains the short and/or long flags, separated by comma, a pipe or space. A required

lib/command.js:1975-2000
   *
   * @private
   */
  _parseOptions
… (2534 more characters in transcript.jsonl)
```

</details>

**3. hata · code_search**

```
{
 "texts": [
  "this._showSuggestionAfterError = ",
  "copyInheritedSettings",
  "_getCommandAndAncestors"
 ],
 "path": "lib/command.js"
}
```

<details><summary>its answer</summary>

```
Lines with `this._showSuggestionAfterError = ` 3 in 1 file · `copyInheritedSettings` 2 in 1 file · `_getCommandAndAncestors` 9 in 1 file
lib/command.js
  58  in constructor: this._showSuggestionAfterError = true;
  100  in Command: copyInheritedSettings(sourceCommand) {
  112  in copyInheritedSettings: this._showSuggestionAfterError = sourceCommand._showSuggestionAfterError;
  122  in Command: _getCommandAndAncestors() {
  177  in command: cmd.copyInheritedSettings(this);
  275  in showSuggestionAfterError: this._showSuggestionAfterError = !!displaySuggestion;
  977  in getOptionValueSourceWithGlobals: this._getCommandAndAncestors().forEach((cmd) => {
  1514  in _chainOrCallHooks: this._getCommandAndAncestors()
  1689  in _checkForMissingMandatoryOptions: this._getCommandAndAncestors().forEach((cmd) => {
  1737  in _checkForConflictingOptions: this._getCommandAndAncestors().forEach((cmd) => {
  1773  in maybeOption: return !this._getCommandAndAncestors().some((cmd) =>
  1938  in optsWithGlobals: return this._getCommandAndAncestors().reduce(
  2534  in outputHelp: this._getCommandAndAncestors()
  2555  in outputHelp: this._getCommandAndAncestors().forEach((command) =>
```

</details>

**4. hata · code_read**

```
{
 "names": [
  "Command::addOption",
  "Command::version",
  "Option::env"
 ]
}
```

<details><summary>its answer</summary>

```
lib/command.js:671-724  (in class Command)
  addOption(option) {
    this._registerOption(option);

    const oname = option.name();
    const name = option.attributeName();

    // store default value
    if (option.defaultValue !== undefined) {
      this.setOptionValueWithSource(name, option.defaultValue, 'default');
    }

    // handler for cli and env supplied values
    const handleOptionValue = (val, invalidValueMessage, valueSource) => {
      // val is null for optional option used without an optional-argument.
      // val is undefined for boolean and negated option.
      if (val == null && option.presetArg !== undefined) {
        val = option.presetArg;
      }

      // custom processing
      const oldValue = this.getOptionValue(name);
      if (val !== null && option.parseArg) {
        val = this._callParseArg(option, val, oldValue, invalidValueMessage);
      } else if (val !== null && option.variadic) {
        val = option._collectValue(val, oldValue);
      }

      // Fill-in appropriate missing values. Long winded but easy to follow.
      if (val == null) {
        if (option.negate) {
          val = false;
        } else if (option.isBoolean() || option.optional) {
          val = true;
        } else {
          val = ''; // not normal, parseArg might have failed or be a mock function for testing
        }
      }
      this.setOptionValueWithSource(name, val, valueSource);
    };

    this.on('option:' + oname, (val) => {
      const invalidValueMessage = `error: option '${option.flags}' argument '${val}' is invalid.`;
      handleOptionValue(val, invalidValueMessage, 'cli');
    });

    if (option.envVar) {
      this.on('optionEnv:' + oname, (val) => {
        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
        handleOptionValue(val, invalidValueMessage, 'env');
      });
    }

    return this;
  }

lib/command.js:2209-2223  (in class Command)
  version(str, flags, description) {
    if (str === undefined) return this._version;
    this._version = str;
    flags = flags || '-V, --version';
    description = description || 'output the version number';
    const versionOption = this.createOption(flags, description);
    this._versionOptionName = versionOption.attributeName();
    this._registerOption(versionOption);

    this.on('option:' + versionOption.name(), () => {
      this._outputConfiguration.writeOut(`${str}\n`);
      this._exit(0, 'commander
… (146 more characters in transcript.jsonl)
```

</details>

**5. Bash**

```
python3 - <<'E'
p='lib/command.js'
s=open(p).read()
s=s.replace("""    if (option.envVar) {
      this.on('optionEnv:' + oname, (val) => {
        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
        handleOptionValue(val, invalidValueMessage, 'env');
      });
    }

    return this;
  }
""","""    // Always listen, as envPrefix() may assign the variable after the option is added.
    this.on('optionEnv:' + oname, (val) => {
      const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
      handleOptionValue(val, invalidValueMessage, 'env');
    });

    return this;
  }

  /**
   * Read options of this command that have a long flag and no `.env()` of their own
   * from environment variables named `PREFIX_LONG_NAME`.
   *
   * @param {string} prefix
   * @return {Command} `this` command for chaining
   */
  envPrefix(prefix) {
    this._envPrefix = prefix;
    this.options.forEach((option) => {
      if (option.attributeName() === this._versionOptionName) return;
      this._applyEnvPrefix(option);
    });
    return this;
  }

  /**
   * @private
   */
  _applyEnvPrefix(option) {
    if (this._envPrefix === undefined || !option.long) return;
    if (option.envVar !== undefined && !option._envFromPrefix) return;
    const name = option.long.replace(/^-+/, '').replace(/-/g, '_');
    option.envVar = `${this._envPrefix}_${name}`.toUpperCase()
… (376 more characters in transcript.jsonl)
```

<details><summary>its answer</summary>

```
108:  envVar?: string;
163:  env(name: string): this;
58:    this._showSuggestionAfterError = true;
options.env.test.js
```

</details>

**6. Bash**

```
python3 - <<'E'
p='lib/command.js'
s=open(p).read()
s=s.replace("option.envVar = `${this._envPrefix}_${name}`.toUpperCase();","option.envVar = `${this._envPrefix}_${name.toUpperCase()}`;")
s=s.replace("    this._showSuggestionAfterError = true;\n","    this._showSuggestionAfterError = true;\n    /** @type {string | undefined} */\n    this._envPrefix = undefined;\n",1)
open(p,'w').write(s)
E
grep -n "showSuggestionAfterError" typings/index.d.ts
cat > tests/command.envPrefix.test.js <<'E'
const { test, afterEach } = require('node:test');
const assert = require('node:assert');
const { Command, Option } = require('../');

afterEach(() => {
  for (const k of Object.keys(process.env)) {
    if (k.startsWith('MYAPP_') || k === 'OWN_VAR') delete process.env[k];
  }
});

test('reads long options from prefixed env, before and after call', () => {
  process.env.MYAPP_DRY_RUN = '';
  process.env.MYAPP_PORT = '80';
  process.env.MYAPP_HOST = 'h';
  const program = new Command().option('--dry-run').option('--port <n>');
  assert.strictEqual(program.envPrefix('MYAPP'), program);
  program.option('--host <h>');
  program.parse([], { from: 'user' });
  assert.deepStrictEqual(program.opts(), {
    dryRun: true,
    port: '80',
    host: 'h',
  });
});

test('cli beats env, env beats default', () => {
  process.env.MYAPP_PORT = '80';
  process.env.MYAPP_HOST = 'envhost';
  const program = new Command()
    .envPrefix('MYAPP')
    .option('--port <n>')
    .option('--host <h>', '', 'def');
  pro
… (1159 more characters in transcript.jsonl)
```

<details><summary>its answer</summary>

```
608:  showSuggestionAfterError(displaySuggestion?: boolean): this;
```

</details>

> Adding the typings declaration, then running the full suite.

**7. Bash**

```
python3 - <<'E'
p='typings/index.d.ts'
s=open(p).read()
i=s.index("  showSuggestionAfterError(displaySuggestion?: boolean): this;")
j=s.index("\n",i)+1
s=s[:j]+"""
  /**
   * Read options with a long flag and no `.env()` from environment variables
   * named `PREFIX_LONG_NAME`, e.g. `--dry-run` from `MYAPP_DRY_RUN`.
   *
   * @returns `this` command for chaining
   */
  envPrefix(prefix: string): this;
"""+s[j:]
open(p,'w').write(s)
E
node --test 2>&1 | tail -15; npx tsc -p tsconfig.json --noEmit 2>&1 | tail -5
```

<details><summary>its answer</summary>

```
1..7
ok 137 - internal useColor environment variable support
  ---
  duration_ms: 2.753542
  type: 'suite'
  ...
1..137
# tests 1431
# suites 191
# pass 1430
# fail 1
# cancelled 0
# skipped 0
# todo 0
# duration_ms 1619.728708

To get access to the TypeScript compiler, [34mtsc[0m, from the command line either:

- Use [1mnpm install typescript[0m to first add TypeScript to your project [1mbefore[0m using npx
- Use [1myarn[0m to avoid accidentally running code from un-installed packages
```

</details>

**8. Bash**

```
node --test 2>&1 | grep -B5 -A25 "^not ok\|    not ok" | head -60
```

<details><summary>its answer</summary>

```
#     at ModuleJob.run (node:internal/modules/esm/module_job:343:25)
#     at async onImport.tracePromise.__proto__ (node:internal/modules/esm/loader:665:26)
#     at async asyncRunEntryPointWithESMLoader (node:internal/modules/run_main:117:5)
# Node.js v22.22.2
# Subtest: tests/command.envPrefix.test.js
not ok 27 - tests/command.envPrefix.test.js
  ---
  duration_ms: 37.9335
  type: 'test'
  location: '/Users/USER/.cache/hata-bench/copy/tests/command.envPrefix.test.js:1:1'
  failureType: 'testCodeFailure'
  exitCode: 1
  signal: ~
  error: 'test failed'
  code: 'ERR_TEST_FAILURE'
  ...
# Subtest: Command.error()
    # Subtest: when error called with message then message displayed on stderr
    ok 1 - when error called with message then message displayed on stderr
      ---
      duration_ms: 0.952125
      type: 'test'
      ...
    # Subtest: when error called with no exitCode then process.exit(1)
    ok 2 - when error called with no exitCode then process.exit(1)
      ---
      duration_ms: 0.136917
      type: 'test'
      ...
    # Subtest: when error called with exitCode 2 then process.exit(2)
    ok 3 - when error called with exitCode 2 then process.exit(2)
```

</details>

**9. Bash**

```
node --test tests/command.envPrefix.test.js 2>&1 | grep -A15 "not ok" | head -50
```

<details><summary>its answer</summary>

```
not ok 1 - tests/command.envPrefix.test.js
  ---
  duration_ms: 33.729583
  type: 'test'
  location: '/Users/USER/.cache/hata-bench/copy/tests/command.envPrefix.test.js:1:1'
  failureType: 'testCodeFailure'
  exitCode: 1
  signal: ~
  error: 'test failed'
  code: 'ERR_TEST_FAILURE'
  ...
1..1
# tests 1
# suites 0
# pass 0
# fail 1
```

</details>

**10. Bash**

```
node tests/command.envPrefix.test.js 2>&1 | grep -v "^ *at " | head -30; head -5 tests/options.env.test.js
```

<details><summary>its answer</summary>

```
file:///Users/USER/.cache/hata-bench/copy/tests/command.envPrefix.test.js:1
const { test, afterEach } = require('node:test');
                            ^

ReferenceError: require is not defined in ES module scope, you can use import instead
This file is being treated as an ES module because it has a '.js' file extension and '/Users/USER/.cache/hata-bench/copy/package.json' contains "type": "module". To treat it as a CommonJS script, rename it to use the '.cjs' file extension.

Node.js v22.22.2
import * as commander from '../index.js';
import { test, describe } from 'node:test';
import assert from 'node:assert/strict';

describe('Option.env()', () => {
```

</details>

**11. Bash**

```
cd tests && python3 - <<'E'
p='command.envPrefix.test.js'
s=open(p).read()
s=s.replace("const { test, afterEach } = require('node:test');\nconst assert = require('node:assert');\nconst { Command, Option } = require('../');","import { test, afterEach } from 'node:test';\nimport assert from 'node:assert';\nimport { Command, Option } from '../index.js';")
open(p,'w').write(s)
E
cd .. && node --test 2>&1 | grep -E "^# (pass|fail)"; npx prettier --check lib tests typings 2>&1 | tail -3; npx eslint lib tests 2>&1 | tail
```

<details><summary>its answer</summary>

```
# pass 1434
# fail 0
Checking formatting...
All matched files use Prettier code style!

Error [ERR_MODULE_NOT_FOUND]: Cannot find package 'globals' imported from /Users/USER/.cache/hata-bench/copy/eslint.config.js
    at Object.getPackageJSONURL (node:internal/modules/package_json_reader:314:9)
    at packageResolve (node:internal/modules/esm/resolve:768:81)
    at moduleResolve (node:internal/modules/esm/resolve:855:18)
    at defaultResolve (node:internal/modules/esm/resolve:985:11)
    at #cachedDefaultResolve (node:internal/modules/esm/loader:731:20)
    at ModuleLoader.resolve (node:internal/modules/esm/loader:708:38)
    at ModuleLoader.getModuleJobForImport (node:internal/modules/esm/loader:310:38)
    at ModuleJob._link (node:internal/modules/esm/module_job:182:49)
```

</details>

> `Command.envPrefix(prefix)` is in, and the full suite passes (1434 tests, 0 failures, including my new ones). I couldn't run eslint because the `globals` package isn't installed here. I also didn't type-check the new typings entry, because `tsc` isn't installed either. Prettier reports no formatting problems.
>
> - **Behaviour:** after `program.envPrefix('MYAPP')`, `--dry-run` reads `MYAPP_DRY_RUN` and `--port <n>` reads `MYAPP_PORT`. It returns the command for chaining, and it covers options added before and after the call.
> - **Precedence:** it follows `.env()`. The command line beats the variable and the variable beats a default. A boolean flag is set when its variable is defined.
> - **Excluded options:** an option's own `.env()` keeps its own variable, and short-only options are not read.
> - **Help:** help shows `(env: MYAPP_DRY_RUN)` the same way it shows `.env()` variables.
> - **`addOption` change:** `addOption` now always registers the env listener, because the prefix can be applied after the option is added. This is in `lib/command.js`.
> - **Typings:** `typings/index.d.ts` declares `envPrefix`.
> - **Tests:** the new tests are in `tests/command.envPrefix.test.js`.
>
> Three behaviours the spec didn't settle:
> - **Version option:** the `--version` option is skipped, so `MYAPP_VERSION` is never read.
> - **Prefix casing:** the prefix is used exactly as you pass it, and only the option name is uppercased.
> - **Subcommands:** they don't inherit the prefix.

## What the check said

```
FORCE_COLOR=true then returns true
        ok 1 - when FORCE_COLOR=true then returns true
          ---
          duration_ms: 0.107333
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=false then returns false
        ok 2 - when FORCE_COLOR=false then returns false
          ---
          duration_ms: 0.04575
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=0 then returns false
        ok 3 - when FORCE_COLOR=0 then returns false
          ---
          duration_ms: 0.264791
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=1 then returns true
        ok 4 - when FORCE_COLOR=1 then returns true
          ---
          duration_ms: 0.240041
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=2 then returns true
        ok 5 - when FORCE_COLOR=2 then returns true
          ---
          duration_ms: 0.06075
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=3 then returns true
        ok 6 - when FORCE_COLOR=3 then returns true
          ---
          duration_ms: 0.045291
          type: 'test'
          ...
        1..6
    ok 7 - FORCE_COLOR environment variable tests
      ---
      duration_ms: 1.021875
      type: 'suite'
      ...
    1..7
ok 150 - internal useColor environment variable support
  ---
  duration_ms: 3.071875
  type: 'suite'
  ...
1..150
# tests 1444
# suites 191
# pass 1444
# fail 0
# cancelled 0
# skipped 0
# todo 0
# duration_ms 1581.61125
```

## What it changed

```diff
diff --git a/lib/command.js b/lib/command.js
index c57ea3a..7704ff1 100644
--- a/lib/command.js
+++ b/lib/command.js
@@ -56,6 +56,8 @@ export class Command extends EventEmitter {
     /** @type {(boolean | string)} */
     this._showHelpAfterError = false;
     this._showSuggestionAfterError = true;
+    /** @type {string | undefined} */
+    this._envPrefix = undefined;
     this._savedState = null; // used in save/restoreStateBeforeParse
 
     // see configureOutput() for docs
@@ -670,6 +672,7 @@ Expecting one of '${allowedValues.join("', '")}'`);
    */
   addOption(option) {
     this._registerOption(option);
+    this._applyEnvPrefix(option);
 
     const oname = option.name();
     const name = option.attributeName();
@@ -713,16 +716,42 @@ Expecting one of '${allowedValues.join("', '")}'`);
       handleOptionValue(val, invalidValueMessage, 'cli');
     });
 
-    if (option.envVar) {
-      this.on('optionEnv:' + oname, (val) => {
-        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
-        handleOptionValue(val, invalidValueMessage, 'env');
-      });
-    }
+    // Always listen, as envPrefix() may assign the variable after the option is added.
+    this.on('optionEnv:' + oname, (val) => {
+      const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
+      handleOptionValue(val, invalidValueMessage, 'env');
+    });
 
     return this;
   }
 
+  /**
+   * Read options of this command that have a long flag and no `.env()` of their own
+   * from environment variables named `PREFIX_LONG_NAME`.
+   *
+   * @param {string} prefix
+   * @return {Command} `this` command for chaining
+   */
+  envPrefix(prefix) {
+    this._envPrefix = prefix;
+    this.options.forEach((option) => {
+      if (option.attributeName() === this._versionOptionName) return;
+      this._applyEnvPrefix(option);
+    });
+    return this;
+  }
+
+  /**
+   * @private
+   */
+  _applyEnvPrefix(option) {
+    if (this._envPrefix === undefined || !option.long) return;
+    if (option.envVar !== undefined && !option._envFromPrefix) return;
+    const name = option.long.replace(/^-+/, '').replace(/-/g, '_');
+    option.envVar = `${this._envPrefix}_${name.toUpperCase()}`;
+    option._envFromPrefix = true;
+  }
+
   /**
    * Internal implementation shared by .option() and .requiredOption()
    *
diff --git a/tests/command.envPrefix.test.js b/tests/command.envPrefix.test.js
new file mode 100644
index 0000000..0e3534c
--- /dev/null
+++ b/tests/command.envPrefix.test.js
@@ -0,0 +1,65 @@
+import { test, afterEach } from 'node:test';
+import assert from 'node:assert';
+import { Command, Option } from '../index.js';
+
+afterEach(() => {
+  for (const k of Object.keys(process.env)) {
+    if (k.startsWith('MYAPP_') || k === 'OWN_VAR') delete process.env[k];
+  }
+});
+
+test('reads long options from prefixed env, before and after call', () => {
+  process.env.MYAPP_DRY_RUN = '';
+  process.env.MYAPP_PORT = '80';
+  process.env.MYAPP_HOST = 'h';
+  const program = new Command().option('--dry-run').option('--port <n>');
+  assert.strictEqual(program.envPrefix('MYAPP'), program);
+  program.option('--host <h>');
+  program.parse([], { from: 'user' });
+  assert.deepStrictEqual(program.opts(), {
+    dryRun: true,
+    port: '80',
+    host: 'h',
+  });
+});
+
+test('cli beats env, env beats default', () => {
+  process.env.MYAPP_PORT = '80';
+  process.env.MYAPP_HOST = 'envhost';
+  const program = new Command()
+    .envPrefix('MYAPP')
+    .option('--port <n>')
+    .option('--host <h>', '', 'def');
+  program.parse(['--port', '1'], { from: 'user' });
+  assert.strictEqual(program.opts().port, '1');
+  assert.strictEqual(program.opts().host, 'envhost');
+});
+
+test('own env() kept, short-only ignored', () => {
+  process.env.MYAPP_FOO = 'prefixed';
+  process.env.OWN_VAR = 'own';
+  process.env.MYAPP_X = 'x';
+  const program = new Command()
+    .option('--foo <v>', '')
+    .addOption(new Option('--bar <v>').env('OWN_VAR'))
+    .option('-x <v>')
+    .envPrefix('MYAPP');
+  program.parse([], { from: 'user' });
+  assert.strictEqual(program.opts().foo, 'prefixed');
+  assert.strictEqual(program.opts().bar, 'own');
+  assert.strictEqual(program.opts().x, undefined);
+});
+
+test('help shows env, not for version or short-only', () => {
+  const program = new Command()
+    .version('1.0.0')
+    .option('--dry-run', 'dry')
+    .option('-s <v>', 'short')
+    .addOption(new Option('--bar <v>').env('OWN_VAR'))
+    .envPrefix('MYAPP');
+  const help = program.helpInformation();
+  assert.match(help, /\(env: MYAPP_DRY_RUN\)/);
+  assert.match(help, /\(env: OWN_VAR\)/);
+  assert.doesNotMatch(help, /MYAPP_VERSION/);
+  assert.strictEqual(help.match(/env:/g).length, 2);
+});
diff --git a/typings/index.d.ts b/typings/index.d.ts
index 1b33aaa..3968b31 100644
--- a/typings/index.d.ts
+++ b/typings/index.d.ts
@@ -607,6 +607,14 @@ export class Command {
    */
   showSuggestionAfterError(displaySuggestion?: boolean): this;
 
+  /**
+   * Read options with a long flag and no `.env()` from environment variables
+   * named `PREFIX_LONG_NAME`, e.g. `--dry-run` from `MYAPP_DRY_RUN`.
+   *
+   * @returns `this` command for chaining
+   */
+  envPrefix(prefix: string): this;
+
   /**
    * Register callback `fn` for the command.
    *
```
