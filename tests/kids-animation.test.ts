import { execFileSync } from "child_process";
import { mkdtempSync, readFileSync, writeFileSync } from "fs";
import { tmpdir } from "os";
import { join } from "path";
import { describe, expect, it } from "vitest";
import { BENNY_GARDEN_TEST, isProtectedDatabase, KIDS_DB_NAME } from "../src/lib/shorts/kids/contract";

function run(code: string) {
  return execFileSync("python3", ["-c", code], {
    cwd: process.cwd(),
    env: { ...process.env, PYTHONPATH: join(process.cwd(), "python") },
    encoding: "utf8",
  });
}

describe("kids animation module", () => {
  it("plans Benny's landscape test and keeps the Shorts database closed", () => {
    const raw = execFileSync("python3", ["-m", "shorts_worker.kids.plan"], {
      cwd: process.cwd(),
      env: { ...process.env, PYTHONPATH: join(process.cwd(), "python") },
      encoding: "utf8",
    });
    const plan = JSON.parse(raw);
    expect(plan).toMatchObject(BENNY_GARDEN_TEST);
    expect(plan.character.id).toBe("benny");
    expect(plan.environment.id).toBe("garden");
    expect(plan.shots.map((shot: { action: string }) => shot.action)).toEqual(["idle", "walk", "wave", "look", "sit"]);
    expect(plan.upload).toBe(false);
    expect(isProtectedDatabase("shorts.sqlite")).toBe(true);
    expect(isProtectedDatabase(KIDS_DB_NAME)).toBe(false);

    const dir = mkdtempSync(join(tmpdir(), "kids-anim-"));
    const protectedDb = join(dir, "shorts.sqlite");
    writeFileSync(protectedDb, "keep-the-shorts-database");
    const kidsDb = join(dir, KIDS_DB_NAME);
    const report = run(`
from pathlib import Path
import json
from shorts_worker.kids.resume import resume_report
from shorts_worker.kids.store import open_kids_db, assert_kids_database
folder = Path(${JSON.stringify(join(dir, "frames"))})
folder.mkdir()
(folder / "frame_0001.png").write_bytes(b"x" * 2048)
(folder / "frame_0003.png").write_bytes(b"x" * 2048)
print(json.dumps(resume_report(folder, 5)))
try:
    assert_kids_database(Path(${JSON.stringify(protectedDb)}))
    print("OPENED")
except RuntimeError as exc:
    print(exc)
connection = open_kids_db(Path(${JSON.stringify(kidsDb)}))
connection.execute("INSERT INTO episodes (id, format, status, frames_done, frames_total, output_name, created_at) VALUES ('benny', 'landscape', 'rendering', 2, 720, 'benny-garden-test.mp4', '2026-12-04')")
connection.commit()
connection.close()
again = open_kids_db(Path(${JSON.stringify(kidsDb)}))
row = again.execute("SELECT frames_total FROM episodes WHERE id = 'benny'").fetchone()
print(row[0])
again.close()
`);
    const lines = report.trim().split(/\n/);
    expect(JSON.parse(lines[0])).toMatchObject({ framesTotal: 5, framesDone: 2, complete: false, nextStart: 2, nextEnd: 2 });
    expect(lines[1]).toMatch(/will not open/);
    expect(lines[2]).toBe("720");
    expect(readFileSync(protectedDb, "utf8")).toBe("keep-the-shorts-database");
    const ranges = run(`
import json
from shorts_worker.kids.resume import missing_ranges
print(json.dumps(missing_ranges([1, 3], 5)))
`);
    expect(JSON.parse(ranges)).toEqual([[2, 2], [4, 5]]);
    execFileSync("python3", ["-m", "py_compile", "python/shorts_worker/kids/plan.py", "python/shorts_worker/kids/resume.py", "python/shorts_worker/kids/store.py", "python/shorts_worker/kids/benny_scene.py"], {
      cwd: process.cwd(),
    });
  });
});
