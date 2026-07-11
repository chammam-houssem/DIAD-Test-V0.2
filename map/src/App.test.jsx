import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { axe } from "vitest-axe";
import { describe, expect, it } from "vitest";
import App from "./App.jsx";
import SystemNetwork from "./components/SystemNetwork.jsx";

describe("Policy Evidence Studio", () => {
  it("starts at scenario home and opens the system map", async () => {
    const user = userEvent.setup();
    render(<App />);
    expect(screen.getByRole("heading", { name: "What should you investigate?" })).toBeTruthy();
    await user.click(screen.getAllByRole("button", { name: "Open policy map" })[0]);
    expect(screen.getByRole("heading", { name: "Policy map" })).toBeTruthy();
    expect(screen.getAllByText(/action situation/i).length).toBeGreaterThan(0);
  });

  it("has no obvious accessibility violations on the scenario home", async () => {
    const { container } = render(<App />);
    expect((await axe(container)).violations).toEqual([]);
  });

  it("lists a sparse legacy CIS module without assuming nested fields", () => {
    render(
      <SystemNetwork
        rules={[]}
        modules={[{ module_id: "legacy_module", status: "draft" }]}
        scenarioId="example"
        onSelectRule={() => {}}
        onSelectActor={() => {}}
        onSelectObject={() => {}}
        onSelectModule={() => {}}
      />,
    );
    expect(screen.getByText("Legacy Module")).toBeTruthy();
  });
});
