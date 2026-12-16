# `dev-commander-feature` Claude Code alone, run 3

**Done** · $0.153 as Claude Code reports it · 49 s · 9 requests · price in tokens 90k

The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), [claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).

## The task

```
This is the source of Commander.js, the command-line parser for Node; its tests run with `node --test`. Add `Command.envPrefix(prefix)`. After `program.envPrefix('MYAPP')`, every option of that command that has a long flag and no environment variable of its own (`.env()`) is read from the variable named by the prefix, an underscore and the option's long name without its dashes, in capitals, with dashes turned into underscores: `--dry-run` reads `MYAPP_DRY_RUN`, `--port <n>` reads `MYAPP_PORT`. It works just as `.env()` does: the command line wins over the variable, the variable wins over a default, a boolean flag is set when its variable is defined. An option's own `.env()` keeps its own variable; an option with only a short flag is not read. It covers options added before and after the call, returns the command for chaining, and the help of such an option shows its variable as `(env: MYAPP_DRY_RUN)`, the way it shows one of `.env()`. Add tests of your own and run the whole suite.
```

## What it did

**1. Grep**

```
{
 "pattern": "envVar|_env|\\benv\\b",
 "path": "/Users/USER/.cache/hata-bench/copy/lib",
 "output_mode": "content"
}
```

<details><summary>its answer</summary>

```
lib/command.js:40:    this._optionValueSources = {}; // default, env, cli etc
lib/command.js:354:   * program.arguments('<cmd> [env]');
lib/command.js:682:    // handler for cli and env supplied values
lib/command.js:716:    if (option.envVar) {
lib/command.js:718:        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
lib/command.js:719:        handleOptionValue(val, invalidValueMessage, 'env');
lib/command.js:940:   * @param {string} source - expected values are default/config/env/cli/implied
lib/command.js:956:   * Expected values are default | config | env | cli | implied
lib/command.js:968:   * Expected values are default | config | env | cli | implied
lib/command.js:1564:    this._parseOptionsEnv(); // after cli, so parseArg not called on both cli and env
lib/command.js:1980:      if (option.envVar && option.envVar in process.env) {
lib/command.js:1985:          ['default', 'config', 'env'].includes(
lib/command.js:1992:            this.emit(`optionEnv:${option.name()}`, process.env[option.envVar]);
lib/command.js:1995:            // keep very simple, only care that envVar defined and not the value
lib/command.js:2109:      if (source === 'env') {
lib/command.js:2110:        return `environment variable '${bestOption.envVar}'`;
lib/command.js:2795:    process.env.NO_COLOR ||
lib/command.js:2796:    process.env.FORCE_COLOR === '0' ||
lib/command.js:2797:    process.env.FORCE_COLOR === 'false'
lib/command.js:2800:  if (process.env.FORCE_COLOR || process.env.CLICOLOR_FORCE !== undefined)
lib/help.js:341:      // but show true/false for boolean option as may be for hand-rolled env or config processing.
lib/help.js:356:    if (option.envVar !== undefined) {
lib/help.js:357:      extraInfo.push(`env: ${option.envVar}`);
lib/option.js:30:    this.envVar = undefined;
lib/option.js:114:   * undefined, or the source of the current value is 'default' or 'config' or 'env'.
lib/option.js:120:  env(name) {
lib/option.js:121:    this.envVar = name;
```

</details>

**2. Read**

```
{
 "file_path": "/Users/USER/.cache/hata-bench/copy/lib/command.js",
 "offset": 705,
 "limit": 30
}
```

<details><summary>its answer</summary>

```
705	          val = ''; // not normal, parseArg might have failed or be a mock function for testing
706	        }
707	      }
708	      this.setOptionValueWithSource(name, val, valueSource);
709	    };
710	
711	    this.on('option:' + oname, (val) => {
712	      const invalidValueMessage = `error: option '${option.flags}' argument '${val}' is invalid.`;
713	      handleOptionValue(val, invalidValueMessage, 'cli');
714	    });
715	
716	    if (option.envVar) {
717	      this.on('optionEnv:' + oname, (val) => {
718	        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
719	        handleOptionValue(val, invalidValueMessage, 'env');
720	      });
721	    }
722	
723	    return this;
724	  }
725	
726	  /**
727	   * Internal implementation shared by .option() and .requiredOption()
728	   *
729	   * @return {Command} `this` command for chaining
730	   * @private
731	   */
732	  _optionEx(config, flags, description, fn, defaultValue) {
733	    if (typeof flags === 'object' && flags instanceof Option) {
734	      throw new Error(
```

