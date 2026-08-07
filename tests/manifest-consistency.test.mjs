import { test } from "node:test";
import assert from "node:assert/strict";
import { readFileSync, existsSync } from "node:fs";
import { resolve, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const PLUGIN = "guide-your-ai-art";

const read = (p) => readFileSync(resolve(ROOT, p), "utf8");
const json = (p) => JSON.parse(read(p));

// Assertive, never graceful. A missing manifest must go red, not skip:
// a suite that silently drops its assertions reports green over a repo
// that is broken for `claude plugin install`.
test("marketplace.json exists at .claude-plugin/marketplace.json", () => {
  assert.ok(
    existsSync(resolve(ROOT, ".claude-plugin/marketplace.json")),
    "marketplace.json must live inside .claude-plugin/, not at the repo root",
  );
});

test("plugin.json exists inside plugins/<name>/.claude-plugin/", () => {
  assert.ok(
    existsSync(resolve(ROOT, `plugins/${PLUGIN}/.claude-plugin/plugin.json`)),
    "plugin.json must live at plugins/<name>/.claude-plugin/plugin.json",
  );
});

test("SKILL.md is at the Pattern B path", () => {
  assert.ok(
    existsSync(resolve(ROOT, `plugins/${PLUGIN}/skills/${PLUGIN}/SKILL.md`)),
    "SKILL.md must live at plugins/<plugin>/skills/<skill>/SKILL.md",
  );
});

test("no stale SKILL.md at the repo root", () => {
  assert.ok(
    !existsSync(resolve(ROOT, "SKILL.md")),
    "a second root SKILL.md goes stale and is not the copy that loads",
  );
});

test("marketplace source points at a subdirectory beginning ./", () => {
  const src = json(".claude-plugin/marketplace.json").plugins[0].source;
  assert.match(src, /^\.\/plugins\/.+/, `source was "${src}"`);
  assert.ok(existsSync(resolve(ROOT, src)), `source path ${src} does not exist`);
});

test("marketplace plugin name matches plugin.json name", () => {
  // NOT marketplace.name === plugin.name — the marketplace is owner-prefixed
  // by convention. The install string uses plugins[0].name after the @.
  const m = json(".claude-plugin/marketplace.json");
  const p = json(`plugins/${PLUGIN}/.claude-plugin/plugin.json`);
  assert.equal(m.plugins[0].name, p.name);
});

test("marketplace name is owner-prefixed and distinct from the plugin name", () => {
  const m = json(".claude-plugin/marketplace.json");
  assert.notEqual(m.name, m.plugins[0].name);
  assert.ok(m.name.endsWith(m.plugins[0].name));
});

test("versions agree across plugin.json, marketplace.json, package.json and VERSION", () => {
  const v = json(`plugins/${PLUGIN}/.claude-plugin/plugin.json`).version;
  assert.equal(json(".claude-plugin/marketplace.json").plugins[0].version, v);
  assert.equal(json("package.json").version, v);
  assert.equal(read("VERSION").trim(), v);
});

test("SKILL.md frontmatter name matches the plugin name", () => {
  const fm = read(`plugins/${PLUGIN}/skills/${PLUGIN}/SKILL.md`).match(/^---\n([\s\S]*?)\n---/);
  assert.ok(fm, "SKILL.md must open with YAML frontmatter");
  assert.match(fm[1], new RegExp(`^name:\\s*${PLUGIN}\\s*$`, "m"));
});

test("README version history lists the shipping version", () => {
  // Drifts silently otherwise — it is a hand edit with nothing checking it.
  const v = json(`plugins/${PLUGIN}/.claude-plugin/plugin.json`).version;
  assert.ok(read("README.md").includes(v), `README version history is missing ${v}`);
});

test("every plugins/ link in the README resolves", () => {
  const bad = [...read("README.md").matchAll(/\((plugins\/[^)]+)\)/g)]
    .map((m) => m[1])
    .filter((p) => !existsSync(resolve(ROOT, p)));
  assert.deepEqual(bad, [], `dead README paths: ${bad.join(", ")}`);
});

test("README screenshot path resolves", () => {
  const imgs = [...read("README.md").matchAll(/!\[[^\]]*\]\(([^)]+)\)/g)]
    .map((m) => m[1])
    .filter((p) => !p.startsWith("http"));
  assert.ok(imgs.length > 0, "README should show at least one local figure");
  for (const p of imgs) {
    assert.ok(existsSync(resolve(ROOT, p)), `missing README image: ${p}`);
  }
});

test("the description gate ships inside the installed plugin source", () => {
  // marketplace.json ships only what lives under the declared source. A gate
  // at repo-root scripts/ is in git but absent from every install.
  const src = json(".claude-plugin/marketplace.json").plugins[0].source.replace(/^\.\//, "");
  assert.ok(
    existsSync(resolve(ROOT, src, "scripts/check_skill_descriptions.py")),
    `gate must ship inside ${src}/ — repo-root scripts/ is not installed`,
  );
});
