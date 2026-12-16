# `dev-commander-feature` Claude Code alone, run 1

**Done** · $0.164 as Claude Code reports it · 46 s · 9 requests · price in tokens 95k

The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), [claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).

## The task

```
This is the source of Commander.js, the command-line parser for Node; its tests run with `node --test`. Add `Command.envPrefix(prefix)`. After `program.envPrefix('MYAPP')`, every option of that command that has a long flag and no environment variable of its own (`.env()`) is read from the variable named by the prefix, an underscore and the option's long name without its dashes, in capitals, with dashes turned into underscores: `--dry-run` reads `MYAPP_DRY_RUN`, `--port <n>` reads `MYAPP_PORT`. It works just as `.env()` does: the command line wins over the variable, the variable wins over a default, a boolean flag is set when its variable is defined. An option's own `.env()` keeps its own variable; an option with only a short flag is not read. It covers options added before and after the call, returns the command for chaining, and the help of such an option shows its variable as `(env: MYAPP_DRY_RUN)`, the way it shows one of `.env()`. Add tests of your own and run the whole suite.
```

## What it did

**1. Grep**

```
{
 "pattern": "envVar|_envVar|\\.env\\(|envPrefix",
 "path": "/Users/USER/.cache/hata-bench/copy/lib",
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
lib/help.js:356:    if (option.envVar !== undefined) {
lib/help.js:357:      extraInfo.push(`env: ${option.envVar}`);
lib/option.js:30:    this.envVar = undefined;
lib/option.js:121:    this.envVar = name;
```

</details>

**2. Read**

```
{
 "file_path": "/Users/USER/.cache/hata-bench/copy/lib/command.js",
 "offset": 690,
 "limit": 80
}
```

<details><summary>its answer</summary>

