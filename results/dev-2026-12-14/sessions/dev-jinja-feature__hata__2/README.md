# `dev-jinja-feature` with Hata, run 2

**Done** · $0.129 as Claude Code reports it · 27 s · 6 requests · price in tokens 73k

The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), [claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).

## The task

```
This is the source of Jinja, the template engine; its tests run with `.venv/bin/python -m pytest -q`. Add two built-ins. (1) A filter `median(value, attribute=None, default=None)`: the median of the numbers of a sequence. For an odd count it is the middle value itself, for an even count the arithmetic mean of the two middle values (so `[4, 1, 3, 2]|median` is `2.5`). With `attribute` the numbers are taken from that attribute or key of each item, the way the `sum` filter does it. For an empty sequence it returns `default`. It must work on any iterable, a generator included, and in an async environment on an async iterable too, like the other filters that go through their input. (2) A test `between(value, low, high)`: true when `low <= value <= high`, both ends included, so `{% if n is between(1, 5) %}` works. Register both with the other built-in filters and tests, give them docstrings in the style of their neighbours, add tests for them to tests/test_filters.py, tests/test_async_filters.py and tests/test_tests.py, and write the change down in CHANGES.rst under a new heading for an unreleased version, naming `median` and `between`. The whole suite must pass.
```

## What it did

**1. hata · code_read**

```
{
 "names": [
  "do_sum",
  "do_average",
  "do_min",
  "do_max",
  "sync_do_sum",
  "test_in",
  "do_mark_safe"
 ],
 "path": "src/jinja2"
}
```

<details><summary>its answer</summary>

```
src/jinja2/filters.py:1339-1358
@async_variant(sync_do_sum)  # type: ignore
async def do_sum(
    environment: "Environment",
    iterable: "t.Union[t.AsyncIterable[V], t.Iterable[V]]",
    attribute: t.Optional[t.Union[str, int]] = None,
    start: V = 0,  # type: ignore
) -> V:
    rv = start

    if attribute is not None:
        func = make_attrgetter(environment, attribute)
    else:

        def func(x: V) -> V:
            return x

    async for item in auto_aiter(iterable):
        rv += func(item)

    return rv

`do_average`: no definition of that name in the project's code.

src/jinja2/filters.py:506-523
@pass_environment
def do_min(
    environment: "Environment",
    value: "t.Iterable[V]",
    case_sensitive: bool = False,
    attribute: t.Optional[t.Union[str, int]] = None,
) -> "t.Union[V, Undefined]":
    """Return the smallest item from the sequence.

    .. sourcecode:: jinja

        {{ [1, 2, 3]|min }}
            -> 1

    :param case_sensitive: Treat upper and lower case strings as distinct.
    :param attribute: Get the object with the min value of this attribute.
    """
    return _min_or_max(environment, value, min, case_sensitive, attribute)

src/jinja2/filters.py:526-543
@pass_environment
def do_max(
    environment: "Environment",
    value: "t.Iterable[V]",
    case_sensitive: bool = False,
    attribute: t.Optional[t.Union[str, int]] = None,
) -> "t.Union[V, Undefined]":
    """Return the largest item from the sequence.

    .. sourcecode:: jinja

        {{ [1, 2, 3]|max }}
            -> 3

    :param case_sensitive: Treat upper and lower case strings as distinct.
    :param attribute: Get the object with the max value of this attribute.
    """
    return _min_or_max(environment, value, max, case_sensitive, attribute)

src/jinja2/filters.py:1312-1336
@pass_environment
def sync_do_sum(
    environment: "Environment",
    iterable: "t.Iterable[V]",
    attribute: t.Optional[t.Union[str, int]] = None,
    start: V = 0,  # type: ignore
) -> V:
    """Returns the sum of a sequence of numbers plus the value of parameter
    'start' (which defaults to 0).  When the sequence is empty it returns
    start.

    It is also possible to sum up only certain attributes:

    .. sourcecode:: jinja

        Total: {{ items|sum(attribute='price') }}

    .. versionchanged:: 2.6
       The ``attribute`` parameter was added to allow summing up over
       attributes.  Also the ``start`` parameter was moved on to the right.
    """
    if a
… (598 more characters in transcript.jsonl)
```

