# Spec-driven development, tried on one small feature

The example for the post [Spec-driven development, tried on one small feature](https://www.bobbyencoded.com/blog/2026/12/08/spec-driven-development).

One feature for a fictional shop, Ladle & Loom: decide whether an item can be returned and how much is refunded. It
was taken from a written spec to working code with Claude Code, one step at a time, and every file from every step
is here.

## What is in the folder

```
constitution.md                      six principles that hold for every feature
specs/001-return-decision/
  spec-first-draft.md                the spec before anyone questioned it
  spec.md                            the spec after the clarify step: what and why, ten rules, seven examples
  plan.md                            how: the stack, the layout, the interface
  tasks.md                           seven tasks, each ending with passing tests
  open-questions.md                  seven things the builder found that the spec still doesn't settle
src/returns_policy.py                the feature, 67 lines
tests/test_returns_policy.py         the builder's own tests, 32 of them
acceptance/test_acceptance.py        21 checks written from the spec and kept away from the builder
```

## How it was built

Each step ran in a fresh Claude Code session that could see only the files, never an earlier conversation.

1. **Specify.** A first draft of the spec: eight rules and three examples.
2. **Clarify.** A fresh session read the draft and listed every place two developers could implement it differently.
   It found twelve. Each was decided and written into `spec.md`.
3. **Plan and tasks.** The stack, the interface, and seven small tasks.
4. **Implement.** A fresh session was given this folder and told to do the tasks in order, to change nothing in the
   spec, and to report anything the spec didn't settle instead of guessing.
5. **Verify.** The 21 checks in `acceptance/` were written from the spec beforehand and kept outside the folder.
   They were run against the finished code afterwards.

## Run it

You need Python 3.12 or newer. Nothing to install.

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
PYTHONPATH=src:acceptance python3 -m unittest test_acceptance
```

## What it prints

```
----------------------------------------------------------------------
Ran 32 tests in 0.000s

OK
```

```
----------------------------------------------------------------------
Ran 21 tests in 0.000s

OK
```

## Try it

Change a rule in `spec.md`, for example make the restocking fee 15%. Then change the code and the tests to match,
and see how many places you had to touch. Or pick one of the open questions, decide it, write the rule, and add the
test that names it.
