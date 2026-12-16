# `dev-jinja-ask` with Hata, run 2

**Done** · $0.057 as Claude Code reports it · 7 s · 3 requests · price in tokens 32k

The files of this session: [transcript.jsonl](transcript.jsonl) (the session as Claude Code logged it, without the system prompt and the definitions of tools), [claude.json](claude.json), [cost.json](cost.json), [changes.patch](changes.patch), [check.txt](check.txt).

## The task

```
This is the source of Jinja. `{% include "missing.html" ignore missing %}` renders nothing when that template does not exist. Where in the code is that made to happen: in which method, and which exception is it that is let pass? Name both. Do not change any file.
```

## What it did

**1. hata · code_search**

```
{
 "texts": [
  "ignore_missing",
  "TemplateNotFound"
 ],
 "path": "src/jinja2/compiler.py"
}
```

<details><summary>its answer</summary>

```
Lines with `ignore_missing` 3 in 1 file · `TemplateNotFound` 1 in 1 file
src/jinja2/compiler.py
  1044  in visit_Include: if node.ignore_missing:
  1060  in visit_Include: if node.ignore_missing:
  1062  in visit_Include: self.writeline("except TemplateNotFound:")
  1097  in visit_Include: if node.ignore_missing:
```

</details>

> The behavior is generated in the compiler. Let me confirm.

**2. hata · code_read**

```
{
 "names": [
  "CodeGenerator::visit_Include"
 ],
 "path": "src/jinja2/compiler.py"
}
```

<details><summary>its answer</summary>

```
src/jinja2/compiler.py:1042-1098  (in class CodeGenerator)
    def visit_Include(self, node: nodes.Include, frame: Frame) -> None:
        """Handles includes."""
        if node.ignore_missing:
            self.writeline("try:")
            self.indent()

        func_name = "get_or_select_template"
        if isinstance(node.template, nodes.Const):
            if isinstance(node.template.value, str):
                func_name = "get_template"
            elif isinstance(node.template.value, (tuple, list)):
                func_name = "select_template"
        elif isinstance(node.template, (nodes.Tuple, nodes.List)):
            func_name = "select_template"

        self.writeline(f"template = environment.{func_name}(", node)
        self.visit(node.template, frame)
        self.write(f", {self.name!r})")
        if node.ignore_missing:
            self.outdent()
            self.writeline("except TemplateNotFound:")
            self.indent()
            self.writeline("pass")
            self.outdent()
            self.writeline("else:")
            self.indent()

        def loop_body() -> None:
            self.indent()
            self.simple_write("event", frame)
            self.outdent()

        if node.with_context:
            self.writeline(
                f"gen = template.root_render_func("
                "template.new_context(context.get_all(), True,"
                f" {self.dump_local_context(frame)}))"
            )
            self.writeline("try:")
            self.indent()
            self.writeline(f"{self.choose_async()}for event in gen:")
            loop_body()
            self.outdent()
            self.writeline(
                f"finally: {self.choose_async('await gen.aclose()', 'gen.close()')}"
            )
        elif self.environment.is_async:
            self.writeline(
                "for event in (await template._get_default_module_async())"
                "._body_stream:"
            )
            loop_body()
        else:
            self.writeline("yield from template._get_default_module()._body_stream")

        if node.ignore_missing:
            self.outdent()
```

</details>

> **Method:** `CodeGenerator.visit_Include` in `src/jinja2/compiler.py` (lines 1042–1098).
>
> **Exception:** `TemplateNotFound`.
>
> When `node.ignore_missing` is set, the method doesn't swallow the error itself. It writes Python source for the compiled template that wraps the template lookup in a `try:` block:
>
> ```python
> try:
>     template = environment.get_template("missing.html", name)
> except TemplateNotFound:
>     pass
> else:
>     ...  # the render code (yield from template._get_default_module()._body_stream, etc.)
> ```
>
> The `except TemplateNotFound: pass` is emitted at lines 1062–1064. The `else:` branch holds the render code, so it only runs when the lookup succeeds. If the template is missing, nothing is yielded and the include renders as empty.
>
> The method picks `get_template`, `select_template` or `get_or_select_template` depending on the template expression. `select_template` and `get_or_select_template` also raise `TemplateNotFound` when none of the candidates exist, so the same handler covers them.

## What the check said

```
(nothing)
```