</details>

**2. Bash**

```
head -20 CHANGES.rst; grep -n "sum\|\"in\"\|min\|max" src/jinja2/filters.py src/jinja2/tests.py | grep -n "FILTERS\|TESTS\|\": "
```

<details><summary>its answer</summary>

```
.. currentmodule:: jinja2

Version 3.1.6
-------------

Released 2025-03-05

-   The ``|attr`` filter does not bypass the environment's attribute lookup,
    allowing the sandbox to apply its checks. :ghsa:`cpwx-vrp4-4pq7`


Version 3.1.5
-------------

Released 2024-12-21

-   The sandboxed environment handles indirect calls to ``str.format``, such as
    by passing a stored reference to a filter that calls its argument.
    :ghsa:`q2x7-8rv6-6q7h`
-   Escape template name before formatting it into error messages, to avoid
20:src/jinja2/filters.py:1845:    "min": do_min,
21:src/jinja2/filters.py:1846:    "max": do_max,
22:src/jinja2/filters.py:1861:    "sum": do_sum,
23:src/jinja2/tests.py:240:    "in": test_in,
```

</details>

**3. Bash**

```
sed -n 1300,1311p src/jinja2/filters.py; sed -n 1836,1848p src/jinja2/filters.py; sed -n 225,245p src/jinja2/tests.py; grep -n "version" pyproject.toml | head -3; tail -15 tests/test_tests.py; grep -n "def test_sum\|^import\|^from\|^class\|^def " tests/test_async_filters.py | head -30; grep -n "def test_sum" -B3 -A12 tests/test_filters.py
```

<details><summary>its answer</summary>

```
_GroupTuple(key, await auto_to_list(values))
        for key, values in groupby(sorted(await auto_to_list(value), key=expr), expr)
    ]

    if not case_sensitive:
        # Return the real key from the first value instead of the lowercase key.
        output_expr = make_attrgetter(environment, attribute, default=default)
        out = [_GroupTuple(output_expr(values[0]), values) for _, values in out]

    return out


    "indent": do_indent,
    "int": do_int,
    "join": do_join,
    "last": do_last,
    "length": len,
    "list": do_list,
    "lower": do_lower,
    "items": do_items,
    "map": do_map,
    "min": do_min,
    "max": do_max,
    "pprint": do_pprint,
    "random": do_random,
    "boolean": test_boolean,
    "false": test_false,
    "true": test_true,
    "integer": test_integer,
    "float": test_float,
    "lower": test_lower,
    "upper": test_upper,
    "string": test_string,
    "mapping": test_mapping,
    "number": test_number,
    "sequence": test_sequence,
    "iterable": test_iterable,
    "callable": callable,
    "sameas": test_sameas,
    "escaped": test_escaped,
    "in": test_in,
    "==": operator.eq,
    "eq": operator.eq,
    "equalto": operator.eq,
    "!=": operator.ne,
    "ne": operator.ne,
20:dynamic = ["version"]
68:python_version = "3.8"
    t = env.from_string("{% if x is defined %}{{ x is f }}{% endif %}")
    assert t.render() == ""

    with pytest.raises(TemplateRuntimeError, match="No test named 'f'"):
        t.render(x=1)


def test_is_filter(env):
    assert env.call_test("filter", "title")
    assert not env.call_test("filter", "bad-name")


def test_is_test(env):
    assert env.call_test("test", "number")
    assert not env.call_test("test", "bad-name")
1:import asyncio
2:import contextlib
3:from collections import namedtuple
5:import pytest
6:import trio
7:from markupsafe import Markup
9:from jinja2 import Environment
10:from jinja2.async_utils import auto_aiter
18:def mark_dualiter(parameter, factory):
28:def env_async():
32:def _asyncio_run(async_fn, *args):
37:def run_async_fn(request):
58:def test_first(env_async, foo, run_async_fn):
77:def test_groupby(env_async, items):
99:def test_groupby_case(env_async, case_sensitive, expect):
113:def test_groupby_tuple_index(env_async, items):
123:def make_articles():
135:def test_groupby_multidot(env_async, articles):
150:def test_join_env_int(env_async, int_items):
157:def test_join_string_list(string_items):
163:def make_users():
169:def test_join_attribut
… (1920 more characters in transcript.jsonl)
```

