import { describe, expect, it } from "vitest";
import { buildSystemMap } from "./systemNetwork.js";

describe("buildSystemMap", () => {
  it("collects actors, objects and interactions from compiled guards", () => {
    const rules = [
      {
        rule_id: "R1",
        action_situation: "verification",
        statement_type: "regulative",
        guard: {
          actor_class: "public_agent",
          actor_role: "reviewer",
          action_classes: ["read"],
          object_class: "record",
          direct_object_kind: "record",
        },
        norm: { deontic_operator: "may" },
      },
      // Sparse guard: no actor and no object — must not crash or invent nodes.
      { rule_id: "R2", action_situation: "verification", guard: {} },
      // Object with no actor and no action_situation.
      { rule_id: "R3", guard: { object_class: "claim" } },
    ];

    const map = buildSystemMap(rules);

    expect(map.actors.map((actor) => actor.id)).toEqual(["public_agent:reviewer"]);
    expect(map.objects.map((object) => object.id)).toEqual(["claim", "record"]);
    expect(map.interactions).toHaveLength(1);
    expect(map.interactions[0]).toMatchObject({
      actorId: "public_agent:reviewer",
      objectId: "record",
      situation: "verification",
      aims: ["read"],
      deontic: "may",
    });
    expect(map.situations.map((situation) => situation.id)).toEqual(["unassigned", "verification"]);
  });

  it("returns empty collections for empty input without throwing", () => {
    expect(buildSystemMap([])).toEqual({
      actors: [],
      objects: [],
      situations: [],
      interactions: [],
    });
  });
});
