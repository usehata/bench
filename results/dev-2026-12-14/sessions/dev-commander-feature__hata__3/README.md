# `dev-commander-feature` with Hata, run 3

**Done** · $0.189 as Claude Code reports it · 52 s · 12 requests · price in tokens 115k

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
  "_getEnvVar",
  "envVarName"
 ],
 "path": "lib"
}
```

<details><summary>its answer</summary>

```
Lines with `envVar` 10 in 3 files · `_getEnvVar` none · `envVarName` none
lib/command.js
  716  in addOption: if (option.envVar) {
  718  in addOption: const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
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
  "lib/command.js:700-740",
  "lib/command.js:1970-2005",
  "lib/command.js:2100-2115",
  "Command::constructor",
  "Command::copyInheritedSettings"
 ]
}
```

<details><summary>its answer</summary>

```
lib/command.js:700-740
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

lib/command.js:1970-2005
  }

  /**
   * Apply any option related environment variables, if option does
   * not have a value from cli or client code.
   *
   * @private
   */
  _parseOptionsEnv() {
    this.options.forEach((option) => {
      if (option.envVar && option.envVar in process.env) {
        const optionKey = option.attributeName();
        // Priority check. Do not overwrite cli or options from unknown source (client-code).
        if (
          this.getOptionValue(optionKey) === undefined ||
          ['default', 'config', 'env'].includes(
            this.getOptionValueSource(optionKey),
          )
        ) {
          if (option.required || option.optional) {
            // option can take a value
            // keep very simple, optional always takes value
            this.emit(`optionEnv:${option.name()}`, process.env[option.envVar]);
          } else {
            // boolean
            // keep very simple, only care that envVar defined and not the value
            this.emit(`optionEnv:${option.name()}`);
          }
        }
      }
    });
  }
… (4486 more characters in transcript.jsonl)
```

</details>

**3. hata · code_read**

```
{
 "names": [
  "lib/help.js:335-375",
  "lib/command.js:2085-2100"
 ]
}
```

<details><summary>its answer</summary>

```
lib/help.js:335-375
        // use stringify to match the display of the default value
        `choices: ${option.argChoices.map((choice) => JSON.stringify(choice)).join(', ')}`,
      );
    }
    if (option.defaultValue !== undefined) {
      // default for boolean and negated more for programmer than end user,
      // but show true/false for boolean option as may be for hand-rolled env or config processing.
      const showDefault =
        option.required ||
        option.optional ||
        (option.isBoolean() && typeof option.defaultValue === 'boolean');
      if (showDefault) {
        extraInfo.push(
          `default: ${option.defaultValueDescription || JSON.stringify(option.defaultValue)}`,
        );
      }
    }
    // preset for boolean and negated are more for programmer than end user
    if (option.presetArg !== undefined && option.optional) {
      extraInfo.push(`preset: ${JSON.stringify(option.presetArg)}`);
    }
    if (option.envVar !== undefined) {
      extraInfo.push(`env: ${option.envVar}`);
    }
    if (extraInfo.length > 0) {
      const extraDescription = `(${extraInfo.join(', ')})`;
      if (option.description) {
        return `${option.description} ${extraDescription}`;
      }
      return extraDescription;
    }

    return option.description;
  }

  /**
   * Get the argument description to show in the list of arguments.
   *
   * @param {Argument} argument
   * @return {string}
   */

