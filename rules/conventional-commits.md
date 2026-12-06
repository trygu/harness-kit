# Conventional commits

Every commit subject follows the conventional-commits format:
`type(optional scope)!: subject`, type from feat, fix, docs, style,
refactor, perf, test, build, ci, chore, revert. History is read later
— by bisects, scans, and changelog generators — and the subject line
is where intent lives.

- `scripts/check-commits.py` checks HEAD by default — the commit about
  to be made — and `--range --all` audits a whole history. Subjects
  git itself writes ("Merge branch ...") are exempt; every subject a
  human wrote is not.
- The breaking-change marker sits after the scope (`feat(api)!: ...`);
  a scope is one token, no spaces.
- Rewrites (rebase, filter-branch) preserve subjects: the subjects are
  the record, the SHAs are only the addressing. Authors too — commit
  as yourself (`runbooks/adoption.md`, step 1); a history stamped with
  a placeholder identity is one you end up rewriting.