import { describe, expect, it } from "vitest";
import bundle from "../data/mapper-bundle/v0.2/bundle.json";
import { nestedTransform } from "./nestedTransform.js";

describe("nested statement order", () => {
  it("reads left-to-right: Actor, Deontic, Aim, Conditions, then Object", () => {
    const { nodes } = nestedTransform(bundle.institutional_graph);
    const statement = nodes.find((node) => node.type === "statementContainer" && node.data.rule_id === "PBE-07");
    const children = nodes.filter((node) => node.parentId === statement.id);
    const firstX = (component) => children.find((node) => node.data.component === component)?.position.x;
    expect(firstX("A")).toBeLessThan(firstX("D"));
    expect(firstX("D")).toBeLessThan(firstX("I"));
    expect(firstX("I")).toBeLessThan(firstX("C.activation"));
    expect(firstX("C.activation")).toBeLessThan(firstX("B"));
    // The current compiler graph exposes no O endpoints for this rule; the
    // absent consequence remains an explicit dossier state rather than a fake chip.
    expect(firstX("B")).toBeDefined();
    expect(nodes.some((node) => node.data?.visual)).toBe(false);
  });
});
