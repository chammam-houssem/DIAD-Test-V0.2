import { describe, expect, it } from "vitest";
import { buildSystemNetwork } from "./systemNetwork.js";

describe("buildSystemNetwork", () => {
  it("ignores null and sparse modules without evaluating missing membership data", () => {
    const rules = [{ rule_id: "RULE-1", guard: {} }];
    const network = buildSystemNetwork(
      rules,
      [
        null,
        {},
        { module_id: "legacy_module" },
        {
          module_id: "current_module",
          used_by: { scenarios: ["scenario-a"], rules: [] },
          internal_rules: [],
        },
      ],
      "scenario-a",
    );

    expect(network.modules.map((module) => module.module_id)).toEqual(["current_module"]);
  });
});
