import {
  readFileSync,
  writeFileSync,
  mkdtempSync,
  readdirSync,
  rmSync,
} from "node:fs";
import { spawnSync } from "node:child_process";
import { resolve, join } from "node:path";
import { tmpdir } from "node:os";
import assert from "node:assert/strict";
const cwd = mkdtempSync(join(tmpdir(), "invoice-demo-"));
try {
  writeFileSync(join(cwd, "expected.txt"), "total=42\n");
  writeFileSync(join(cwd, "actual.txt"), "total=41\n");
  const args = ["diff", "expected.txt", "actual.txt"];
  const result = spawnSync(
    "kujo",
    [
      "run",
      resolve("../../../casefile.kujo"),
      "--",
      "capture",
      "--name",
      "invoice",
      "--mirror-exit-code",
      "--",
      ...args,
    ],
    { cwd, encoding: "utf8" },
  );
  assert.equal(result.status, 1, result.stderr);
  const root = join(cwd, ".casefile");
  const cases = readdirSync(root);
  assert.equal(cases.length, 1);
  const dir = join(root, cases[0]);
  const read = (f) => readFileSync(join(dir, f), "utf8").trim();
  const { command } = JSON.parse(read("case.json"));
  assert.deepEqual(command.argv, args);
  assert.equal(command.exit_code, 1);
  const files = readdirSync(dir).sort();
  assert.equal(files.length, 12);
  const log = read("combined.log");
  assert.equal(log, "1c1\n< total=42\n---\n> total=41");
  const steps = read("handoff.md")
    .split("\n")
    .filter((x) => /^[1-5]\. /.test(x));
  assert.equal(steps.length, 5);
  console.log(
    JSON.stringify(
      { files, log, command: command.display, exit: command.exit_code, steps },
      null,
      2,
    ),
  );
} finally {
  rmSync(cwd, { recursive: true, force: true });
}