</details>

**4. Bash**

```
sed -n 10,30p tests/test_async_filters.py; sed -n 214,240p tests/test_async_filters.py; grep -n "^import\|^from" src/jinja2/filters.py | head -30
```

**5. Bash**

```
python3 - <<'EOF'
p='src/jinja2/filters.py'
s=open(p).read()
anchor="def do_mark_safe("
new='''def _median(values: "t.List[t.Any]", default: t.Any) -> t.Any:
    if not values:
        return default

    values.sort()
    mid, odd = divmod(len(values), 2)

    if odd:
        return values[mid]

    return (values[mid - 1] + values[mid]) / 2


@pass_environment
def sync_do_median(
    environment: "Environment",
    iterable: "t.Iterable[t.Any]",
    attribute: t.Optional[t.Union[str, int]] = None,
    default: t.Any = None,
) -> t.Any:
    """Return the median of a sequence of numbers. For an odd count this is
    the middle value, for an even count the mean of the two middle values.
    When the sequence is empty it returns ``default``.

    .. sourcecode:: jinja

        {{ [4, 1, 3, 2]|median }}
            -> 2.5

    It is also possible to use the median of certain attributes:

    .. sourcecode:: jinja

        Median price: {{ items|median(attribute='price') }}

    :param attribute: Get the numbers from this attribute of each item.
    :param default: Value to return if the sequence is empty.

    .. versionadded:: 3.2
    """
    if attribute is not None:
        iterable = map(make_attrgetter(environment, attribute), iterable)

    return _median(list(iterable), default)


@async_variant(sync_do_median)  # type: ignore
async def do_median(
    environment: "Environment",
    iterable: "t.Union[t.AsyncIterable[t.Any], t.Iterable[t.Any]]",
    attribute: t.Optional[
… (3350 more characters in transcript.jsonl)
```

<details><summary>its answer</summary>

```
assert tmpl.render(items=string_items) == "&lt;foo&gt;<span>foo</span>"


def make_users():
    User = namedtuple("User", "username")
    return map(User, ["foo", "bar"])


@mark_dualiter("users", make_users)
def test_join_attribute(env_async, users):
    tmpl = env_async.from_string("""{{ users()|join(', ', 'username') }}""")
```

</details>

**6. Bash**

```
python3 - <<'EOF'
p='tests/test_filters.py'
s=open(p).read()
i=s.index('        tmpl = env.from_string("{{ values|median(\'v\')')
j=s.index('        tmpl = env.from_string("{{ values|median(attribute')
s=s[:i]+s[j:]
open(p,'w').write(s)
p='tests/test_async_filters.py'
s=open(p).read()
s=s.replace('''@mark_dualiter("users", make_users)
def test_median_attribute(env_async, users):
    tmpl = env_async.from_string("{{ users()|median(attribute='id') }}")
    assert tmpl.render(users=users) == "2"''','''@mark_dualiter("items", lambda: [{"v": 4}, {"v": 1}, {"v": 3}, {"v": 2}])
def test_median_attribute(env_async, items):
    tmpl = env_async.from_string("{{ items()|median(attribute='v') }}")
    assert tmpl.render(items=items) == "2.5"''')
open(p,'w').write(s)
EOF
.venv/bin/python -m pytest -q 2>&1 | tail -5
```

<details><summary>its answer</summary>

```
........................................................................ [ 78%]
........................................................................ [ 86%]
........................................................................ [ 94%]
.......................................................                  [100%]
919 passed in 1.23s
```

</details>

> Both additions are in and the full suite passes (919 tests).
>
> - **`median` filter** (`src/jinja2/filters.py`): odd counts give the middle value and even counts the mean of the two middle values, so `[4, 1, 3, 2]|median` is `2.5`. `attribute` works the way it does for `sum`. An empty sequence returns `default`. It accepts generators, and in an async environment it accepts async iterables. It is registered in `FILTERS`.
> - **`between` test** (`src/jinja2/tests.py`): `low <= value <= high`, both ends included. It is registered in `TESTS`.
> - **Tests:** added to `tests/test_filters.py`, `tests/test_async_filters.py` (sync and async iterables) and `tests/test_tests.py`.
> - **`CHANGES.rst`:** a new "Version 3.2.0 / Unreleased" heading naming both. I picked 3.2.0 myself, so change it if you want a different number.
>
> Even-count medians always come out as floats, so `[1, 3]|median` renders `2.0`.