</details>

**3. Read**

```
{
 "file_path": "/Users/USER/.cache/hata-bench/copy/lib/command.js",
 "offset": 1970,
 "limit": 40
}
```

<details><summary>its answer</summary>

```
1970	  }
1971	
1972	  /**
1973	   * Apply any option related environment variables, if option does
1974	   * not have a value from cli or client code.
1975	   *
1976	   * @private
1977	   */
1978	  _parseOptionsEnv() {
1979	    this.options.forEach((option) => {
1980	      if (option.envVar && option.envVar in process.env) {
1981	        const optionKey = option.attributeName();
1982	        // Priority check. Do not overwrite cli or options from unknown source (client-code).
1983	        if (
1984	          this.getOptionValue(optionKey) === undefined ||
1985	          ['default', 'config', 'env'].includes(
1986	            this.getOptionValueSource(optionKey),
1987	          )
1988	        ) {
1989	          if (option.required || option.optional) {
1990	            // option can take a value
1991	            // keep very simple, optional always takes value
1992	            this.emit(`optionEnv:${option.name()}`, process.env[option.envVar]);
1993	          } else {
1994	            // boolean
1995	            // keep very simple, only care that envVar defined and not the value
1996	            this.emit(`optionEnv:${option.name()}`);
1997	          }
1998	        }
1999	      }
2000	    });
2001	  }
2002	
2003	  /**
2004	   * Apply any implied option values, if option is undefined or default value.
2005	   *
2006	   * @private
2007	   */
2008	  _parseOptionsImplied() {
2009	    const dualHelper = new DualOptions(this.options);
```

</details>

**4. Read**

```
{
 "file_path": "/Users/USER/.cache/hata-bench/copy/lib/command.js",
 "offset": 2095,
 "limit": 25
}
```

<details><summary>its answer</summary>

```
2095	        negativeOption &&
2096	        ((negativeOption.presetArg === undefined && optionValue === false) ||
2097	          (negativeOption.presetArg !== undefined &&
2098	            optionValue === negativeOption.presetArg))
2099	      ) {
2100	        return negativeOption;
2101	      }
2102	      return positiveOption || option;
2103	    };
2104	
2105	    const getErrorMessage = (option) => {
2106	      const bestOption = findBestOptionFromValue(option);
2107	      const optionKey = bestOption.attributeName();
2108	      const source = this.getOptionValueSource(optionKey);
2109	      if (source === 'env') {
2110	        return `environment variable '${bestOption.envVar}'`;
2111	      }
2112	      return `option '${bestOption.flags}'`;
2113	    };
2114	
2115	    const message = `error: ${getErrorMessage(option)} cannot be used with ${getErrorMessage(conflictingOption)}`;
2116	    this.error(message, { code: 'commander.conflictingOption' });
2117	  }
2118	
2119	  /**
```

</details>

**5. Read**

```
{
 "file_path": "/Users/USER/.cache/hata-bench/copy/lib/help.js",
 "offset": 325,
 "limit": 40
}
```

<details><summary>its answer</summary>

```
325	   *
326	   * @param {Option} option
327	   * @return {string}
328	   */
329	
330	  optionDescription(option) {
331	    const extraInfo = [];
332	
333	    if (option.argChoices) {
334	      extraInfo.push(
335	        // use stringify to match the display of the default value
336	        `choices: ${option.argChoices.map((choice) => JSON.stringify(choice)).join(', ')}`,
337	      );
338	    }
339	    if (option.defaultValue !== undefined) {
340	      // default for boolean and negated more for programmer than end user,
341	      // but show true/false for boolean option as may be for hand-rolled env or config processing.
342	      const showDefault =
343	        option.required ||
344	        option.optional ||
345	        (option.isBoolean() && typeof option.defaultValue === 'boolean');
346	      if (showDefault) {
347	        extraInfo.push(
348	          `default: ${option.defaultValueDescription || JSON.stringify(option.defaultValue)}`,
349	        );
350	      }
351	    }
352	    // preset for boolean and negated are more for programmer than end user
353	    if (option.presetArg !== undefined && option.optional) {
354	      extraInfo.push(`preset: ${JSON.stringify(option.presetArg)}`);
355	    }
356	    if (option.envVar !== undefined) {
357	      extraInfo.push(`env: ${option.envVar}`);
358	    }
359	    if (extraInfo.length > 0) {
360	      const extraDescription = `(${extraInfo.join(', ')})`;
361	      if (option.description) {
362	        return `${option.description} ${extraDescription}`;
363	      }
364	      return extraDescription;
```