lib/command.js:2085-2100
    const findBestOptionFromValue = (option) => {
      const optionKey = option.attributeName();
      const optionValue = this.getOptionValue(optionKey);
      const negativeOption = this.options.find(
        (target) => target.negate && optionKey === target.attributeName(),
      );
      const positiveOption = this.options.find(
        (target) => !target.negate && optionKey === target.attributeName(),
      );
      if (
        negativeOption &&
        ((negativeOption.presetArg === undefined && optionValue === false) ||
          (negativeOption.presetArg !== undefined &&
            optionValue === negativeOption.presetArg))
      ) {
        return negativeOption;
```

</details>

**4. hata · code_search**

```
{
 "texts": [
  "optionDescription(",
  "_savedState"
 ],
 "path": "lib"
}
```

<details><summary>its answer</summary>

```
Lines with `optionDescription(` 3 in 1 file · `_savedState` 6 in 1 file
lib/command.js
  59  in constructor: this._savedState = null; // used in save/restoreStateBeforeParse
  1120  in _prepareForParse: if (this._savedState === null) {
  1155  in saveStateBeforeParse: this._savedState = {
  1177  in restoreStateBeforeParse: this._name = this._savedState._name;
  1181  in restoreStateBeforeParse: this._optionValues = { ...this._savedState._optionValues };
  1182  in restoreStateBeforeParse: this._optionValueSources = { ...this._savedState._optionValueSources };
lib/help.js
  330  in Help: optionDescription(option) {
  495  in callFormatItem: helper.styleOptionDescription(helper.optionDescription(option)),
  507  in callFormatItem: helper.styleOptionDescription(helper.optionDescription(option)),
```

</details>

**5. Read**

```
{
 "file_path": "/Users/USER/.cache/hata-bench/copy/lib/help.js",
 "offset": 440,
 "limit": 75
}
```

<details><summary>its answer</summary>

```
440	  /**
441	   * Generate the built-in help text.
442	   *
443	   * @param {Command} cmd
444	   * @param {Help} helper
445	   * @returns {string}
446	   */
447	
448	  formatHelp(cmd, helper) {
449	    const termWidth = helper.padWidth(cmd, helper);
450	    const helpWidth = helper.helpWidth ?? 80; // in case prepareContext() was not called
451	
452	    function callFormatItem(term, description) {
453	      return helper.formatItem(term, termWidth, description, helper);
454	    }
455	
456	    // Usage
457	    let output = [
458	      `${helper.styleTitle('Usage:')} ${helper.styleUsage(helper.commandUsage(cmd))}`,
459	      '',
460	    ];
461	
462	    // Description
463	    const commandDescription = helper.commandDescription(cmd);
464	    if (commandDescription.length > 0) {
465	      output = output.concat([
466	        helper.boxWrap(
467	          helper.styleCommandDescription(commandDescription),
468	          helpWidth,
469	        ),
470	        '',
471	      ]);
472	    }
473	
474	    // Arguments
475	    const argumentList = helper.visibleArguments(cmd).map((argument) => {
476	      return callFormatItem(
477	        helper.styleArgumentTerm(helper.argumentTerm(argument)),
478	        helper.styleArgumentDescription(helper.argumentDescription(argument)),
479	      );
480	    });
481	    output = output.concat(
482	      this.formatItemList('Arguments:', argumentList, helper),
483	    );
484	
485	    // Options
486	    const optionGroups = this.groupItems(
487	      cmd.options,
488	      helper.visibleOptions(cmd),
489	      (option) => option.helpGroupHeading ?? 'Options:',
490	    );
491	    optionGroups.forEach((options, group) => {
492	      const optionList = options.map((option) => {
493	        return callFormatItem(
494	          helper.styleOptionTerm(helper.optionTerm(option)),
495	          helper.styleOptionDescription(helper.optionDescription(option)),
496	        );
497	      });
498	      output = output.concat(this.formatItemList(group, optionList, helper));
499	    });
500	
501	    if (helper.showGlobalOptions) {
502	      const globalOptionList = helper
503	        .visibleGlobalOptions(cmd)
504	        .map((option) => {
505	          return callFormatItem(
506	            helper.styleOptionTerm(helper.optionTerm(option)),
507	            helper.styleOptionDescription(helper.optionDescription(option)),
508	          );
509	        });
510	      output = output.concat(
511	        this.formatItemList('Global Options:', globalOpt
… (44 more characters in transcript.jsonl)
```

</details>

**6. Bash**

```
python3 - <<'E'
import re
p='lib/command.js'; s=open(p).read()
s=s.replace("    this._savedState = null; // used","    this._envPrefix = undefined;\n    this._savedState = null; // used",1)
s=s.replace("""    if (option.envVar) {
      this.on('optionEnv:' + oname, (val) => {
        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
        handleOptionValue(val, invalidValueMessage, 'env');
      });
    }
""","""    this._applyEnvPrefix(option);
    this.on('optionEnv:' + oname, (val) => {
      const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.effectiveEnvVar()}' is invalid.`;
      handleOptionValue(val, invalidValueMessage, 'env');
    });
""",1)
s=s.replace("""      if (option.envVar && option.envVar in process.env) {""","""      const envVar = option.effectiveEnvVar();
      if (envVar && envVar in process.env) {""",1)
s=s.replace("process.env[option.envVar]);","process.env[envVar]);",1)
s=s.replace("environment variable '${bestOption.envVar}'","environment variable '${bestOption.effectiveEnvVar()}'",1)
s=s.replace("""  /**
   * Internal implementation shared by .option() and .requiredOption()""","""  /**
   * Read options that have a long flag and no `.env()` of their own from
   * environment variables named `${prefix}_${LONG_NAME}`.
   *
   * @param {string} prefix
   * @return {Command} `this` command for chaining
   */
  envPrefix(prefix) {
    this._en
… (1475 more characters in transcript.jsonl)
```

<details><summary>its answer</summary>

```
lib/command.js | 45 ++++++++++++++++++++++++++++++++++++---------
 lib/help.js    |  5 +++--
 lib/option.js  |  1 +
 3 files changed, 40 insertions(+), 11 deletions(-)
155-  implies(optionValues: OptionValues): this;
156-
157-  /**
158-   * Set environment variable to check for option value.
159-   *
160-   * An environment variables is only used if when processed the current option value is
161-   * undefined, or the source of the current value is 'default' or 'config' or 'env'.
162-   */
163:  env(name: string): this;
```

</details>

> Wiring up `Option` now: the `effectiveEnvVar` insert in `lib/option.js` didn't match, so I'm checking that file.

**7. Bash**

```
grep -n "envVar\|prefixedEnvVar" lib/option.js; sed -n 105,125p lib/option.js
```

<details><summary>its answer</summary>

```
30:    this.envVar = undefined;
31:    this.prefixedEnvVar = undefined; // set by Command.envPrefix()
122:    this.envVar = name;
      newImplied = { [impliedOptionValues]: true };
    }
    this.implied = Object.assign(this.implied || {}, newImplied);
    return this;
  }

  /**
   * Set environment variable to check for option value.
   *
   * An environment variable is only used if when processed the current option value is
   * undefined, or the source of the current value is 'default' or 'config' or 'env'.
   *
   * @param {string} name
   * @return {Option}
   */

  env(name) {
    this.envVar = name;
    return this;
  }
```

</details>

**8. Bash**

```
python3 - <<'E'
p='lib/option.js'; s=open(p).read()
s=s.replace("  /**\n   * Set environment variable to check","  /**\n   * Environment variable in effect: own `.env()` or else from `.envPrefix()`.\n   *\n   * @return {string | undefined}\n   */\n  effectiveEnvVar() {\n    return this.envVar ?? this.prefixedEnvVar;\n  }\n\n  /**\n   * Set environment variable to check",1)
open(p,'w').write(s)
p='typings/index.d.ts'; s=open(p).read()
s=s.replace("  env(name: string): this;\n","  env(name: string): this;\n",1)
i=s.index("class Command")
j=s.index("  /**\n   * Alter parsing of short flags",i) if "Alter parsing of short flags" in s else -1
print(j)
open(p,'w').write(s)
E
grep -n "^  copyInheritedSettings\|^  version(" typings/index.d.ts
```

<details><summary>its answer</summary>

```
23333
393:  version(str: string, flags?: string, description?: string): this;
397:  version(): string | undefined;
598:  copyInheritedSettings(sourceCommand: Command): this;
```

</details>

**9. Bash**

```
python3 - <<'E'
p='typings/index.d.ts'; s=open(p).read()
k="  copyInheritedSettings(sourceCommand: Command): this;\n"
s=s.replace(k,k+"""
  /**
   * Read options with a long flag and no `.env()` from environment variables
   * named `${prefix}_${LONG_NAME}`, e.g. `--dry-run` reads `MYAPP_DRY_RUN`.
   */
  envPrefix(prefix: string): this;
""",1)
open(p,'w').write(s)
E
cat > tests/command.envPrefix.test.js <<'E'
const { test, describe, afterEach } = require('node:test');
const assert = require('node:assert');
const commander = require('../');

describe('.envPrefix()', () => {
  afterEach(() => {
    for (const k of ['MYAPP_DRY_RUN', 'MYAPP_PORT', 'MYAPP_QUIET', 'OTHER'])
      delete process.env[k];
  });

  test('reads options added before and after, returns this', () => {
    const program = new commander.Command();
    program.option('--port <n>');
    assert.strictEqual(program.envPrefix('MYAPP'), program);
    program.option('--dry-run');
    process.env.MYAPP_PORT = '80';
    process.env.MYAPP_DRY_RUN = '';
    program.parse([], { from: 'user' });
    assert.strictEqual(program.opts().port, '80');
    assert.strictEqual(program.opts().dryRun, true);
    assert.strictEqual(program.getOptionValueSource('port'), 'env');
  });

  test('cli beats env, env beats default', () => {
    const program = new commander.Command().envPrefix('MYAPP');
    program.option('--port <n>', '', 'def');
    process.env.MYAPP_PORT = '80';
    program.parse([], { from: 'user' });
    assert.stric
… (1245 more characters in transcript.jsonl)
```

<details><summary>its answer</summary>

```
1..7
ok 137 - internal useColor environment variable support
  ---
  duration_ms: 3.087125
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
# duration_ms 1918.2065

Error [ERR_MODULE_NOT_FOUND]: Cannot find package 'globals' imported from /Users/USER/.cache/hata-bench/copy/eslint.config.js
    at Object.getPackageJSONURL (node:internal/modules/package_json_reader:314:9)
    at packageResolve (node:internal/modules/esm/resolve:768:81)
    at moduleResolve (node:internal/modules/esm/resolve:855:18)
    at defaultResolve (node:internal/modules/esm/resolve:985:11)
    at #cachedDefaultResolve (node:internal/modules/esm/loader:731:20)
    at ModuleLoader.resolve (node:internal/modules/esm/loader:708:38)
    at ModuleLoader.getModuleJobForImport (node:internal/modules/esm/loader:310:38)
    at ModuleJob._link (node:internal/modules/esm/module_job:182:49)

To get access to the TypeScript compiler, [34mtsc[0m, from the command line either:

- Use [1mnpm install typescript[0m to first add TypeScript to your project [1mbefore[0m using npx
- Use [1myarn[0m to avoid accidentally running code from un-installed packages
```

</details>

**10. Bash**

```
npm test 2>&1 | grep -B3 -A25 "^not ok\|    not ok" | head -60
```

<details><summary>its answer</summary>

```
#     at async asyncRunEntryPointWithESMLoader (node:internal/modules/run_main:117:5)
# Node.js v22.22.2
# Subtest: tests/command.envPrefix.test.js
not ok 27 - tests/command.envPrefix.test.js
  ---
  duration_ms: 42.707833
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
      duration_ms: 0.859042
      type: 'test'
      ...
    # Subtest: when error called with no exitCode then process.exit(1)
    ok 2 - when error called with no exitCode then process.exit(1)
      ---
      duration_ms: 0.113917
      type: 'test'
      ...
    # Subtest: when error called with exitCode 2 then process.exit(2)
    ok 3 - when error called with exitCode 2 then process.exit(2)
```

</details>

> Probably a module-format issue in my test file; checking how the other tests import.

**11. Bash**

```
head -5 tests/command.addOption.test.js; node --test tests/command.envPrefix.test.js 2>&1 | grep -m5 -i "error\|require"
```

<details><summary>its answer</summary>

```
head: tests/command.addOption.test.js: No such file or directory
# const { test, describe, afterEach } = require('node:test');
# ReferenceError: require is not defined in ES module scope, you can use import instead
  error: 'test failed'
```

</details>

**12. Bash**

```
f=tests/command.envPrefix.test.js && sed -i '' -e "1,3c\\
import { test, describe, afterEach } from 'node:test';\\
import assert from 'node:assert';\\
import * as commander from '../index.js';" $f && head -5 $f && npm test 2>&1 | grep -E "^# (pass|fail)"
```

<details><summary>its answer</summary>

```
import { test, describe, afterEach } from 'node:test';
import assert from 'node:assert';
import * as commander from '../index.js';

describe('.envPrefix()', () => {
# pass 1434
# fail 0
```

</details>

> `Command.envPrefix(prefix)` is in, and the full suite passes: 1434 tests, 0 failures. I couldn't run eslint or `tsc`: eslint is missing its `globals` package and `tsc` isn't installed here.
>
> - **Behaviour:**
>   - **Variable name:** `program.envPrefix('MYAPP')` makes every option with a long flag read `MYAPP_<LONG_NAME>`. Dashes become underscores and the name is uppercased, so `--dry-run` reads `MYAPP_DRY_RUN`.
>   - **Precedence and `.env()`:** it follows `.env()` rules: the command line beats the variable, the variable beats a default, and a boolean flag is set when its variable is defined. An option with its own `.env()` keeps that variable, and short-only options are ignored.
>   - **Order and chaining:** it covers options added before or after the call and returns the command.
> - **Help and errors:** help shows `(env: MYAPP_DRY_RUN)` for prefixed options. The "invalid value from env" error and the "cannot be used with" conflict error name the effective variable.
> - **Code changes:**
>   - **`lib/command.js`:** adds `envPrefix()` and always registers the env listener, since an option can gain its variable later.
>   - **`lib/option.js`:** adds `prefixedEnvVar` and `effectiveEnvVar()`.
>   - **`lib/help.js`:** uses `effectiveEnvVar()` for the `(env: …)` text.
>   - **`typings/index.d.ts`:** adds the `envPrefix` declaration.
> - **Tests:** `tests/command.envPrefix.test.js` covers options added before and after, chaining, command line over variable over default, an option's own `.env()`, short-only options, and the help text.
> - **Not inherited:** the prefix applies only to the command it's set on, so subcommands don't pick it up.
> - **Shared `Option` objects:** the prefixed variable is stored on the `Option` itself. If you add one `Option` object to two commands with different prefixes, the last one added wins.

## What the check said

```
ORCE_COLOR=true then returns true
        ok 1 - when FORCE_COLOR=true then returns true
          ---
          duration_ms: 0.108166
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=false then returns false
        ok 2 - when FORCE_COLOR=false then returns false
          ---
          duration_ms: 0.044833
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=0 then returns false
        ok 3 - when FORCE_COLOR=0 then returns false
          ---
          duration_ms: 0.176792
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=1 then returns true
        ok 4 - when FORCE_COLOR=1 then returns true
          ---
          duration_ms: 0.1575
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=2 then returns true
        ok 5 - when FORCE_COLOR=2 then returns true
          ---
          duration_ms: 0.049375
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=3 then returns true
        ok 6 - when FORCE_COLOR=3 then returns true
          ---
          duration_ms: 0.046959
          type: 'test'
          ...
        1..6
    ok 7 - FORCE_COLOR environment variable tests
      ---
      duration_ms: 0.779584
      type: 'suite'
      ...
    1..7
ok 147 - internal useColor environment variable support
  ---
  duration_ms: 2.719208
  type: 'suite'
  ...
1..147
# tests 1444
# suites 192
# pass 1444
# fail 0
# cancelled 0
# skipped 0
# todo 0
# duration_ms 1652.367292
```

## What it changed

```diff
diff --git a/lib/command.js b/lib/command.js
index c57ea3a..119d33e 100644
--- a/lib/command.js
+++ b/lib/command.js
@@ -56,6 +56,7 @@ export class Command extends EventEmitter {
     /** @type {(boolean | string)} */
     this._showHelpAfterError = false;
     this._showSuggestionAfterError = true;
+    this._envPrefix = undefined;
     this._savedState = null; // used in save/restoreStateBeforeParse
 
     // see configureOutput() for docs
@@ -713,16 +714,41 @@ Expecting one of '${allowedValues.join("', '")}'`);
       handleOptionValue(val, invalidValueMessage, 'cli');
     });
 
-    if (option.envVar) {
-      this.on('optionEnv:' + oname, (val) => {
-        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
-        handleOptionValue(val, invalidValueMessage, 'env');
-      });
-    }
+    this._applyEnvPrefix(option);
+    this.on('optionEnv:' + oname, (val) => {
+      const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.effectiveEnvVar()}' is invalid.`;
+      handleOptionValue(val, invalidValueMessage, 'env');
+    });
 
     return this;
   }
 
+  /**
+   * Read options that have a long flag and no `.env()` of their own from
+   * environment variables named `${prefix}_${LONG_NAME}`.
+   *
+   * @param {string} prefix
+   * @return {Command} `this` command for chaining
+   */
+  envPrefix(prefix) {
+    this._envPrefix = prefix;
+    this.options.forEach((option) => this._applyEnvPrefix(option));
+    return this;
+  }
+
+  /**
+   * @param {Option} option
+   * @private
+   */
+  _applyEnvPrefix(option) {
+    if (this._envPrefix === undefined || !option.long) {
+      option.prefixedEnvVar = undefined;
+      return;
+    }
+    const name = option.long.replace(/^--/, '').replace(/-/g, '_');
+    option.prefixedEnvVar = `${this._envPrefix}_${name}`.toUpperCase();
+  }
+
   /**
    * Internal implementation shared by .option() and .requiredOption()
    *
@@ -1977,7 +2003,8 @@ Expecting one of '${allowedValues.join("', '")}'`);
    */
   _parseOptionsEnv() {
     this.options.forEach((option) => {
-      if (option.envVar && option.envVar in process.env) {
+      const envVar = option.effectiveEnvVar();
+      if (envVar && envVar in process.env) {
         const optionKey = option.attributeName();
         // Priority check. Do not overwrite cli or options from unknown source (client-code).
         if (
@@ -1989,7 +2016,7 @@ Expecting one of '${allowedValues.join("', '")}'`);
           if (option.required || option.optional) {
             // option can take a value
             // keep very simple, optional always takes value
-            this.emit(`optionEnv:${option.name()}`, process.env[option.envVar]);
+            this.emit(`optionEnv:${option.name()}`, process.env[envVar]);
           } else {
             // boolean
             // keep very simple, only care that envVar defined and not the value
@@ -2107,7 +2134,7 @@ Expecting one of '${allowedValues.join("', '")}'`);
       const optionKey = bestOption.attributeName();
       const source = this.getOptionValueSource(optionKey);
       if (source === 'env') {
-        return `environment variable '${bestOption.envVar}'`;
+        return `environment variable '${bestOption.effectiveEnvVar()}'`;
       }
       return `option '${bestOption.flags}'`;
     };
diff --git a/lib/help.js b/lib/help.js
index d39a587..0f3144d 100644
--- a/lib/help.js
+++ b/lib/help.js
@@ -353,8 +353,9 @@ export class Help {
     if (option.presetArg !== undefined && option.optional) {
       extraInfo.push(`preset: ${JSON.stringify(option.presetArg)}`);
     }
-    if (option.envVar !== undefined) {
-      extraInfo.push(`env: ${option.envVar}`);
+    const envVar = option.effectiveEnvVar?.() ?? option.envVar;
+    if (envVar !== undefined) {
+      extraInfo.push(`env: ${envVar}`);
     }
     if (extraInfo.length > 0) {
       const extraDescription = `(${extraInfo.join(', ')})`;
diff --git a/lib/option.js b/lib/option.js
index ff8886a..da28cf5 100644
--- a/lib/option.js
+++ b/lib/option.js
@@ -28,6 +28,7 @@ export class Option {
     this.defaultValueDescription = undefined;
     this.presetArg = undefined;
     this.envVar = undefined;
+    this.prefixedEnvVar = undefined; // set by Command.envPrefix()
     this.parseArg = undefined;
     this.hidden = false;
     this.argChoices = undefined;
@@ -107,6 +108,15 @@ export class Option {
     return this;
   }
 
+  /**
+   * Environment variable in effect: own `.env()` or else from `.envPrefix()`.
+   *
+   * @return {string | undefined}
+   */
+  effectiveEnvVar() {
+    return this.envVar ?? this.prefixedEnvVar;
+  }
+
   /**
    * Set environment variable to check for option value.
    *
diff --git a/tests/command.envPrefix.test.js b/tests/command.envPrefix.test.js
new file mode 100644
index 0000000..27ccb61
--- /dev/null
+++ b/tests/command.envPrefix.test.js
@@ -0,0 +1,59 @@
+import { test, describe, afterEach } from 'node:test';
+import assert from 'node:assert';
+import * as commander from '../index.js';
+
+describe('.envPrefix()', () => {
+  afterEach(() => {
+    for (const k of ['MYAPP_DRY_RUN', 'MYAPP_PORT', 'MYAPP_QUIET', 'OTHER'])
+      delete process.env[k];
+  });
+
+  test('reads options added before and after, returns this', () => {
+    const program = new commander.Command();
+    program.option('--port <n>');
+    assert.strictEqual(program.envPrefix('MYAPP'), program);
+    program.option('--dry-run');
+    process.env.MYAPP_PORT = '80';
+    process.env.MYAPP_DRY_RUN = '';
+    program.parse([], { from: 'user' });
+    assert.strictEqual(program.opts().port, '80');
+    assert.strictEqual(program.opts().dryRun, true);
+    assert.strictEqual(program.getOptionValueSource('port'), 'env');
+  });
+
+  test('cli beats env, env beats default', () => {
+    const program = new commander.Command().envPrefix('MYAPP');
+    program.option('--port <n>', '', 'def');
+    process.env.MYAPP_PORT = '80';
+    program.parse([], { from: 'user' });
+    assert.strictEqual(program.opts().port, '80');
+    const p2 = new commander.Command().envPrefix('MYAPP');
+    p2.option('--port <n>', '', 'def');
+    p2.parse(['--port', '1'], { from: 'user' });
+    assert.strictEqual(p2.opts().port, '1');
+  });
+
+  test('own env() wins, short-only ignored', () => {
+    process.env.MYAPP_PORT = '80';
+    process.env.OTHER = '99';
+    process.env.MYAPP_QUIET = '1';
+    const program = new commander.Command().envPrefix('MYAPP');
+    program
+      .addOption(new commander.Option('--port <n>').env('OTHER'))
+      .option('-q');
+    program.parse([], { from: 'user' });
+    assert.strictEqual(program.opts().port, '99');
+    assert.strictEqual(program.opts().q, undefined);
+  });
+
+  test('help shows variable', () => {
+    const program = new commander.Command().envPrefix('MYAPP');
+    program.option('--dry-run', 'dry');
+    program.addOption(new commander.Option('--port <n>').env('OTHER'));
+    program.option('-q');
+    const help = program.helpInformation();
+    assert.match(help, /dry \(env: MYAPP_DRY_RUN\)/);
+    assert.match(help, /\(env: OTHER\)/);
+    assert.doesNotMatch(help, /MYAPP_Q/);
+  });
+});
diff --git a/typings/index.d.ts b/typings/index.d.ts
index 1b33aaa..20dc647 100644
--- a/typings/index.d.ts
+++ b/typings/index.d.ts
@@ -597,6 +597,12 @@ export class Command {
    */
   copyInheritedSettings(sourceCommand: Command): this;
 
+  /**
+   * Read options with a long flag and no `.env()` from environment variables
+   * named `${prefix}_${LONG_NAME}`, e.g. `--dry-run` reads `MYAPP_DRY_RUN`.
+   */
+  envPrefix(prefix: string): this;
+
   /**
    * Display the help or a custom message after an error occurs.
    */
```
