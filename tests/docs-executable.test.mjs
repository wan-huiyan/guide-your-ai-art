import { test } from "node:test";
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const SKILLDIR = "plugins/guide-your-ai-art/skills/guide-your-ai-art";

const DOCS = [
  `${SKILLDIR}/SKILL.md`,
  `${SKILLDIR}/recipes.md`,
  "README.md",
].map((p) => [p, readFileSync(resolve(ROOT, p), "utf8")]);

// Published code is the part users copy. Nothing else in this repo checks it,
// so a broken snippet would ship as prose. Parse-only: nothing is executed.
const blocks = (body, lang) =>
  [...body.matchAll(new RegExp("```" + lang + "\\n([\\s\\S]*?)```", "g"))].map((m) => m[1]);

test("every bash block parses", () => {
  // bash -n, not sh -n: blocks may use [[ ]] or ${x//a/b}.
  for (const [file, body] of DOCS) {
    blocks(body, "bash").forEach((src, i) => {
      assert.doesNotThrow(
        () => execFileSync("bash", ["-n"], { input: src, stdio: "pipe" }),
        `${file} bash block #${i} does not parse`,
      );
    });
  }
});

test("every python block compiles", () => {
  // Fragments referencing names defined elsewhere are fine — undefined names
  // are a runtime concern, not a parse error.
  for (const [file, body] of DOCS) {
    blocks(body, "python").forEach((src, i) => {
      assert.doesNotThrow(
        () =>
          execFileSync("python3", ["-c", "import sys;compile(sys.stdin.read(),'<doc>','exec')"], {
            input: src,
            stdio: "pipe",
          }),
        `${file} python block #${i} does not compile`,
      );
    });
  }
});

test("every json block parses", () => {
  // Deliberate fragments must be tagged `jsonc` or `json title="fragment"`,
  // never skipped on "it failed, so it was probably a fragment".
  for (const [file, body] of DOCS) {
    blocks(body, "json").forEach((src, i) => {
      assert.doesNotThrow(() => JSON.parse(src), `${file} json block #${i} does not parse`);
    });
  }
});

test("the checker can actually fail", () => {
  // Negative control. A guard whose green means "structurally incapable of
  // finding problems" is indistinguishable from one that passed.
  assert.throws(
    () => execFileSync("bash", ["-n"], { input: "if [ -f x ]; then\n", stdio: "pipe" }),
    "bash -n accepted a known-broken block — this guard proves nothing",
  );
});