</details>

**6. Grep**

```
{
 "pattern": "optionDescription|envVar",
 "path": "/Users/USER/.cache/hata-bench/copy",
 "glob": "{lib,typings}/*",
 "output_mode": "content"
}
```

<details><summary>its answer</summary>

```
lib/command.js:716:    if (option.envVar) {
lib/command.js:718:        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
lib/command.js:1980:      if (option.envVar && option.envVar in process.env) {
lib/command.js:1992:            this.emit(`optionEnv:${option.name()}`, process.env[option.envVar]);
lib/command.js:1995:            // keep very simple, only care that envVar defined and not the value
lib/command.js:2110:        return `environment variable '${bestOption.envVar}'`;
lib/help.js:330:  optionDescription(option) {
lib/help.js:356:    if (option.envVar !== undefined) {
lib/help.js:357:      extraInfo.push(`env: ${option.envVar}`);
lib/help.js:495:          helper.styleOptionDescription(helper.optionDescription(option)),
lib/help.js:507:            helper.styleOptionDescription(helper.optionDescription(option)),
lib/option.js:30:    this.envVar = undefined;
lib/option.js:121:    this.envVar = name;
typings/index.d.ts:108:  envVar?: string;
typings/index.d.ts:238:  optionDescription(option: Option): string;
typings/index.test-d.ts:590:expectType<string>(helper.optionDescription(helperOption));
typings/index.test-d.ts:682:expectType<string | undefined>(baseOption.envVar);
```

</details>

**7. Bash**

```
grep -n "  addOption(option) {" -A12 lib/command.js && grep -n "_optionValueSources = {}" lib/command.js && grep -n "  env(name)" -B8 typings/index.d.ts | head -5; grep -n "  copyInheritedSettings" -B3 lib/command.js | head; grep -n "  version(str" -B3 typings/index.d.ts | head
```

<details><summary>its answer</summary>

```
671:  addOption(option) {
672-    this._registerOption(option);
673-
674-    const oname = option.name();
675-    const name = option.attributeName();
676-
677-    // store default value
678-    if (option.defaultValue !== undefined) {
679-      this.setOptionValueWithSource(name, option.defaultValue, 'default');
680-    }
681-
682-    // handler for cli and env supplied values
683-    const handleOptionValue = (val, invalidValueMessage, valueSource) => {
40:    this._optionValueSources = {}; // default, env, cli etc
97-   * @param {Command} sourceCommand
98-   * @return {Command} `this` command for chaining
99-   */
100:  copyInheritedSettings(sourceCommand) {
390-   *
391-   * You can optionally supply the  flags and description to override the defaults.
392-   */
393:  version(str: string, flags?: string, description?: string): this;
```

</details>

**8. Bash**

```
python3 - <<'E'
p='lib/command.js'
s=open(p).read()
s=s.replace("""    this._optionValueSources = {}; // default, env, cli etc
""","""    this._optionValueSources = {}; // default, env, cli etc
    this._envPrefix = undefined;
""",1)
s=s.replace("""  addOption(option) {
    this._registerOption(option);
""","""  addOption(option) {
    this._registerOption(option);
    this._applyEnvPrefix(option);
""",1)
s=s.replace("""    if (option.envVar) {
      this.on('optionEnv:' + oname, (val) => {""","""    {
      this.on('optionEnv:' + oname, (val) => {""",1)
s=s.replace("""  /**
   * Internal implementation shared by .option() and .requiredOption()""","""  /**
   * Read options that have a long flag, and no environment variable of their
   * own, from `PREFIX_LONG_NAME` environment variables.
   *
   * @param {string} prefix
   * @return {Command} `this` command for chaining
   */
  envPrefix(prefix) {
    this._envPrefix = prefix;
    this.options.forEach((option) => this._applyEnvPrefix(option));
    return this;
  }

  /**
   * @param {Option} option
   * @private
   */
  _applyEnvPrefix(option) {
    if (this._envPrefix === undefined || !option.long) return;
    if (option.envVar !== undefined && !option._envFromPrefix) return;
    option.envVar = `${this._envPrefix}_${option.long
      .replace(/^--/, '')
      .replace(/-/g, '_')
      .toUpperCase()}`;
    option._envFromPrefix = true;
  }

  /**
   * Internal implementation shared by .option() and .requiredOption()""",1)
… (417 more characters in transcript.jsonl)
```

