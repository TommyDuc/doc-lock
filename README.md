# Doc Lock

An invisible dependencies checker.

`doc-lock` is a tool used to test if changes across multiple code repositories or external projects will remain valid.
Often times it is impossible to make sure that some values such as environment variables' names and documentation match what they are supposed to represent.
Unless a developer happens to "think about it" these errors will ship into production.

One solution is to use template frameworks such as `cookiecutter` or `copier` but this not always possible and even projects who use those could be dependant on invisible dependencies.
Thus a solution is needed to quickly asses that these invisible dependencies remain valid.

Typical use cases:
* Keeping documentation up to date
* Detecting breaking changes
* Keeping API promises
* Managing unplanned work ahead of time

## Invisible Dependencies

An invisible dependency is any implicit coupling between two or more software components, data, behavior or piece of knowledge whose incoherency is made evident only by a malfunction.

Once one is made aware of this concept, it then becomes obvious that these are everywhere:

* Uncaught exceptions: a callee expects the exception it raises to be managed but the caller has no way to explicit way to know unless it crashes the program.
* Race conditions: a resource is expected to be assured mutual exclusion but which part of the code will be called from multiple threads is non explicit in most programming languages.
* Typing is a way to manage hidden dependencies. For example before Python had type annotations, projects used to have a bunch of tests ony dedicated to catch errors caused by typing.
* Memory management systems such as smart pointers, garbage collectors and borrowers are a way not to forget freeing memory, which could only otherwise detected when a memory leak is detected.
* Automated tests are often used to make sure multiple components work harmoniously to produce the expected results, which otherwise would be impossible without trying the software.
* CIs and other automation systems are often broken because an external source changes or ceases to exist.
* A library used to interface an embedded device ceases to function when the firmware written in C changes one of its `enum`.

All of these have one point in common: things that change without the developer having the means to notice them before a malfunction occurs.

## Contraindications

`doc-lock` is not a good solution. It is merely a good compromise, sometimes.

While it is very tempting to replace unit tests and sound designs with a lock that only says "don't change that or else" because it is cheaper, it will only add viscosity to developers.
Don't be *that guy* who talks loud and use this tool to police what your developers do because you do not trust them.
`doc-lock` should be seen only as a last resort safety net or a temporary scaffold.

Every lock you put should be seen as adding to your technical debt.

## Design

* DL should be seen as a complementary to automated tests and therefore should be **fast**.
* Ease of use with through progressive disclosure of complexity.
* Having two projects blocking each other could be a problem and therefore a mechanism to avoid that should be provided and **obvious**.
  * For this reason having tags inside the files directly is probably a bad idea and would negatively impact performance
* There should be a lock file in addition of doc-lock file
  * There should be a way to update the lock file from the CLI
* Allow for both "gross" bulk verification (e.g. whole repository or file) and more sophisticated verification (e.g. regex)
* Support multiple sources (e.g. git, mercurial, http, ssh, filesystem)
* Extensible verifiers
* Extensible source fetchers
* Caching?

## TODO

* Lock file design
  * `TOML`, because `JSON` is too loose and verbose and `YAML` has a 3000 pages erratum (lol) and it has seen great success in other languages such as Rust and Python.
  * Autodetect a top-level `doc-lock` folder and recursively apply lock files
  * lock file specification
* Fetchers
  * Git
  * File
  * HTTP(S)
  * SSH
  * Mercurial
  * Plugin system
* Verifiers
  * Whole repository
  * Whole file
  * Lines (plus optional columns)
  * Lines with regular expressions
  * Byte ranges
  * Plugin system
* CLI
* VSCode extension
* Docker image
