import { describe, expect, it } from "vitest";
import { render, screen } from "@testing-library/react";

import { StatusBadge } from "@/components/status-badge";

describe("StatusBadge", () => {
  it("renders underscored values in readable form", () => {
    render(<StatusBadge value="packet_loss_spike" />);
    expect(screen.getByText("packet loss spike")).toBeInTheDocument();
  });
});