<details><summary>its answer</summary>

```
387-   *
388-   * This method auto-registers the "-V, --version" flag
389-   * which will print the version number when passed.
390-   *
391-   * You can optionally supply the  flags and description to override the defaults.
392-   */
393:  version(str: string, flags?: string, description?: string): this;
394-  /**
395-   * Get the program version.
396-   */
397:  version(): string | undefined;
--
699-
700-  /**
701-   * Add a prepared Option.
702-   *
703-   * See .option() and .requiredOption() for creating and attaching an option in a single call.
704-   */
705:  addOption(option: Option): this;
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

  /**
```

</details>

**9. Bash**

```
python3 - <<'E'
p='lib/option.js'
s=open(p).read()
s=s.replace("    this.envVar = name;\n","    this.envVar = name;\n    this._envFromPrefix = false;\n",1)
open(p,'w').write(s)
p='typings/index.d.ts'
s=open(p).read()
s=s.replace("""  /**
   * Add a prepared Option.""","""  /**
   * Read options with a long flag and no `.env()` of their own from
   * `PREFIX_LONG_NAME` environment variables.
   */
  envPrefix(prefix: string): this;

  /**
   * Add a prepared Option.""",1)
open(p,'w').write(s)
p='lib/command.js'
s=open(p).read()
s=s.replace("""    {
      this.on('optionEnv:' + oname, (val) => {
        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
        handleOptionValue(val, invalidValueMessage, 'env');
      });
    }
""","""    this.on('optionEnv:' + oname, (val) => {
      const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
      handleOptionValue(val, invalidValueMessage, 'env');
    });
""",1)
open(p,'w').write(s)
E
cat > tests/command.envPrefix.test.js <<'E'
const { test } = require('node:test');
const assert = require('node:assert');
const { Command } = require('../');

function make(env, args, setup) {
  const saved = { ...process.env };
  Object.assign(process.env, env);
  try {
    const program = new Command().exitOverride();
    program.envPrefix('MYAPP');
    program.option('--dry-run').option('--port <n>').option('-s').optio
… (1532 more characters in transcript.jsonl)
```

<details><summary>its answer</summary>

```
duration_ms: 4.174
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
# duration_ms 2721.3295

- Use [1mnpm install typescript[0m to first add TypeScript to your project [1mbefore[0m using npx
- Use [1myarn[0m to avoid accidentally running code from un-installed packages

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

> Checking the one failing test in the full suite.

**10. Bash**

```
node --test 2>&1 | grep -B5 -A25 "^not ok\|# Subtest.*\n*not ok" | head -60; git stash -q; node --test 2>&1 | grep -E "^# (pass|fail)"; git stash pop -q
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
  duration_ms: 53.170208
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
      duration_ms: 0.879417
      type: 'test'
      ...
    # Subtest: when error called with no exitCode then process.exit(1)
    ok 2 - when error called with no exitCode then process.exit(1)
      ---
      duration_ms: 0.1145
      type: 'test'
      ...
    # Subtest: when error called with exitCode 2 then process.exit(2)
    ok 3 - when error called with exitCode 2 then process.exit(2)
# pass 1430
# fail 1
```

</details>

**11. Bash**

```
git status --short; node --test tests/command.envPrefix.test.js 2>&1 | grep -E "Error|error|expected|actual" | head
```

<details><summary>its answer</summary>

```
M lib/command.js
 M lib/option.js
 M typings/index.d.ts
?? tests/command.envPrefix.test.js
# ReferenceError: require is not defined in ES module scope, you can use import instead
  error: 'test failed'