```
690	      // custom processing
691	      const oldValue = this.getOptionValue(name);
692	      if (val !== null && option.parseArg) {
693	        val = this._callParseArg(option, val, oldValue, invalidValueMessage);
694	      } else if (val !== null && option.variadic) {
695	        val = option._collectValue(val, oldValue);
696	      }
697	
698	      // Fill-in appropriate missing values. Long winded but easy to follow.
699	      if (val == null) {
700	        if (option.negate) {
701	          val = false;
702	        } else if (option.isBoolean() || option.optional) {
703	          val = true;
704	        } else {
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
735	        'To add an Option object use addOption() instead of option() or requiredOption()',
736	      );
737	    }
738	    const option = this.createOption(flags, description);
739	    option.makeOptionMandatory(!!config.mandatory);
740	    if (typeof fn === 'function') {
741	      option.default(defaultValue).argParser(fn);
742	    } else if (fn instanceof RegExp) {
743	      // deprecated
744	      const regex = fn;
745	      fn = (val, def) => {
746	        const m = regex.exec(val);
747	        return m ? m[0] : def;
748	      };
749	      option.default(defaultValue).argParser(fn);
750	    } else {
751	      option.default(fn);
752	    }
753	
754	    return this.addOption(option);
755	  }
756	
757	  /**
758	   * Define option with `flags`, `descript
… (690 more characters in transcript.jsonl)
```

</details>

**3. Read**

```
{
 "file_path": "/Users/USER/.cache/hata-bench/copy/lib/command.js",
 "offset": 1965,
 "limit": 50
}
```

<details><summary>its answer</summary>

```
1965	    // exit handling
1966	    const config = errorOptions || {};
1967	    const exitCode = config.exitCode || 1;
1968	    const code = config.code || 'commander.error';
1969	    this._exit(exitCode, code, message);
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
2010	    const hasCustomOptionValue = (optionKey) => {
2011	      return (
2012	        this.getOptionValue(optionKey) !== undefined &&
2013	        !['default', 'implied'].includes(this.getOptionValueSource(optionKey))
2014	      );
```

</details>

**4. Read**

```
{
 "file_path": "/Users/USER/.cache/hata-bench/copy/lib/help.js",
 "offset": 335,
 "limit": 40
}
```

<details><summary>its answer</summary>

```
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
365	    }
366	
367	    return option.description;
368	  }
369	
370	  /**
371	   * Get the argument description to show in the list of arguments.
372	   *
373	   * @param {Argument} argument
374	   * @return {string}
```

</details>

**5. Grep**

```
{
 "pattern": "this\\._combineFlagAndOptionalValue = ",
 "path": "/Users/USER/.cache/hata-bench/copy/lib/command.js",
 "output_mode": "content"
}
```

<details><summary>its answer</summary>

```
49:    this._combineFlagAndOptionalValue = true;
818:    this._combineFlagAndOptionalValue = !!combine;
```

</details>

**6. Read**

```
{
 "file_path": "/Users/USER/.cache/hata-bench/copy/lib/option.js",
 "offset": 20,
 "limit": 12
}
```

<details><summary>its answer</summary>

```
20	    const optionFlags = splitOptionFlags(flags);
21	    this.short = optionFlags.shortFlag; // May be a short flag, undefined, or even a long flag (if option has two long flags).
22	    this.long = optionFlags.longFlag;
23	    this.negate = false;
24	    if (this.long) {
25	      this.negate = this.long.startsWith('--no-');
26	    }
27	    this.defaultValue = undefined;
28	    this.defaultValueDescription = undefined;
29	    this.presetArg = undefined;
30	    this.envVar = undefined;
31	    this.parseArg = undefined;
```

</details>

**7. Read**

```
{
 "file_path": "/Users/USER/.cache/hata-bench/copy/lib/option.js",
 "offset": 112,
 "limit": 12
}
```

<details><summary>its answer</summary>

```
112	   *
113	   * An environment variable is only used if when processed the current option value is
114	   * undefined, or the source of the current value is 'default' or 'config' or 'env'.
115	   *
116	   * @param {string} name
117	   * @return {Option}
118	   */
119	
120	  env(name) {
121	    this.envVar = name;
122	    return this;
123	  }
```

</details>

**8. Grep**

```
{
 "pattern": "^  addOption\\(option\\)|^  env\\(|typings",
 "path": "/Users/USER/.cache/hata-bench/copy/lib/command.js",
 "output_mode": "content"
}
```

<details><summary>its answer</summary>

```
671:  addOption(option) {
```

</details>

**9. Bash**

```
sed -n 40,52p lib/command.js; grep -n "addOption(option)" -B3 -A12 lib/command.js | head -40; grep -n "  env(" -B8 -A3 typings/index.d.ts
```

<details><summary>its answer</summary>

```
this._optionValueSources = {}; // default, env, cli etc
    this._storeOptionsAsProperties = false;
    this._actionHandler = null;
    this._executableHandler = false;
    this._executableFile = null; // custom name for executable
    this._executableDir = null; // custom search directory for subcommands
    this._defaultCommandName = null;
    this._exitCallback = null;
    this._aliases = [];
    this._combineFlagAndOptionalValue = true;
    this._description = '';
    this._summary = '';
    this._argsDescription = undefined; // legacy
668-   * @param {Option} option
669-   * @return {Command} `this` command for chaining
670-   */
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
--
751-      option.default(fn);
752-    }
753-
754:    return this.addOption(option);
755-  }
756-
757-  /**
758-   * Define option with `flags`, `description`, and optional argument parsing function or `defaultValue` or both.
759-   *
760-   * The `flags` string contains the short and/or long flags, separated by comma, a pipe or space. A required
761-   * option-argument is indicated by `<>` and an optional option-argument by `[]`.
762-   *
763-   * See the README for more details, and see also addOption() and requiredOption().
764-   *
765-   * @example
766-   * program
155-  implies(optionValues: OptionValues): this;
156-
157-  /**
158-   * Set environment variable to check for option value.
159-   *
160-   * An environment variables is only used if when processed the current option value is
161-   * undefined, or the source of the current value is 'default' or 'config' or 'env'.
162-   */
163:  env(name: string): this;
164-
165-  /**
166-   * Set the custom handler for processing CLI option arguments into option values.
```

</details>

**10. Bash**

```
python3 - <<'EOF'
import re
p='lib/option.js'; s=open(p).read()
s=s.replace("    this.envVar = undefined;\n","    this.envVar = undefined;\n    this._envVarFromPrefix = false;\n",1)
s=s.replace("    this.envVar = name;\n    return this;","    this.envVar = name;\n    this._envVarFromPrefix = false;\n    return this;",1)
open(p,'w').write(s)
p='lib/command.js'; s=open(p).read()
s=s.replace("    this._combineFlagAndOptionalValue = true;\n","    this._combineFlagAndOptionalValue = true;\n    this._envPrefix = undefined;\n",1)
s=s.replace("""  addOption(option) {
    this._registerOption(option);
""","""  addOption(option) {
    this._registerOption(option);
    this._applyEnvPrefix(option);
""",1)
s=s.replace("""    if (option.envVar) {
      this.on('optionEnv:' + oname, (val) => {
        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
        handleOptionValue(val, invalidValueMessage, 'env');
      });
    }
""","""    // Always listen, as the env var may be set later by .env() or envPrefix().
    this.on('optionEnv:' + oname, (val) => {
      const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
      handleOptionValue(val, invalidValueMessage, 'env');
    });
""",1)
s=s.replace("""  /**
   * Internal implementation shared by .option() and .requiredOption()""","""  /**
   * Read options without their own environment variable from variables na
… (1217 more characters in transcript.jsonl)
```

<details><summary>its answer</summary>

```
697-
698-  createOption(flags: string, description?: string): Option;
699-
700-  /**
701-   * Add a prepared Option.
702-   *
703-   * See .option() and .requiredOption() for creating and attaching an option in a single call.
704-   */
705:  addOption(option: Option): this;
```

</details>

**11. Bash**

```
python3 - <<'EOF'
p='typings/index.d.ts'; s=open(p).read()
s=s.replace("  addOption(option: Option): this;\n","""  addOption(option: Option): this;

  /**
   * Read options that have a long flag and no `.env()` of their own from
   * environment variables named `<prefix>_<LONG_NAME>`, e.g. `--dry-run` reads `MYAPP_DRY_RUN`.
   */
  envPrefix(prefix: string): this;
""",1)
open(p,'w').write(s)
EOF
cat > tests/command.envPrefix.test.js <<'EOF'
const { test, afterEach } = require('node:test');
const assert = require('node:assert');
const { Command, Option } = require('../');

