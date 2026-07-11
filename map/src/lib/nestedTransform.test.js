import { describe, expect, it } from "vitest";
import bundle from "../data/mapper-bundle/v0.2/bundle.json";
import { nestedTransform } from "./nestedTransform.js";

describe("nested statement order", () => {
  it("places Actor, Deontic, Aim, Conditions, Object, then Or else", () => {
    const { nodes } = nestedTransform(bundle.institutional_graph);
    const statement = nodes.find((node) => node.type === "statementContainer" && node.data.rule_id === "PBE-07");
    const children = nodes.filter((node) => node.parentId === statement.id);
    const firstY = (component) => children.find((node) => node.data.component === component)?.position.y;
    expect(firstY("A")).toBeLessThan(firstY("D"));
    expect(firstY("D")).toBeLessThan(firstY("I"));
    expect(firstY("I")).toBeLessThan(firstY("C.activation"));
    expect(firstY("C.activation")).toBeLessThan(firstY("B"));
    // The current compiler graph exposes no O endpoints for this rule; the
    // absent consequence remains an explicit dossier state rather than a fake chip.
    expect(firstY("B")).toBeDefined();
    expect(nodes.some((node) => node.data?.visual)).toBe(false);
  });
});