```

</details>

> ESM package; convert my test to import syntax.

**12. Bash**

```
head -5 tests/command.action.test.js | head -5; python3 - <<'E'
p='tests/command.envPrefix.test.js'
s=open(p).read()
s=s.replace("""const { test } = require('node:test');
const assert = require('node:assert');
const { Command } = require('../');""","""import { test } from 'node:test';
import assert from 'node:assert';
import { Command, Option } from '../index.js';""")
s=s.replace("new (require('../').Option)","new Option")
open(p,'w').write(s)
E
ls index.js; node --test 2>&1 | grep -E "^# (pass|fail)"
```

<details><summary>its answer</summary>

```
import * as commander from '../index.js';
import { createTestCommand } from './testHelpers.js';
import { test, describe } from 'node:test';
import assert from 'node:assert/strict';

index.js
# pass 1434
# fail 0
```

</details>

> `Command.envPrefix(prefix)` is added, and the full suite passes (1434 tests, 0 failures), including 4 new ones in `tests/command.envPrefix.test.js`. I couldn't run the TypeScript check or the linter: `tsc` isn't installed and ESLint is missing the `globals` package.
>
> - **Prefix handling:** `envPrefix` stores the prefix and sets each option's `envVar` to `PREFIX_LONG_NAME`. It does this for options already on the command and for ones added afterwards.
> - **Skipped options:** An option with its own `.env()` keeps that variable, and a short-flag-only option is skipped.
> - **Existing env code:** Commander's existing env code reads `option.envVar`, so precedence, boolean handling and the `(env: MYAPP_DRY_RUN)` help text work as they do for `.env()`.
> - **Listener change:** I had to make the env listener register for every option. Before, it only registered when `envVar` was set at the moment the option was added, which would have missed options added before `envPrefix`.
> - **Re-calling `envPrefix`:** Calling it again with a new prefix updates the variables it set earlier. It leaves alone any set with `.env()`.
> - **Typings:** I added the declaration to `typings/index.d.ts`.
>
> I didn't make subcommands inherit the prefix, since you only asked for it on the command it's called on.
>
> The change is in `lib/command.js` (plus small edits in `lib/option.js` and the typings).

## What the check said

```
RCE_COLOR=true then returns true
        ok 1 - when FORCE_COLOR=true then returns true
          ---
          duration_ms: 0.114292
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=false then returns false
        ok 2 - when FORCE_COLOR=false then returns false
          ---
          duration_ms: 0.044791
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=0 then returns false
        ok 3 - when FORCE_COLOR=0 then returns false
          ---
          duration_ms: 0.178125
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=1 then returns true
        ok 4 - when FORCE_COLOR=1 then returns true
          ---
          duration_ms: 0.16075
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=2 then returns true
        ok 5 - when FORCE_COLOR=2 then returns true
          ---
          duration_ms: 0.054042
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=3 then returns true
        ok 6 - when FORCE_COLOR=3 then returns true
          ---
          duration_ms: 0.044541
          type: 'test'
          ...
        1..6
    ok 7 - FORCE_COLOR environment variable tests
      ---
      duration_ms: 0.798792
      type: 'suite'
      ...
    1..7
ok 150 - internal useColor environment variable support
  ---
  duration_ms: 3.002209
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
# duration_ms 1845.231459
```

## What it changed

```diff
diff --git a/lib/command.js b/lib/command.js
index c57ea3a..89cb7bf 100644
--- a/lib/command.js
+++ b/lib/command.js
@@ -38,6 +38,7 @@ export class Command extends EventEmitter {
     this._name = name || '';
     this._optionValues = {};
     this._optionValueSources = {}; // default, env, cli etc
+    this._envPrefix = undefined;
     this._storeOptionsAsProperties = false;
     this._actionHandler = null;
     this._executableHandler = false;
@@ -670,6 +671,7 @@ Expecting one of '${allowedValues.join("', '")}'`);
    */
   addOption(option) {
     this._registerOption(option);
+    this._applyEnvPrefix(option);
 
     const oname = option.name();
     const name = option.attributeName();
@@ -713,16 +715,41 @@ Expecting one of '${allowedValues.join("', '")}'`);
       handleOptionValue(val, invalidValueMessage, 'cli');
     });
 
-    if (option.envVar) {
-      this.on('optionEnv:' + oname, (val) => {
-        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
-        handleOptionValue(val, invalidValueMessage, 'env');
-      });
-    }
+    this.on('optionEnv:' + oname, (val) => {
+      const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
+      handleOptionValue(val, invalidValueMessage, 'env');
+    });
+
+    return this;
+  }
 