afterEach(() => {
  for (const k of Object.keys(process.env)) {
    if (k.startsWith('MYAPP_') || k.startsWith('OTHER_')) delete process.env[k];
  }
});

test('envPrefix returns the command', () => {
  const p = new Command();
  assert.strictEqual(p.envPrefix('MYAPP'), p);
});

test('boolean and value options read from prefixed env, before and after', () => {
  process.env.MYAPP_DRY_RUN = '';
  process.env.MYAPP_PORT = '80';
  process.env.MYAPP_LATE_ONE = 'x';
  const p = new Command()
    .option('--port <n>')
    .option('--dry-run')
    .envPrefix('MYAPP')
    .option('--late-one <v>');
  p.parse([], { from: 'user' });
  assert.strictEqual(p.opts().dryRun, true);
  assert.strictEqual(p.opts().port, '80');
  assert.strictEqual(p.opts().lateOne, 'x');
});

test('cli beats env, env beats default', () => {
  process.env.MYAPP_PORT = '80';
  const p = new Command().envPrefix('MYAPP').option('--port <n>', 'd',
… (1534 more characters in transcript.jsonl)
```

<details><summary>its answer</summary>

```
duration_ms: 2.709708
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
# duration_ms 1691.329083

- Use [1mnpm install typescript[0m to first add TypeScript to your project [1mbefore[0m using npx
- Use [1myarn[0m to avoid accidentally running code from un-installed packages
```

</details>

> Checking which test failed.

**12. Bash**

```
node --test 2>&1 | grep -B3 -A25 "^not ok\|# Subtest.*\n*not ok" | head -60
```

<details><summary>its answer</summary>

```
#     at async asyncRunEntryPointWithESMLoader (node:internal/modules/run_main:117:5)
# Node.js v22.22.2
# Subtest: tests/command.envPrefix.test.js
not ok 27 - tests/command.envPrefix.test.js
  ---
  duration_ms: 42.441625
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
      duration_ms: 0.611167
      type: 'test'
      ...
    # Subtest: when error called with no exitCode then process.exit(1)
    ok 2 - when error called with no exitCode then process.exit(1)
      ---
      duration_ms: 0.097583
      type: 'test'
      ...
    # Subtest: when error called with exitCode 2 then process.exit(2)
    ok 3 - when error called with exitCode 2 then process.exit(2)
```

</details>

**13. Bash**

```
node tests/command.envPrefix.test.js 2>&1 | head -20; grep -n '"test"\|jest' package.json
```

<details><summary>its answer</summary>

```
file:///Users/USER/.cache/hata-bench/copy/tests/command.envPrefix.test.js:1
const { test, afterEach } = require('node:test');
                            ^

ReferenceError: require is not defined in ES module scope, you can use import instead
This file is being treated as an ES module because it has a '.js' file extension and '/Users/USER/.cache/hata-bench/copy/package.json' contains "type": "module". To treat it as a CommonJS script, rename it to use the '.cjs' file extension.
    at file:///Users/USER/.cache/hata-bench/copy/tests/command.envPrefix.test.js:1:29
    at ModuleJob.run (node:internal/modules/esm/module_job:343:25)
    at async onImport.tracePromise.__proto__ (node:internal/modules/esm/loader:665:26)
    at async asyncRunEntryPointWithESMLoader (node:internal/modules/run_main:117:5)

Node.js v22.22.2
31:    "test": "node --test && npm run check:type:ts",
```

</details>

> The repo is ESM, so I'll convert my test file to imports.

**14. Bash**

```
head -5 tests/command.action.test.js; python3 - <<'EOF'
p='tests/command.envPrefix.test.js'; s=open(p).read()
s=s.replace("""const { test, afterEach } = require('node:test');
const assert = require('node:assert');
const { Command, Option } = require('../');""","""import { test, afterEach } from 'node:test';
import assert from 'node:assert';
import { Command, Option, InvalidArgumentError } from '../index.js';""")
s=s.replace("new (require('../').InvalidArgumentError)","new InvalidArgumentError")
open(p,'w').write(s)
EOF
node --test 2>&1 | grep -E "^# (tests|pass|fail)"; npm run check:type:ts 2>&1 | tail -5
```

<details><summary>its answer</summary>

```
import * as commander from '../index.js';
import { createTestCommand } from './testHelpers.js';
import { test, describe } from 'node:test';
import assert from 'node:assert/strict';

# tests 1436
# pass 1436
# fail 0

> USER@EMAIL check:type:ts
> tsd && tsc -p tsconfig.ts.json

sh: tsd: command not found
```

</details>

> `Command.envPrefix(prefix)` is added, and the whole suite passes: 1436 tests, 0 failures. I couldn't run the TypeScript check (`npm run check:type:ts`) because `tsd` isn't installed here.
>
> - **Implementation:** the code is in `lib/command.js`, with a small flag added in `lib/option.js`. `envPrefix` works out each option's variable name (`MYAPP_DRY_RUN`, `MYAPP_PORT`) and stores it as the option's `envVar`. Because of that, the existing env handling and the `(env: …)` help text work without further changes.
> - **Option order:** options added before or after the call are both covered.
> - **Own `.env()`:** an option with its own `.env()` keeps that variable.
> - **Short-only options:** an option with only a short flag is skipped.
> - **Changing the prefix:** calling `envPrefix` again with a different prefix updates the options that took their name from the earlier one.
> - **`--no-*` options:** these get a variable like any other, so `--no-color` reads `MYAPP_NO_COLOR`.
> - **Change to existing code:** `addOption` now always listens for env values. Before, it only did so if the option already had an env var when added, so an env var set later by `.env()` or `envPrefix` would have been ignored.
> - **Typings:** I added the declaration to `typings/index.d.ts`.
> - **Tests:** the new tests are in `tests/command.envPrefix.test.js`. They cover chaining, options added before and after the call, command line over env over default, own `.env()`, short-only options, the help text, and the invalid-value error naming the variable.

## What the check said

```
RCE_COLOR=true then returns true
        ok 1 - when FORCE_COLOR=true then returns true
          ---
          duration_ms: 0.11675
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=false then returns false
        ok 2 - when FORCE_COLOR=false then returns false
          ---
          duration_ms: 0.042708
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=0 then returns false
        ok 3 - when FORCE_COLOR=0 then returns false
          ---
          duration_ms: 0.179625
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=1 then returns true
        ok 4 - when FORCE_COLOR=1 then returns true
          ---
          duration_ms: 0.162709
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=2 then returns true
        ok 5 - when FORCE_COLOR=2 then returns true
          ---
          duration_ms: 0.048542
          type: 'test'
          ...
        # Subtest: when FORCE_COLOR=3 then returns true
        ok 6 - when FORCE_COLOR=3 then returns true
          ---
          duration_ms: 0.043125
          type: 'test'
          ...
        1..6
    ok 7 - FORCE_COLOR environment variable tests
      ---
      duration_ms: 0.784625
      type: 'suite'
      ...
    1..7
ok 152 - internal useColor environment variable support
  ---
  duration_ms: 2.683667
  type: 'suite'
  ...
1..152
# tests 1446
# suites 191
# pass 1446
# fail 0
# cancelled 0
# skipped 0
# todo 0
# duration_ms 1560.158167
```

## What it changed

```diff
diff --git a/lib/command.js b/lib/command.js
index c57ea3a..131d7a3 100644
--- a/lib/command.js
+++ b/lib/command.js
@@ -47,6 +47,7 @@ export class Command extends EventEmitter {
     this._exitCallback = null;
     this._aliases = [];
     this._combineFlagAndOptionalValue = true;
+    this._envPrefix = undefined;
     this._description = '';
     this._summary = '';
     this._argsDescription = undefined; // legacy
@@ -670,6 +671,7 @@ Expecting one of '${allowedValues.join("', '")}'`);
    */
   addOption(option) {
     this._registerOption(option);
+    this._applyEnvPrefix(option);
 
     const oname = option.name();
     const name = option.attributeName();
@@ -713,16 +715,47 @@ Expecting one of '${allowedValues.join("', '")}'`);
       handleOptionValue(val, invalidValueMessage, 'cli');
     });
 
-    if (option.envVar) {
-      this.on('optionEnv:' + oname, (val) => {
-        const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
-        handleOptionValue(val, invalidValueMessage, 'env');
-      });
-    }
+    // Always listen, as the env var may be set later by .env() or envPrefix().
+    this.on('optionEnv:' + oname, (val) => {
+      const invalidValueMessage = `error: option '${option.flags}' value '${val}' from env '${option.envVar}' is invalid.`;
+      handleOptionValue(val, invalidValueMessage, 'env');
+    });
 
     return this;
   }
 
+  /**
+   * Read options without their own environment variable from variables named
+   * by `prefix`, an underscore, and the long option name in capitals with
+   * dashes turned into underscores. Options with only a short flag are not read.
+   *
+   * @example
+   * program.envPrefix('MYAPP'); // --dry-run reads MYAPP_DRY_RUN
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
+    if (this._envPrefix === undefined) return;
+    if (option.envVar !== undefined && !option._envVarFromPrefix) return;
+    if (!option.long) return;
+    option.envVar = `${this._envPrefix}_${option.long
+      .replace(/^--/, '')
+      .replace(/-/g, '_')
+      .toUpperCase()}`;
+    option._envVarFromPrefix = true;
+  }
+
   /**
    * Internal implementation shared by .option() and .requiredOption()
    *
diff --git a/lib/option.js b/lib/option.js
index ff8886a..bcfa26f 100644
--- a/lib/option.js
+++ b/lib/option.js
@@ -28,6 +28,7 @@ export class Option {
     this.defaultValueDescription = undefined;
     this.presetArg = undefined;
     this.envVar = undefined;
+    this._envVarFromPrefix = false;
     this.parseArg = undefined;
     this.hidden = false;
     this.argChoices = undefined;
@@ -119,6 +120,7 @@ export class Option {
 
   env(name) {
     this.envVar = name;
+    this._envVarFromPrefix = false;
     return this;
   }
 
diff --git a/tests/command.envPrefix.test.js b/tests/command.envPrefix.test.js
new file mode 100644
index 0000000..c9d8cec
--- /dev/null
+++ b/tests/command.envPrefix.test.js
@@ -0,0 +1,74 @@
+import { test, afterEach } from 'node:test';
+import assert from 'node:assert';
+import { Command, Option, InvalidArgumentError } from '../index.js';
+
+afterEach(() => {
+  for (const k of Object.keys(process.env)) {
+    if (k.startsWith('MYAPP_') || k.startsWith('OTHER_')) delete process.env[k];
+  }
+});
+
+test('envPrefix returns the command', () => {
+  const p = new Command();
+  assert.strictEqual(p.envPrefix('MYAPP'), p);
+});
+
+test('boolean and value options read from prefixed env, before and after', () => {
+  process.env.MYAPP_DRY_RUN = '';
+  process.env.MYAPP_PORT = '80';
+  process.env.MYAPP_LATE_ONE = 'x';
+  const p = new Command()
+    .option('--port <n>')
+    .option('--dry-run')
+    .envPrefix('MYAPP')
+    .option('--late-one <v>');
+  p.parse([], { from: 'user' });
+  assert.strictEqual(p.opts().dryRun, true);
+  assert.strictEqual(p.opts().port, '80');
+  assert.strictEqual(p.opts().lateOne, 'x');
+});
+
+test('cli beats env, env beats default', () => {
+  process.env.MYAPP_PORT = '80';
+  const p = new Command().envPrefix('MYAPP').option('--port <n>', 'd', '1');
+  p.parse([], { from: 'user' });
+  assert.strictEqual(p.opts().port, '80');
+  const q = new Command().envPrefix('MYAPP').option('--port <n>', 'd', '1');
+  q.parse(['--port', '9'], { from: 'user' });
+  assert.strictEqual(q.opts().port, '9');
+});
+
+test('own env() is kept; short-only option is not read', () => {
+  process.env.MYAPP_PORT = 'prefixed';
+  process.env.OTHER_P = 'own';
+  process.env.MYAPP_Q = 'short';
+  const p = new Command()
+    .addOption(new Option('--port <n>').env('OTHER_P'))
+    .option('-q <v>')
+    .envPrefix('MYAPP');
+  p.parse([], { from: 'user' });
+  assert.strictEqual(p.opts().port, 'own');
+  assert.strictEqual(p.opts().q, undefined);
+});
+
+test('help shows prefixed variable, own variable keeps its own', () => {
+  const p = new Command()
+    .option('--dry-run', 'dry')
+    .addOption(new Option('--port <n>').env('OTHER_P'))
+    .option('-q <v>')
+    .envPrefix('MYAPP');
+  const h = p.helpInformation();
+  assert.match(h, /\(env: MYAPP_DRY_RUN\)/);
+  assert.match(h, /\(env: OTHER_P\)/);
+  assert.doesNotMatch(h, /MYAPP_Q/);
+});
+
+test('invalid env value error names the variable', () => {
+  process.env.MYAPP_PORT = 'abc';
+  const p = new Command().exitOverride().configureOutput({ writeErr() {} });
+  p.envPrefix('MYAPP').option('--port <n>', '', (v) => {
+    if (v === 'abc') throw new InvalidArgumentError('bad');
+    return v;
+  });
+  assert.throws(() => p.parse([], { from: 'user' }), /MYAPP_PORT/);
+});
diff --git a/typings/index.d.ts b/typings/index.d.ts
index 1b33aaa..f8428a3 100644
--- a/typings/index.d.ts
+++ b/typings/index.d.ts
@@ -704,6 +704,12 @@ export class Command {
    */
   addOption(option: Option): this;
 
+  /**
+   * Read options that have a long flag and no `.env()` of their own from
+   * environment variables named `<prefix>_<LONG_NAME>`, e.g. `--dry-run` reads `MYAPP_DRY_RUN`.
+   */
+  envPrefix(prefix: string): this;
+
   /**
    * Whether to store option values as properties on command object,
    * or store separately (specify false). In both cases the option values can be accessed using .opts().
```
