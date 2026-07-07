# General Skills Summary (cross-project reusable takeaways)

Promoted from lessons-and-skills.md. Append when a lesson generalises beyond this project.

---

- **Versioned domain configs beat hard-coded rules.** When a calculation depends on
  annually-changed government figures (tax slabs, rebate limits), store them in versioned
  JSON keyed by assessment year. The calculator reads the config at runtime; a new budget
  year requires only a new JSON file and a test, not a code change.