+  /**
+   * Read options that have a long flag, and no environment variable of their
+   * own, from `PREFIX_LONG_NAME` environment variables.
+   *
+   * @param {string} prefix
+   * @return {Command} `this` command for chaining
+   */
+  envPrefix(prefix) {
+    this._envPrefix = prefix;
+    this.options.forEach((option) => this._applyEnvPrefix(option));
     return this;
   }
 
+  /**
+   * @param {Option} option
+   * @private
+   */
+  _applyEnvPrefix(option) {
+    if (this._envPrefix === undefined || !option.long) return;
+    if (option.envVar !== undefined && !option._envFromPrefix) return;
+    option.envVar = `${this._envPrefix}_${option.long
+      .replace(/^--/, '')
+      .replace(/-/g, '_')
+      .toUpperCase()}`;
+    option._envFromPrefix = true;
+  }
+
   /**
    * Internal implementation shared by .option() and .requiredOption()
    *
diff --git a/lib/option.js b/lib/option.js
index ff8886a..174633c 100644
--- a/lib/option.js
+++ b/lib/option.js
@@ -119,6 +119,7 @@ export class Option {
 
   env(name) {
     this.envVar = name;
+    this._envFromPrefix = false;
     return this;
   }
 
diff --git a/tests/command.envPrefix.test.js b/tests/command.envPrefix.test.js
new file mode 100644
index 0000000..11a4ce4
--- /dev/null
+++ b/tests/command.envPrefix.test.js
@@ -0,0 +1,50 @@
+import { test } from 'node:test';
+import assert from 'node:assert';
+import { Command, Option } from '../index.js';
+
+function make(env, args, setup) {
+  const saved = { ...process.env };
+  Object.assign(process.env, env);
+  try {
+    const program = new Command().exitOverride();
+    program.envPrefix('MYAPP');
+    program.option('--dry-run').option('--port <n>').option('-s').option('-x, --own <v>', '', 'd');
+    if (setup) setup(program);
+    program.parse(args, { from: 'user' });
+    return program;
+  } finally {
+    for (const k of Object.keys(process.env)) if (!(k in saved)) delete process.env[k];
+  }
+}
+
+test('reads prefixed variables', () => {
+  const p = make({ MYAPP_DRY_RUN: '', MYAPP_PORT: '80' }, []);
+  assert.strictEqual(p.opts().dryRun, true);
+  assert.strictEqual(p.opts().port, '80');
+  assert.strictEqual(p.getOptionValueSource('port'), 'env');
+});
+
+test('cli wins, env beats default', () => {
+  const p = make({ MYAPP_PORT: '80', MYAPP_OWN: 'e' }, ['--port', '1']);
+  assert.strictEqual(p.opts().port, '1');
+  assert.strictEqual(p.opts().own, 'e');
+});
+
+test('own env() kept, short-only ignored', () => {
+  const p = make({ MYAPP_S: '1', MYAPP_PORT: '2', OTHER: '3' }, [], (c) =>
+    c.addOption(new Option('--other <v>').env('OTHER')),
+  );
+  assert.strictEqual(p.opts().s, undefined);
+  assert.strictEqual(p.opts().other, '3');
+  assert.strictEqual(p.opts().port, '2');
+});
+
+test('options added after the call, chaining and help', () => {
+  const c = new Command();
+  assert.strictEqual(c.envPrefix('A'), c);
+  c.option('--late-opt <v>');
+  const early = new Command().option('--early-opt');
+  early.envPrefix('B');
+  assert.match(c.helpInformation(), /\(env: A_LATE_OPT\)/);
+  assert.match(early.helpInformation(), /\(env: B_EARLY_OPT\)/);
+});
diff --git a/typings/index.d.ts b/typings/index.d.ts
index 1b33aaa..43bd578 100644
--- a/typings/index.d.ts
+++ b/typings/index.d.ts
@@ -697,6 +697,12 @@ export class Command {
 
   createOption(flags: string, description?: string): Option;
 
+  /**
+   * Read options with a long flag and no `.env()` of their own from
+   * `PREFIX_LONG_NAME` environment variables.
+   */
+  envPrefix(prefix: string): this;
+
   /**
    * Add a prepared Option.
    *
```
