import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { existsSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const GATE = resolve(ROOT, "plugins/guide-your-ai-art/scripts/check_skill_descriptions.py");

// Fails rather than skips when python3 is missing. A guard that skips on a
// missing prerequisite reports green while having inspected nothing.
test("python3 is available to run the gate", () => {
  assert.doesNotThrow(
    () => execFileSync("python3", ["--version"], { stdio: "pipe" }),
    "python3 is required — the description cap cannot be measured without it",
  );
});

test("the vendored gate exists", () => {
  assert.ok(existsSync(GATE), `gate missing at ${GATE}`);
});

test("description is within the skill-listing cap, with triggers intact", () => {
  // exit 0 = clean · 1 = over cap OR line-wrap corruption · 2 = bad path
  const out = execFileSync("python3", [GATE, ROOT, "--no-color", "--triggers"], {
    encoding: "utf8",
  });
  assert.doesNotMatch(out, /OVER CAP/, out);
  assert.doesNotMatch(out, /BROKEN BY LINE-WRAP/, out);
});

test("description keeps at least 20 chars of headroom under the cap", () => {
  // Landing at cap-2 is one edit away from silently truncating a trigger.
  const CAP = 1536;
  const fm = execFileSync("python3", ["-c", `
import re,sys
t=open(sys.argv[1]).read()
fm=re.match(r"^---\\n([\\s\\S]*?)\\n---",t).group(1)
n=re.search(r"(?m)^name:\\s*(.+)$",fm).group(1).strip()
d=re.search(r"(?m)^description:\\s*(.+)$",fm).group(1).strip()
print(len(n)+4+len(d))
`, resolve(ROOT, "plugins/guide-your-ai-art/skills/guide-your-ai-art/SKILL.md")], { encoding: "utf8" });
  const used = parseInt(fm.trim(), 10);
  assert.ok(used <= CAP - 20, `listing entry is ${used} chars; needs <= ${CAP - 20}`);
});