## What the check said

```
........................................................................ [  7%]
........................................................................ [ 15%]
........................................................................ [ 23%]
........................................................................ [ 31%]
........................................................................ [ 38%]
........................................................................ [ 46%]
........................................................................ [ 54%]
........................................................................ [ 62%]
........................................................................ [ 69%]
........................................................................ [ 77%]
........................................................................ [ 85%]
........................................................................ [ 93%]
...............................................................          [100%]
927 passed in 0.89s
```

## What it changed

```diff
diff --git a/CHANGES.rst b/CHANGES.rst
index 2844c4c..d4685e6 100644
--- a/CHANGES.rst
+++ b/CHANGES.rst
@@ -1,5 +1,16 @@
 .. currentmodule:: jinja2
 
+Version 3.2.0
+-------------
+
+Unreleased
+
+-   Add the ``median`` filter, which returns the median of a sequence of
+    numbers, optionally taken from an ``attribute``, with a ``default`` for an
+    empty sequence. It supports async iterables.
+-   Add the ``between`` test, which checks ``low <= value <= high``.
+
+
 Version 3.1.6
 -------------
 
diff --git a/src/jinja2/filters.py b/src/jinja2/filters.py
index 2bcba4f..9c13fcf 100644
--- a/src/jinja2/filters.py
+++ b/src/jinja2/filters.py
@@ -1370,6 +1370,69 @@ async def do_list(value: "t.Union[t.AsyncIterable[V], t.Iterable[V]]") -> "t.Lis
     return await auto_to_list(value)
 
 
+def _median(values: "t.List[t.Any]", default: t.Any) -> t.Any:
+    if not values:
+        return default
+
+    values.sort()
+    mid, odd = divmod(len(values), 2)
+
+    if odd:
+        return values[mid]
+
+    return (values[mid - 1] + values[mid]) / 2
+
+
+@pass_environment
+def sync_do_median(
+    environment: "Environment",
+    iterable: "t.Iterable[t.Any]",
+    attribute: t.Optional[t.Union[str, int]] = None,
+    default: t.Any = None,
+) -> t.Any:
+    """Return the median of a sequence of numbers. For an odd count this is
+    the middle value, for an even count the mean of the two middle values.
+    When the sequence is empty it returns ``default``.
+
+    .. sourcecode:: jinja
+
+        {{ [4, 1, 3, 2]|median }}
+            -> 2.5
+
+    It is also possible to use the median of certain attributes:
+
+    .. sourcecode:: jinja
+
+        Median price: {{ items|median(attribute='price') }}
+
+    :param attribute: Get the numbers from this attribute of each item.
+    :param default: Value to return if the sequence is empty.
+
+    .. versionadded:: 3.2
+    """
+    if attribute is not None:
+        iterable = map(make_attrgetter(environment, attribute), iterable)
+
+    return _median(list(iterable), default)
+
+
+@async_variant(sync_do_median)  # type: ignore
+async def do_median(
+    environment: "Environment",
+    iterable: "t.Union[t.AsyncIterable[t.Any], t.Iterable[t.Any]]",
+    attribute: t.Optional[t.Union[str, int]] = None,
+    default: t.Any = None,
+) -> t.Any:
+    if attribute is not None:
+        func = make_attrgetter(environment, attribute)
+    else:
+
+        def func(x: t.Any) -> t.Any:
+            return x
+
+    return _median([func(item) async for item in auto_aiter(iterable)], default)
+
+
 def do_mark_safe(value: str) -> Markup:
     """Mark the value as safe which means that in an environment with automatic
     escaping enabled this variable will not be escaped.
@@ -1842,6 +1905,7 @@ FILTERS = {
     "lower": do_lower,
     "items": do_items,
     "map": do_map,
+    "median": do_median,
     "min": do_min,
     "max": do_max,
     "pprint": do_pprint,
diff --git a/src/jinja2/tests.py b/src/jinja2/tests.py
index 1a59e37..0112bf5 100644
--- a/src/jinja2/tests.py
+++ b/src/jinja2/tests.py
@@ -213,6 +213,18 @@ def test_in(value: t.Any, seq: t.Container[t.Any]) -> bool:
     return value in seq
 
 
+def test_between(value: t.Any, low: t.Any, high: t.Any) -> bool:
+    """Check if value is between low and high, both ends included.
+
+    .. sourcecode:: jinja
+
+        {% if n is between(1, 5) %}...{% endif %}
+
+    .. versionadded:: 3.2
+    """
+    return bool(low <= value <= high)
+
+
 TESTS = {
     "odd": test_odd,
     "even": test_even,
@@ -238,6 +250,7 @@ TESTS = {
     "sameas": test_sameas,
     "escaped": test_escaped,
     "in": test_in,
+    "between": test_between,
     "==": operator.eq,
     "eq": operator.eq,
     "equalto": operator.eq,
diff --git a/tests/test_async_filters.py b/tests/test_async_filters.py
index e9892f1..635baac 100644
--- a/tests/test_async_filters.py
+++ b/tests/test_async_filters.py
@@ -319,3 +319,21 @@ def test_custom_async_iteratable_filter(env_async, items, run_async_fn):
 
     out = run_async_fn(test)
     assert out == "0,1,2 .. 3,4,5"
+
+
+@mark_dualiter("items", lambda: [4, 1, 3, 2])
+def test_median(env_async, items):
+    tmpl = env_async.from_string("{{ items()|median }}")
+    assert tmpl.render(items=items) == "2.5"
+
+
+@mark_dualiter("items", lambda: [{"v": 4}, {"v": 1}, {"v": 3}, {"v": 2}])
+def test_median_attribute(env_async, items):
+    tmpl = env_async.from_string("{{ items()|median(attribute='v') }}")
+    assert tmpl.render(items=items) == "2.5"
+
+
+@mark_dualiter("items", lambda: [])
+def test_median_empty(env_async, items):
+    tmpl = env_async.from_string("{{ items()|median(default=0) }}")
+    assert tmpl.render(items=items) == "0"
diff --git a/tests/test_filters.py b/tests/test_filters.py
index 2cb53ac..a717278 100644
--- a/tests/test_filters.py
+++ b/tests/test_filters.py
@@ -444,6 +444,20 @@ class TestFilter:
         tmpl = env.from_string("""{{ values.items()|sum('1') }}""")
         assert tmpl.render(values={"foo": 23, "bar": 1, "baz": 18}) == "42"
 
+    def test_median(self, env):
+        tmpl = env.from_string("{{ values|median }}")
+        assert tmpl.render(values=[3, 1, 2]) == "2"
+        assert tmpl.render(values=[4, 1, 3, 2]) == "2.5"
+        assert tmpl.render(values=(x for x in [5, 1, 9, 7])) == "6.0"
+
+    def test_median_attribute(self, env):
+        tmpl = env.from_string("{{ values|median(attribute='v') }}")
+        assert tmpl.render(values=[{"v": 4}, {"v": 1}, {"v": 3}, {"v": 2}]) == "2.5"
+
+    def test_median_empty(self, env):
+        tmpl = env.from_string("{{ []|median }}|{{ []|median(default=0) }}")
+        assert tmpl.render() == "None|0"
+
     def test_abs(self, env):
         tmpl = env.from_string("""{{ -1|abs }}|{{ 1|abs }}""")
         assert tmpl.render() == "1|1", tmpl.render()
diff --git a/tests/test_tests.py b/tests/test_tests.py
index 75178d6..9d19e81 100644
--- a/tests/test_tests.py
+++ b/tests/test_tests.py
@@ -231,3 +231,12 @@ def test_is_filter(env):
 def test_is_test(env):
     assert env.call_test("test", "number")
     assert not env.call_test("test", "bad-name")
+
+
+def test_between(env):
+    t = env.from_string("{{ n is between(1, 5) }}")
+    assert t.render(n=1) == "True"
+    assert t.render(n=3) == "True"
+    assert t.render(n=5) == "True"
+    assert t.render(n=0) == "False"
+    assert t.render(n=5.5) == "False"
```
